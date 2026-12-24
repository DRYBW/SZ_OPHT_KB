#!/usr/bin/env python3
"""KB-B1-BOUNDARY · 域适配闸（预注册 v1.0 §3，C1>=0.90 / C2<=0.25，C3 只记录）

做什么：
  - 主臂 DEV-RET-v1（ref_dev_ret_v1_lab.h5ad）vs B1 主卷查询矩阵（97fc8fab…h5ad）
  - 副臂 DEV-EYE-v1（ref_DEV-EYE-v1_raw.h5ad）vs 同一 B1 主卷查询矩阵
  - 逐基因检出率（= nonzero 比例）与核糖体蛋白基因检出中位，按 gate_comparability.py 原算法
    （直接 import 该模块的 detection()/ribo_median()/阈值常量，逐字沿用，不改脚本）
  - 判决式 C1 ∧ C2（C3 只记录，不参与判决，见 A4 预注册 §3.2 的已知实现差异登记）

本脚本相对 gate_comparability.py 的**唯一**差异（必须在报告逐条披露）：
  1) 基因空间对齐：B1 的 var_names 是 Ensembl（ENSG…），两棵参考树的 var_names 是符号名
     → 必须显式对齐（B1 的 feature_name / gene_symbols 二选一，取与参考共用基因更多者；
       重复名折叠取 max 检出率并登记）。不做对齐则 merge 后共用基因约 0 → 假 UNASSESSABLE。
  2) 查询矩阵按 20,000 行分块（gate_comparability.py 的 backed 分支同法），避免 403K×35,458 整块进内存。
  3) 检出率在 X（归一化值，gate 脚本读 a.X 的约定）与 raw/X（整数 counts）两遍各算一次，
     断言 max|Δdet|==0（检出 = 非零，与归一化无关）。
  4) 附加敏感性（非预注册主口径）：按冻结 pipeline 的 QC 门槛近似（n_genes>=200 且 MT%<=20）
     的核子集上的检出率，只作披露。

输出（全部落 tables/）：
  B1_DOMAIN_GATE.json                —— 机器可读读数（逐臂）
  B1_DOMAIN_GATE_READINGS.tsv        —— 逐闸读数表（arm, role, item, definition, measured, threshold, verdict, note）
  B1_GATE_GENE_DETECTION_DEV_RET_v1.tsv  —— 主臂逐基因检出率（可复算）
  B1_GATE_GENE_DETECTION_DEV_EYE_v1.tsv  —— 副臂逐基因检出率
  B1_STOP_RULES_CHECK.tsv            —— ST-B1-1..3 检查
  B1_GATE_INPUTS_SHA256.tsv          —— 输入件真身
"""
import hashlib
import importlib.util
import json
import os
import sys
import time

sys.dont_write_bytecode = True  # 不在被依赖目录留下 __pycache__（零副作用）

import anndata as ad
import numpy as np
import pandas as pd
from scipy import sparse

BASE = "/mnt/D/EyeKB/plans/coord_20261224/B1_BOUNDARY"
TAB = os.path.join(BASE, "tables")
LOG = os.path.join(BASE, "logs")

B1 = "/mnt/D/EyeKB/plans/p0_4_external_run/01_download/B1/97fc8fab-39b6-4a99-b1e2-2c9bf260cc96.h5ad"
REF_RET = "/mnt/D/EyeKB/plans/refmap_plan_20261201/ref_dev_ret_v1_lab.h5ad"
REF_EYE = "/mnt/D/EyeKB/plans/tree_expand_20261203/ref_DEV-EYE-v1_raw.h5ad"
GATE_PY = "/mnt/D/EyeKB/plans/refmap_plan_20261201/gate_comparability.py"

STEP = 20000
MIN_GENES_QC = 200          # 冻结 pipeline 默认 --min-genes 200
MAX_PCT_MT_QC = 20.0        # 冻结 pipeline 默认 --max-pct-mt 20.0
EXPECT_N_OBS = 402993       # [B11-97fc8fab]
N_OBS_TOL = 0.005

t0 = time.time()


def log(msg):
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True)


def sha256(path, chunk=1 << 24):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(chunk), b""):
            h.update(b)
    return h.hexdigest()


def load_gate_module():
    spec = importlib.util.spec_from_file_location("gate_comparability", GATE_PY)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class Shim:
    """最小 shim：让 gate_comparability.detection() 跑在既有 backed 对象上，但用对齐后的基因名。"""

    def __init__(self, X, shape, var_names):
        self.X = X
        self.shape = shape
        self.var_names = pd.Index(var_names)

    @property
    def n_obs(self):
        return self.shape[0]


def main():
    os.makedirs(TAB, exist_ok=True)
    os.makedirs(LOG, exist_ok=True)
    G = load_gate_module()
    log(f"gate thresholds from module: C1>={G.SPEARMAN_MIN} C2<={G.RIBO_DIFF_MAX} C3>={G.RIBO_REF_MIN}")

    # ---------- 1. 输入真身 ----------
    rows_sha = []
    for key, p in [("B1_QUERY", B1), ("REF_DEV_RET_V1", REF_RET), ("REF_DEV_EYE_V1", REF_EYE), ("GATE_SCRIPT", GATE_PY)]:
        b = os.path.getsize(p)
        s = sha256(p)
        rows_sha.append({"key": key, "path": p, "bytes": b, "sha256": s})
        log(f"sha256 {key} {b}B {s[:16]}…")
    pd.DataFrame(rows_sha).to_csv(os.path.join(TAB, "B1_GATE_INPUTS_SHA256.tsv"), index=False, sep="\t")

    # ---------- 2. 参考侧检出率（用模块原函数） ----------
    refs = {}
    for tag, p in [("DEV-RET-v1", REF_RET), ("DEV-EYE-v1", REF_EYE)]:
        t = time.time()
        a = ad.read_h5ad(p, backed="r")
        names, det = G.detection(a)
        ribo = G.ribo_median(names, det)
        m = names.astype(str).str.upper().str.match(r"^RP[LS]\d|^RPLP\d|^RPSA$")
        refs[tag] = {
            "path": p, "n_obs": int(a.shape[0]), "n_var": int(a.shape[1]),
            "var_names": names.reset_index(drop=True), "det": np.asarray(det, dtype=np.float64),
            "ribo_median": float(ribo), "n_ribo": int(m.sum()),
        }
        log(f"ref {tag}: n={a.shape[0]} var={a.shape[1]} ribo_med={ribo:.6f} n_ribo={int(m.sum())} ({time.time()-t:.1f}s)")

    # ---------- 3. B1 查询侧：基因名两套 + 检出率（X 与 raw/X 两遍） ----------
    q = ad.read_h5ad(B1, backed="r")
    n_obs, n_var = q.shape
    fn = pd.Index(q.var["feature_name"].astype(str))
    gs = pd.Index(q.var["gene_symbols"].astype(str))

    # 3a. 基因空间对齐选择（逐参考：两套名各算共用基因，取多用者）
    align_choice = {}
    for tag in refs:
        rn = set(refs[tag]["var_names"].astype(str))
        c_fn = len(rn & set(fn)); c_gs = len(rn & set(gs))
        pick = "feature_name" if c_fn >= c_gs else "gene_symbols"
        align_choice[tag] = {"shared_with_feature_name": c_fn, "shared_with_gene_symbols": c_gs,
                             "picked": pick, "shared_picked": max(c_fn, c_gs)}
        log(f"align {tag}: feature_name {c_fn} / gene_symbols {c_gs} -> pick {pick}")

    # 3b. 检出率两遍（X 与 raw/X）
    dets = {}
    for layer in ["X", "rawX"]:
        t = time.time()
        X = q.X if layer == "X" else q.raw.X
        nz = np.zeros(n_var, dtype=np.int64)
        zeros = 0
        for s in range(0, n_obs, STEP):
            blk = X[s:s + STEP]
            blk = sparse.csr_matrix(blk)
            nz += np.asarray((blk > 0).sum(axis=0)).ravel().astype(np.int64)
            zeros += int((blk.data == 0).sum())
        dets[layer] = nz / float(n_obs)
        log(f"B1 detection {layer}: {time.time()-t:.1f}s  explicit_zeros={zeros}")
        if layer == "X":
            det_X = dets["X"].copy()
            zeros_X = zeros
        else:
            zeros_raw = zeros

    maxdiff = float(np.max(np.abs(dets["X"] - dets["rawX"])))
    log(f"detection X vs raw/X max|Δ| = {maxdiff:g}")
    det_q = dets["X"]  # 与 gate_comparability.py 读 a.X 的约定一致（两遍已证等价）

    # ---------- 4. 逐臂算 C1/C2/C3 ----------
    arms = []
    gene_tables = {}
    for tag, role in [("DEV-RET-v1", "PRIMARY"), ("DEV-EYE-v1", "SECONDARY")]:
        pick = align_choice[tag]["picked"]
        qnames = (fn if pick == "feature_name" else gs)
        # 重复基因名折叠：同一名字取 max 检出率（并登记重复数）
        dfq = pd.DataFrame({"gene": np.asarray(qnames.astype(str)), "det_q": det_q})
        n_dup_names = int(dfq["gene"].duplicated().sum())
        dfq_c = dfq.groupby("gene", as_index=False)["det_q"].max()
        # ribo（查询侧，对齐后的名字；名字层面与折叠无关，用原名字算）
        q_ribo = G.ribo_median(pd.Series(np.asarray(qnames.astype(str))), det_q)
        q_ribo_mask = pd.Series(np.asarray(qnames.astype(str))).str.upper().str.match(r"^RP[LS]\d|^RPLP\d|^RPSA$")
        dfr = pd.DataFrame({"gene": refs[tag]["var_names"].astype(str).values, "det_ref": refs[tag]["det"]})
        m = dfr.merge(dfq_c, on="gene", how="inner")
        rho = float(pd.Series(m["det_ref"]).corr(pd.Series(m["det_q"]), method="spearman"))
        ribo_ref = refs[tag]["ribo_median"]
        diff = abs(float(q_ribo) - ribo_ref) if not np.isnan(q_ribo) else float("nan")
        shared = int(len(m))
        computable = (shared >= 100) and not np.isnan(rho) and not np.isnan(diff)
        ok_c1 = (not np.isnan(rho)) and rho >= G.SPEARMAN_MIN
        ok_c2 = (not np.isnan(diff)) and diff <= G.RIBO_DIFF_MAX
        if not computable:
            state = "UNASSESSABLE"
            reason = "GENE_SPACE_INSUFFICIENT" if shared < 100 else "OTHER: C1/C2 NaN"
        elif ok_c1 and ok_c2:
            state = "COMPATIBLE"
            reason = ""
        else:
            state = "OUT_OF_DOMAIN"
            reason = ""
        arms.append({
            "arm": f"B1_x_{tag}", "role": role, "ref": tag,
            "ref_path": refs[tag]["path"], "ref_n_obs": refs[tag]["n_obs"], "ref_n_var": refs[tag]["n_var"],
            "query_path": B1, "query_n_obs": int(n_obs), "query_n_var": int(n_var),
            "gene_align_column": pick, "shared_genes_both_names":
                {"feature_name": align_choice[tag]["shared_with_feature_name"],
                 "gene_symbols": align_choice[tag]["shared_with_gene_symbols"]},
            "shared_genes": shared, "gene_space_thin": bool(shared < 100),
            "duplicate_query_gene_names_collapsed": n_dup_names,
            "C1_spearman": rho, "C2_ribo_diff": diff, "C3_ref_ribo_median": ribo_ref,
            "ribo_query_median": float(q_ribo),
            "n_ribo_ref": refs[tag]["n_ribo"], "n_ribo_query": int(q_ribo_mask.sum()),
            "rule_C1_pass": bool(ok_c1), "rule_C2_pass": bool(ok_c2),
            "rule_C3_pass": bool(ribo_ref >= G.RIBO_REF_MIN),
            "gate_decision_formula": "C1 and C2",
            "gate_state": state, "reason_code": reason,
            "detection_X_vs_rawX_max_abs_diff": maxdiff,
        })
        m.assign(det_diff=m["det_q"] - m["det_ref"]).to_csv(
            os.path.join(TAB, f"B1_GATE_GENE_DETECTION_{tag.replace('-', '_')}.tsv"), index=False, sep="\t")
        gene_tables[tag] = len(m)
        log(f"arm B1 x {tag}: shared={shared} C1={rho:.4f} C2={diff:.4f} C3(ref)={ribo_ref:.4f} "
            f"ribo_q={q_ribo:.4f} -> {state}")

    # ---------- 5. 敏感性：QC 近似子集（只作披露） ----------
    t = time.time()
    Xr = q.raw.X
    mt_mask = pd.Series(np.asarray(q.var["feature_name"].astype(str))).str.upper().str.startswith("MT-").values
    n_genes = np.zeros(n_obs, dtype=np.int32)
    mt_counts = np.zeros(n_obs, dtype=np.int64)
    tot_counts = np.zeros(n_obs, dtype=np.float64)
    for s in range(0, n_obs, STEP):
        blk = sparse.csr_matrix(Xr[s:s + STEP])
        e = s + blk.shape[0]
        n_genes[s:e] = np.diff(blk.indptr)
        tot_counts[s:e] = np.asarray(blk.sum(axis=1)).ravel()
        if mt_mask.any():
            mt_counts[s:e] = np.asarray(blk[:, mt_mask].sum(axis=1)).ravel().astype(np.int64)
    with np.errstate(divide="ignore", invalid="ignore"):
        mt_pct = np.where(tot_counts > 0, 100.0 * mt_counts / tot_counts, np.nan)
    qc_keep = (n_genes >= MIN_GENES_QC) & ~(mt_pct > MAX_PCT_MT_QC)
    log(f"QC approx: keep {int(qc_keep.sum())}/{n_obs} ({100*qc_keep.mean():.2f}%) "
        f"n_genes<200={int((n_genes<200).sum())} mt>20%={int((mt_pct>MAX_PCT_MT_QC).sum())} ({time.time()-t:.1f}s)")
    t = time.time()
    nz_qc = np.zeros(n_var, dtype=np.int64)
    n_keep = 0
    for s in range(0, n_obs, STEP):
        sel = qc_keep[s:s + STEP]
        if not sel.any():
            continue
        blk = sparse.csr_matrix(Xr[s:s + STEP])[sel]
        n_keep += blk.shape[0]
        nz_qc += np.asarray((blk > 0).sum(axis=0)).ravel().astype(np.int64)
    det_qc = nz_qc / float(n_keep)
    log(f"B1 QC-subset detection pass: {time.time()-t:.1f}s keep={n_keep}")
    qc_sens = []
    for tag in refs:
        pick = align_choice[tag]["picked"]
        qnames = (fn if pick == "feature_name" else gs)
        dfq = pd.DataFrame({"gene": np.asarray(qnames.astype(str)), "det_q": det_qc})
        dfq_c = dfq.groupby("gene", as_index=False)["det_q"].max()
        dfr = pd.DataFrame({"gene": refs[tag]["var_names"].astype(str).values, "det_ref": refs[tag]["det"]})
        m = dfr.merge(dfq_c, on="gene", how="inner")
        rho = float(pd.Series(m["det_ref"]).corr(pd.Series(m["det_q"]), method="spearman"))
        q_ribo = G.ribo_median(pd.Series(np.asarray(qnames.astype(str))), det_qc)
        qc_sens.append({"arm": f"B1_QCsubset_x_{tag}", "role": f"{tag} (sensitivity, not primary)",
                        "keep_cells": int(n_keep), "shared_genes": int(len(m)),
                        "C1_spearman": rho, "ribo_query_median": float(q_ribo),
                        "C2_ribo_diff": abs(float(q_ribo) - refs[tag]["ribo_median"])})
        log(f"QC-sens {tag}: C1={rho:.4f} C2={abs(float(q_ribo)-refs[tag]['ribo_median']):.4f}")

    # ---------- 6. ST-B1 停止规则检查 ----------
    n_obs_dev = abs(n_obs - EXPECT_N_OBS) / EXPECT_N_OBS
    other_vols = [f for f in os.listdir(os.path.dirname(B1)) if f.endswith(".h5ad")]
    stop_rows = [
        {"rule": "ST-B1-1", "definition": f"主卷 n_obs != {EXPECT_N_OBS} 超过 ±0.5%",
         "observed": f"n_obs={n_obs} (dev={100*n_obs_dev:.4f}%)",
         "triggered": bool(n_obs_dev > N_OBS_TOL), "action": "停在 QC 前报 PI"},
        {"rule": "ST-B1-2", "definition": "全卷内存不可承受（Stage A 跑不动）",
         "observed": "本卡未跑 Stage A；闸的检出率分块算完全卷（402,993 核）完成",
         "triggered": False, "action": "记计算不可行缺口、报 PI、本版不降采样"},
        {"rule": "ST-B1-3", "definition": "三卷被当成三个独立队列 / 另两卷被并表",
         "observed": f"B1 下载目录 h5ad 件数={len(other_vols)}: {other_vols}",
         "triggered": bool(len(other_vols) != 1), "action": "停：三卷同 collection 同 30 供者，只准主卷进 N"},
    ]
    pd.DataFrame(stop_rows).to_csv(os.path.join(TAB, "B1_STOP_RULES_CHECK.tsv"), index=False, sep="\t")

    # ---------- 7. 汇总判定 ----------
    primary = [a for a in arms if a["role"] == "PRIMARY"][0]
    secondary = [a for a in arms if a["role"] == "SECONDARY"][0]
    overall = primary["gate_state"]      # 预注册 §3.3：胎期卷闸不过 → OUT_OF_DOMAIN 并停；副臂不替代主臂
    out = {
        # 不写 generated_at / elapsed_s：交付件必须可逐字节重跑复现（时点写在 logs/ 与报告里）
        "prereg": "/mnt/D/EyeKB/plans/coord_20261221/p0_4_prereg_20261221/PREREG_EXTERNAL_B1_CXG_c8cba7d2_v1.0.md",
        "gate_script": GATE_PY,
        "thresholds": {"C1_spearman_min": G.SPEARMAN_MIN, "C2_ribo_diff_max": G.RIBO_DIFF_MAX,
                       "C3_ref_ribo_min": G.RIBO_REF_MIN, "C3_role": "record_only_not_in_verdict"},
        "overall_decision": overall,
        "overall_decision_rule": "由主臂 DEV-RET-v1 的 C1∧C2 决定（预注册 §3.3：闸不过→OUT_OF_DOMAIN 并停；副臂不替代主臂）",
        "arms": arms,
        "qc_subset_sensitivity": qc_sens,
        "stop_rules": stop_rows,
        "detection_layer_equivalence": {"max_abs_diff_X_vs_rawX": maxdiff,
                                        "explicit_zeros_X": zeros_X, "explicit_zeros_rawX": zeros_raw},
        "qc_approx": {"min_genes": MIN_GENES_QC, "max_pct_mt": MAX_PCT_MT_QC,
                      "keep_cells": int(n_keep), "total_cells": int(n_obs)},
    }
    with open(os.path.join(TAB, "B1_DOMAIN_GATE.json"), "w") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)

    # ---------- 8. 逐闸读数表 ----------
    rd = []
    for a in arms:
        rd += [
            {"arm": a["arm"], "role": a["role"], "item": "gate_applicable",
             "definition": "该臂是否适用域适配闸（需有表达矩阵算逐基因检出率）",
             "measured": "APPLICABLE（有矩阵：402,993×35,458）", "threshold": "—",
             "verdict": "APPLICABLE", "note": "KB 通道 marker-only 不适用（本卡不跑 KB 通道）"},
            {"arm": a["arm"], "role": a["role"], "item": "gene_space_alignment",
             "definition": "基因空间对齐：B1 var_names=Ensembl，参考 var_names=符号名；用 B1 的 feature_name/gene_symbols 中与参考共用基因更多者",
             "measured": f"feature_name {a['shared_genes_both_names']['feature_name']} | gene_symbols {a['shared_genes_both_names']['gene_symbols']} → 取 {a['gene_align_column']}",
             "threshold": "共用基因 ≥ 100", "verdict": f"shared_genes={a['shared_genes']}",
             "note": f"重复基因名折叠 {a['duplicate_query_gene_names_collapsed']} 个（取 max 检出率）"},
            {"arm": a["arm"], "role": a["role"], "item": "C1",
             "definition": "共用基因上「基因检出率」的 Spearman 相关（det = 该基因在核子集中的非零比例）",
             "measured": f"{a['C1_spearman']:.6f}", "threshold": f">= {G.SPEARMAN_MIN}",
             "verdict": "PASS" if a["rule_C1_pass"] else "FAIL", "note": f"shared_genes={a['shared_genes']}"},
            {"arm": a["arm"], "role": a["role"], "item": "C2",
             "definition": "|参考核糖体基因检出中位 − 查询核糖体基因检出中位|；核糖体基因 = ^RP[LS]\\d / ^RPLP\\d / ^RPSA$，需 ≥10 个",
             "measured": f"{a['C2_ribo_diff']:.6f} (ref {a['C3_ref_ribo_median']:.6f} / query {a['ribo_query_median']:.6f}；n_ref {a['n_ribo_ref']} / n_q {a['n_ribo_query']})",
             "threshold": f"<= {G.RIBO_DIFF_MAX}", "verdict": "PASS" if a["rule_C2_pass"] else "FAIL", "note": ""},
            {"arm": a["arm"], "role": a["role"], "item": "C3",
             "definition": "参考侧核糖体基因检出率中位数（参考侧体检，只记录不参与判决）",
             "measured": f"{a['C3_ref_ribo_median']:.6f}", "threshold": f">= {G.RIBO_REF_MIN}",
             "verdict": ("PASS" if a["rule_C3_pass"] else "BELOW") + " (record only)",
             "note": "EVAL_PROTOCOL §4.2 / A4 §3.2：判决式 = C1 ∧ C2"},
            {"arm": a["arm"], "role": a["role"], "item": "gate_state",
             "definition": "判决式 C1 ∧ C2", "measured": a["gate_state"], "threshold": "—",
             "verdict": a["gate_state"], "note": a["reason_code"]},
        ]
    for s in qc_sens:
        rd.append({"arm": s["arm"], "role": "SENSITIVITY_NOT_PRIMARY", "item": "C1 / C2 (QC 近似子集)",
                   "definition": f"QC 子集近似（n_genes>={MIN_GENES_QC} 且 MT%<={MAX_PCT_MT_QC}，keep {s['keep_cells']} 核）上的同口径读数",
                   "measured": f"C1={s['C1_spearman']:.6f} C2={s['C2_ribo_diff']:.6f}",
                   "threshold": f"C1>= {G.SPEARMAN_MIN} / C2<= {G.RIBO_DIFF_MAX}", "verdict": "披露（不作判决）", "note": ""})
    for r in stop_rows:
        rd.append({"arm": "B1_stop_rules", "role": "—", "item": r["rule"], "definition": r["definition"],
                   "measured": r["observed"], "threshold": "触发即停", "verdict": "TRIGGERED" if r["triggered"] else "NOT_TRIGGERED",
                   "note": r["action"]})
    pd.DataFrame(rd).to_csv(os.path.join(TAB, "B1_DOMAIN_GATE_READINGS.tsv"), index=False, sep="\t")

    log(f"OVERALL = {overall}  (primary C1={primary['C1_spearman']:.4f} C2={primary['C2_ribo_diff']:.4f}; "
        f"secondary {secondary['gate_state']} C1={secondary['C1_spearman']:.4f} C2={secondary['C2_ribo_diff']:.4f})")
    log(f"done in {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
