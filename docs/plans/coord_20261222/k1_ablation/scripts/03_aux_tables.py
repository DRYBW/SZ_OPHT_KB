#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KB-K1-ABLATION / step 3: auxiliary tables (upper bounds, frozen main table reference,
K x A 2x2 skeleton, K1a permissive sensitivity incl. the A4 arm). READ-ONLY."""
import collections
import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util as _ilu  # noqa: E402

_spec = _ilu.spec_from_file_location("k1_common", os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                              "00_common.py"))
K1 = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(K1)
sys.modules["k1_common"] = K1
core = K1.core
T, W = K1.ROOT + "/tables", K1.ROOT + "/work"
FROZEN_MAIN = "/mnt/D/EyeKB/plans/coord_20261222/P1_MAIN_TABLE_LINEAGE_20261222/MAIN_RESULT_TABLE.tsv"


def a4_permissive():
    """A4 arm under K1a read permissively (5th diagnostic only, NOT one of the four arms)."""
    K1.env_forced_defaults()
    rep = json.load(open(K1.A4 + "/05_kb/A4_run1/annotation_evidence_report.json",
                         encoding="utf-8"))
    per = {r["cluster"]: r for r in K1.read_tsv(K1.A4 + "/08_score/PER_CLUSTER.tsv")}
    um = K1.align_loader(inject_antseg=False)
    sbi, _ = K1.scope_by_id()
    state_km = core._x4b_state_map()
    c = collections.Counter()
    changes = []
    for cl in rep["clusters"]:
        cid = str(cl["cluster"])
        with K1.PatchedGuard("K1a_permissive", sbi) as pg:
            r = core.query_marker(genes=list(cl["top_genes"]), library="all", species="human",
                                  tissue="ocular_surface")
        cap = pg.cap
        rk, _ = core._x4b_split_state_ranking(cap.get("kept") or [], state_km)
        top1 = rk[0]["cell_type"] if rk else ""
        pcl, _st = K1.align_cl(um, top1 or None)
        vd = K1.rel(per[cid]["truth_cl"], pcl, bool(top1))
        c[vd] += 1
        if vd != per[cid]["kb_verdict"] or top1.split("::")[-1] != per[cid]["kb_top_candidate"]:
            changes.append({"cluster": cid, "K0": per[cid]["kb_top_candidate"],
                            "new": top1.split("::")[-1], "K0_verdict": per[cid]["kb_verdict"],
                            "new_verdict": vd})
    n = len(rep["clusters"])
    return {"n": n, "verdicts": dict(c), "same_cl_pct": round(100.0 * c["same_cl"] / n, 2),
            "wide_pct": round(100.0 * (c["same_cl"] + c["subsumed"]) / n, 2),
            "coverage_pct": round(100.0 * (n - c["abstain"] - c["unmappable"]) / n, 2),
            "changes": changes}


def main():
    K1.env_forced_defaults()
    s0 = json.load(open(W + "/a4_2x2_summary.json", encoding="utf-8"))
    s28 = json.load(open(W + "/corpus28_2x2_summary.json", encoding="utf-8"))
    summ28 = {r["variant"]: r for r in s28["overall"]}
    summ4 = {r["variant"]: r for r in s0["summary"]}
    perm = a4_permissive()

    # ---------------------------------------------------------------- T04 upper bounds (A4)
    rows04 = [
        {"arm": "tree_cnv2", "quantity": "wide_pct", "observed": "14/18 = 77.78%",
         "corrected_ceiling": "15/18 = 83.33%",
         "derivation": "簇 0/3 在 CN-v2 臂当前已是 subsumed（宽口径已命中）→ 修 KB 守卫不增加该臂宽口径命中；"
                       "宽口径只剩簇 17 一格可涨（14→15）；不得重复计分"},
        {"arm": "tree_cnv2", "quantity": "strict_pct", "observed": "11/18 = 61.11%",
         "corrected_ceiling": "14/18 = 77.78%",
         "derivation": "严格档只认 same_cl：簇 0/3 当前 subsumed（we_coarser）→ 修好后最多转 same_cl（+2），"
                       "簇 17 再 +1 = 14"},
        {"arm": "tree_cnv2", "quantity": "wide_pct (theoretical ceiling)", "observed": "14/18 = 77.78%",
         "corrected_ceiling": "16/18 = 88.89%",
         "derivation": "LPC(簇10)/Limb.supra(簇12) 真值无 CL 术语留在分母 → 天花板 = 18 - 2 = 16"},
        {"arm": "tree_cnv2", "quantity": "wide_pct (WITHDRAWN v0.1 value)", "observed": "94.4% = 17/18",
         "corrected_ceiling": "DELETED — 不得再出现",
         "derivation": "v0.1 的 94.4% 是把簇 0/3 重复计分的算术错误（外审 §0.1）；已作废"},
        {"arm": "kb", "quantity": "wide_pct", "observed": "7/18 = 38.89% (frozen, K0)",
         "corrected_ceiling": "不予调整（K1 消融实测 7/18 K1b；5/18 K1a/K1ab）",
         "derivation": "冻结主表读数不因事后消融而改动；修订版读数按外审判为「探索性事后再分析」"},
        {"arm": "baseline", "quantity": "wide_pct", "observed": "5/18 = 27.78% (frozen)",
         "corrected_ceiling": "不受 K1 影响（基线臂不使用 antseg 守卫）",
         "derivation": "marker 基线臂为独立实现，K1 四版本对其零作用"},
    ]
    K1.write_tsv(T + "/T04_A4_CORRECTED_UPPER_BOUNDS.tsv", rows04)

    # ---------------------------------------------------------------- T05 frozen main table
    fm = K1.read_tsv(FROZEN_MAIN)
    rows05 = []
    for r in fm:
        if r["weight"] != "cluster":
            continue
        rows05.append({
            "arm": r["arm"], "arm_role": r["arm_role"], "denom": r["denom"],
            "n_same_cl": r["n_same_cl"], "n_subsumed": r["n_subsumed"],
            "n_mismatch": r["n_mismatch"], "n_abstain": r["n_abstain"],
            "n_unmappable": r["n_unmappable"], "wide_n": r["wide_n"],
            "wide_pct": r["wide_pct"], "strict_n": r["strict_n"],
            "strict_pct": r["strict_pct"], "coverage_pct": r["coverage_pct"],
            "gate_state": r["gate_state"],
            "source_table": "P1_MAIN_TABLE_LINEAGE_20261222/MAIN_RESULT_TABLE.tsv",
            "source_table_sha256": K1.sha(FROZEN_MAIN),
            "status": "FROZEN_KEEP_PERMANENTLY (外审 §4.1)",
        })
    K1.write_tsv(T + "/T05_A4_FROZEN_MAIN_TABLE_CLUSTER_REF.tsv", rows05)

    # ---------------------------------------------------------------- T06 K x A 2x2 skeleton
    n = 18
    rows06 = []
    for K in ("K0", "K1a", "K1b", "K1ab"):
        s = summ4[K]
        rows06.append({
            "K_prediction_rule": K, "A_scoring_mapping": "A0 (frozen LABEL_MAP_A4_v1 + frozen alignment)",
            "same_cl": s["same_cl"], "wide_n": s["wide_n"], "wide_pct": s["wide_pct"],
            "strict_pct": s["strict_pct"], "coverage_pct": s["coverage_pct"],
            "status": "FILLED_THIS_CARD" if K == "K0" else "FILLED_THIS_CARD (exploratory post-hoc)",
            "exploratory_or_frozen":
                "FROZEN_MAIN_TABLE" if K == "K0" else "EXPLORATORY_POST_HOC_NOT_INDEPENDENT_VALIDATION",
            "note": "" if K == "K0" else "检查 A4 错误案例后的探索性、事后再分析，不构成独立外部验证",
        })
        rows06.append({
            "K_prediction_rule": K, "A_scoring_mapping": "A1 (decoupled evaluation CL map, R11)",
            "same_cl": "", "wide_n": "", "wide_pct": "", "strict_pct": "", "coverage_pct": "",
            "status": "PENDING_R11",
            "exploratory_or_frozen": "PENDING",
            "note": "A1 = 独立审定的评测映射（R11）；树臂与 marker 基线须用同一 A1 重算（外审 §4.2）",
        })
    K1.write_tsv(T + "/T06_A4_KA_2X2_SKELETON.tsv", rows06)

    # ---------------------------------------------------------------- T14 K1a permissive sensitivity
    rows14 = []
    for K in ("K0", "K1a", "K1b", "K1ab"):
        rows14.append({
            "dataset": "A4", "variant": K, "same_cl": summ4[K]["same_cl"],
            "wide_pct": summ4[K]["wide_pct"], "coverage_pct": summ4[K]["coverage_pct"],
            "n_changed_vs_K0": summ4[K]["n_top1_changed_vs_K0"]})
    rows14.append({"dataset": "A4", "variant": "K1a_permissive (NON-PRIMARY sensitivity)",
                   "same_cl": perm["verdicts"].get("same_cl", 0),
                   "wide_pct": perm["wide_pct"], "coverage_pct": perm["coverage_pct"],
                   "n_changed_vs_K0": len(perm["changes"])})
    for K in ("K0", "K1a", "K1b", "K1ab", "K1a_permissive"):
        s = summ28[K]
        rows14.append({"dataset": "corpus28 (721 clusters)", "variant": K,
                       "same_cl": s["same_cl"], "wide_pct": s["wide_pct"],
                       "coverage_pct": s["coverage_pct"],
                       "n_changed_vs_K0": s["n_top1_changed_vs_K0"]})
    K1.write_tsv(T + "/T14_K1A_SCOPE_READING_SENSITIVITY.tsv", rows14)

    json.dump({"a4_k1a_permissive": perm}, open(W + "/aux_summary.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("T04/T05/T06/T14 written")
    print("A4 K1a_permissive:", json.dumps({k: v for k, v in perm.items() if k != "changes"},
                                           ensure_ascii=False))
    print("changes:", perm["changes"])


if __name__ == "__main__":
    main()
