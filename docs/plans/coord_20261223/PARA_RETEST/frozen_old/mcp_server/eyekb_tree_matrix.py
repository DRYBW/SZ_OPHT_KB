"""第二判定通道（参考映射树）：矩阵入口。

设计约束（2026-12-06 接线卡勘误 C1）：
  * 树引擎必须吃矩阵，因此本通道**只**从 `annotate_matrix` 这个独立工具进入；
    `query_marker` 只有基因列表，结构上给不出引擎级判定，故不在它上面挂任何"树判定"键。
  * 本模块不改 `eyekb_core.py` 的任何行为，也不读写 `query_marker` 的响应；
    两条通道各自成立、互不污染（与 W5 不做的同一条理由）。
  * 默认开启（新工具面，不影响任何既有响应）；`EYEKB_ANNOTATE_MATRIX=off` 可一键关闭。

口径（三条，已定死，字段按此写）：
  1. `off_tree_p` 只作置信度补数，**不作**"树外"判据；
  2. 兜底叶（`*_other` / `*_unresolved`）与登记表里没有的树一律写"树未覆盖 / 树通道未参与"，
     禁写成"树判错"；
  3. 单层树写 `leaf_layer="absent(single-layer)"`，不与两层树比粗细。
"""
from __future__ import annotations

import csv
import json
import os
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
TREE_DIR = "/mnt/D/EyeKB/plans/tree_expand_20261203"
REGISTRY_TSV = os.path.join(TREE_DIR, "TREE_REGISTRY.tsv")
SIDECAR_DIR = "/mnt/D/EyeKB/plans/w7_leaf_cl_20261206"
HELPER = os.path.join(HERE, "tree_matrix_helper.py")

OFF_TREE_P_DEF = ("1 - mean(主流) 的 p；只作置信度补数，不能当\"树外\"判据"
                  "（反例：视神经卷里树很有把握地答错，该值仅 0.085）")

# REFERENCE_ONLY 树（如 MEM-v1）没有作者逐细胞真值，通用 limits 里"与作者注释的一致率"
# 这句会把它说成有真值可比——那是把"不可判定"写成阳性。这类树单独一套披露。
REF_ONLY_LIMITS = ("本树为参照树（status=REFERENCE_ONLY）：叶标签来自本方对同一批标本的自建判读，"
                   "没有作者逐细胞注释。因此本表既不是准确率，也不是与作者注释的一致率；"
                   "可用于比较「这簇更像哪个叶」，不可作为外部验证读数，也不可用来回评本方判读。"
                   "跨供者迁移能力见该树的留一供者(LODO)自洽率报告。")

_CATCHALL_SUFFIXES = ("_other", "_unresolved")

# 物种别名（仅用于"显式 tree_id + 同时给 species"时的一致性核对，
# 与 plans/tree_expand_20261203/tree_query.py 的 SPECIES_ALIAS 同一套取值，勿各写一套）
_SP_ALIAS = {"human": "human", "homo sapiens": "human", "hs": "human",
             "mouse": "mouse", "mus musculus": "mouse", "mm": "mouse"}

# 登记表里 tissue 是复合标签（"cornea+ocular_surface+sclera"、"retina(MRCA)" 等），
# 输入侧是自由词（"iris"、"角膜"…）。所以两边都先折到同一组 canonical key 再比，
# 这是一张**登记映射**，不是模糊匹配：不在表里的词一律 tree_not_covered，不猜。
_TISSUE_CANON = [
    ("choroid", "rpe_choroid"), ("rpe", "rpe_choroid"),
    ("optic_nerve", "optic_nerve"),
    ("ciliary_body", "ciliary_body"), ("trabecular", "ciliary_body"),
    ("anterior_segment", "anterior_segment"), ("iris", "anterior_segment"),
    ("lens", "anterior_segment"),
    ("cornea", "cornea"), ("ocular_surface", "cornea"), ("sclera", "cornea"),
    ("whole_eye", "whole_eye"),
    ("retinal_organoid", "retina_organoid"), ("organoid", "retina_organoid"),
    ("retina", "retina"),
]

_STATUS_RANK = {"PRIMARY": 0, "ALT": 1, "ARM": 2, "EXPERIMENT": 9}


def _canon_tissue(s: str) -> str:
    """把任意组织写法折到 canonical key；折不出来返回空串（=不猜）。"""
    t = (s or "").strip().lower().replace("-", "_").replace(" ", "_")
    if not t:
        return ""
    for tok, key in _TISSUE_CANON:
        if tok in t:
            return key
    return ""


def _enabled() -> bool:
    v = (os.environ.get("EYEKB_ANNOTATE_MATRIX") or "on").strip().lower()
    return v not in {"off", "0", "false", "no"}


def _registry() -> list:
    """读树登记表（只读）。返回仍可用的树：status 非 SUPERSEDED/RETIRED。"""
    rows = []
    if not os.path.isfile(REGISTRY_TSV):
        return rows
    with open(REGISTRY_TSV, encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            st = (r.get("status") or "").strip().upper()
            if st in {"SUPERSEDED", "RETIRED", "DEPRECATED"}:
                continue
            rows.append(r)
    return rows


def list_trees() -> dict:
    rows = _registry()
    out = []
    for r in rows:
        tid = r.get("tree_id")
        side = os.path.join(SIDECAR_DIR, "%s__leaf_to_cl.json" % tid)
        out.append({"tree_id": tid, "tissue": r.get("tissue"), "species": r.get("species"),
                    "stage": r.get("stage"), "split_type": r.get("split_type"),
                    "macro_f1_leaf": r.get("macro_f1_leaf") or None,
                    "hierarchy_depth": r.get("hierarchy_depth") or None,
                    "leaf_to_cl_sidecar": os.path.isfile(side)})
    return {"status": "ok", "n_trees": len(out), "trees": out,
            "note": "split_type 只作留出性质披露用；本工具不据此做通过/失败判定。"}


def resolve_tree(tissue=None, species=None, stage=None, scope=None) -> tuple:
    """按 tissue/scope/species/stage 选树。**只做登记表内的精确折叠**，折不出来就报未覆盖，不猜。"""
    rows = _registry()
    if not rows:
        return None, "登记表缺失或不可读：树通道未参与"

    if scope:
        cand = [r for r in rows if (r.get("scope_key") or "").strip().lower() == scope.strip().lower()]
        if not cand:
            return None, "登记表里没有 scope_key=%s 的可用树：树未覆盖" % scope
    else:
        key = _canon_tissue(tissue)
        if not key:
            return None, ("未给 tissue（或给的组织名无法折到登记表的组织键），请显式传 tree_id"
                          "：树通道未参与")
        cand = [r for r in rows if _canon_tissue(r.get("tissue")) == key]
        if not cand:
            return None, "登记表里没有 tissue=%s 的可用树：树未覆盖" % tissue

    s = (species or "").strip().lower()
    g = (stage or "").strip().lower()
    if s:
        cand = [r for r in cand if s in (r.get("species") or "").strip().lower()]
    if g:
        cand = [r for r in cand if g in (r.get("stage") or "").strip().lower()]
    if not cand:
        return None, ("按 tissue/species/stage 筛完没有可用树（tissue=%s species=%s stage=%s）"
                      "：树未覆盖" % (tissue, species, stage))

    best = min(_STATUS_RANK.get((r.get("status") or "").strip().upper(), 5) for r in cand)
    top = [r for r in cand if _STATUS_RANK.get((r.get("status") or "").strip().upper(), 5) == best]
    if len(top) > 1:
        ids = ", ".join(r.get("tree_id") for r in top)
        return None, ("同一组织对应多棵同级树（%s），请显式传 tree_id：树通道未参与" % ids)
    row = dict(top[0])
    note = "" if best == 0 else "所选树 status=%s（非 PRIMARY），已在返回里标注" % row.get("status")
    return row, note


def _sidecar(tree_id: str) -> dict:
    p = os.path.join(SIDECAR_DIR, "%s__leaf_to_cl.json" % tree_id)
    if not os.path.isfile(p):
        return {}
    try:
        return (json.load(open(p, encoding="utf-8")) or {}).get("map") or {}
    except Exception:
        return {}


def _is_catchall(leaf: str) -> bool:
    s = (leaf or "").strip().lower()
    return s.endswith(_CATCHALL_SUFFIXES) or s in {"other", "unresolved"}


def annotate_matrix(matrix_path: str, tree_id: str = "", tissue: str = "", species: str = "",
                    stage: str = "", scope: str = "", n_processors: int = 4, min_cells: int = 50,
                    with_top_genes: bool = False, timeout_s: int = 1800) -> dict:
    """对一份 h5ad 矩阵跑参考映射树，返回逐簇判定表（**不返回、不修改任何 KB 读数**）。"""
    t0 = time.perf_counter()
    if not _enabled():
        return {"status": "switch_off",
                "note": "EYEKB_ANNOTATE_MATRIX=off；本工具未运行，KB 侧与本通道均未改动。",
                "matrix_path": matrix_path}

    if not matrix_path or not os.path.isfile(matrix_path):
        return {"status": "matrix_not_found", "matrix_path": matrix_path,
                "note": "matrix_path 必须是本机存在的 .h5ad 路径；树通道未参与。"}
    if not matrix_path.lower().endswith((".h5ad", ".h5")):
        return {"status": "unsupported_matrix_type", "matrix_path": matrix_path,
                "note": "只接受 .h5ad；树通道未参与。"}

    if tree_id:
        row = next((r for r in _registry() if r.get("tree_id") == tree_id), None)
        if row is None:
            return {"status": "unknown_tree_id", "tree_id": tree_id,
                    "note": "登记表里没有这棵树：树通道未参与（不是\"树判错\"）。"}
        # 一致性核对（2026-12-07 补）：显式传 tree_id 时，若同时给了 tissue/species，
        # 必须与本文件自己的折叠规则（_canon_tissue / resolve_tree）自洽。
        # 不做这一步的后果已实测：小鼠矩阵 + tree_id=RET-v1(人树) 会 status=ok 返回 35 行
        # 判定表、p_top1 高达 0.98，与正确树逐簇相同率 0.0% —— 跨物种跑错树既不报错、
        # 又给出高置信度的整表错答。
        bad = []
        tis = (tissue or "").strip()
        sp_input = (species or "").strip()
        st_input = (stage or "").strip()
        if tis or sp_input or st_input:
            # 判据：该 tree_id 必须是"该 tissue/species/stage 组合下的合法候选之一"。
            # 不能用 resolve_tree() 的**首选**结果比——那样会把同组织下的 ALT 树（如 ON-v3、
            # AS-v1）也判错，而显式指定一棵合法候选树本来就是允许的用法。
            rows_all = _registry()
            key = _canon_tissue(tis) if tis else _canon_tissue(row.get("tissue"))
            cand = [r for r in rows_all if _canon_tissue(r.get("tissue")) == key] if key else list(rows_all)
            if sp_input:
                s_norm = _SP_ALIAS.get(sp_input.lower(), sp_input.lower())
                cand = [r for r in cand if s_norm in (r.get("species") or "").lower()]
            if st_input:
                g_norm = st_input.lower()
                cand = [r for r in cand if g_norm in (r.get("stage") or "").lower()]
            if cand and tree_id not in {r.get("tree_id") for r in cand}:
                def _lbl(rs):
                    rs = sorted(rs, key=lambda r: (_STATUS_RANK.get((r.get("status") or "").upper(), 5),
                                                   r.get("tree_id") or ""))
                    return ", ".join("%s(%s)" % (r.get("tree_id"), r.get("status")) for r in rs)
                main_c = [r for r in cand if (r.get("status") or "").upper() in {"PRIMARY", "ALT"}]
                arm_c = [r for r in cand if r not in main_c]
                msg = "该组合下可用树为 %s" % _lbl(main_c or cand)
                if arm_c:
                    msg += "；另有实验臂 %s" % _lbl(arm_c)
                bad.append(msg + "，不含 %s" % tree_id)
            elif not cand:
                bad.append("tissue=%s species=%s stage=%s 在登记表里没有任何可用树" % (tis, sp_input, st_input))
        if bad:
            return {"status": "tree_mismatch", "tree_id": tree_id, "reasons": bad,
                    "note": ("显式 tree_id 与 tissue/species 不一致，树通道未参与（KB 侧不受影响）。"
                             "请改用 tissue/species/stage 让路由选树，或传入与该组织/物种匹配的 tree_id。")}
        note = ""
    else:
        row, note = resolve_tree(tissue=tissue, species=species, stage=stage, scope=scope)
        if row is None:
            return {"status": "tree_not_covered", "note": note}

    tid = row["tree_id"]
    workdir = tempfile.mkdtemp(prefix="eyekb_tree_%s_" % tid)
    outp = os.path.join(workdir, "result.json")
    cmd = [sys.executable, "-u", HELPER,
           "--matrix", matrix_path, "--tree-id", tid, "--out", outp,
           "--workdir", workdir, "--n-processors", str(max(1, int(n_processors)))]
    if not with_top_genes:
        cmd.append("--skip-de")

    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=max(60, int(timeout_s)))
    except subprocess.TimeoutExpired:
        return {"status": "timeout", "tree_id": tid, "timeout_s": timeout_s,
                "note": "树通道未参与（超时）；KB 侧不受影响。"}

    if not os.path.isfile(outp):
        return {"status": "helper_failed", "tree_id": tid,
                "stderr_tail": (proc.stderr or "")[-800:],
                "note": "树通道未参与（计算失败）；KB 侧不受影响。"}

    payload = json.load(open(outp, encoding="utf-8"))
    if payload.get("status") != "ok":
        payload["note"] = "树通道未参与（引擎返回非 ok）；KB 侧不受影响。"
        return payload

    side = _sidecar(tid)
    kept, dropped = [], []
    for c in payload.get("clusters", []):
        leaf = c.get("tree_top1") or ""
        rec = side.get(leaf) or {}
        cl_id = rec.get("cl_id")
        item = {
            "cluster": c.get("cluster"),
            "n_cells": c.get("n_cells"),
            "n_cells_in_tree": c.get("n_cells_in_tree"),
            "tree_top1": leaf,
            "leaf_layer": c.get("tree_leaf_layer"),
            "p_top1": c.get("tree_p_top1"),
            "vote_frac": c.get("tree_vote_frac"),
            "tie_break": c.get("tree_tie_break") or "",
            "off_tree_p": c.get("tree_off_tree_p"),
            "tree_cl": cl_id,
            "tree_cl_label": (rec.get("label") if cl_id else None),
            "leaf_to_cl_confidence": (rec.get("confidence") if cl_id else "unresolved"),
        }
        if _is_catchall(leaf):
            item["verdict"] = "tree_not_covered"
            item["note"] = "兜底叶：树未覆盖（不是树判错）"
        elif not cl_id:
            item["verdict"] = "unmappable_leaf"
            item["note"] = "叶名未落到 CL：判不了（不是树判错）"
        else:
            item["verdict"] = "judged"
            if item["leaf_to_cl_confidence"] == "low":
                item["note"] = "低置信词表：作独立证据使用须带此标记"
        if int(c.get("n_cells") or 0) < int(min_cells):
            item["verdict"] = "below_min_cells"
            item["note"] = "n_cells<%d：按预注册约定不出数" % int(min_cells)
            dropped.append(item)
        else:
            kept.append(item)

    if with_top_genes:
        for k in kept:
            src = next((c for c in payload["clusters"] if c.get("cluster") == k["cluster"]), {})
            k["top_genes"] = src.get("top_genes") or []

    n_judged = sum(1 for c in kept if c["verdict"] == "judged")
    return {
        "status": "ok",
        "channel": "tree_second_judge",
        "tree_id": tid,
        "tree_meta": {"tissue": row.get("tissue"), "species": row.get("species"),
                      "stage": row.get("stage"), "split_type": row.get("split_type"),
                      "macro_f1_leaf": row.get("macro_f1_leaf") or None,
                      "n_leaf": row.get("n_leaf") or None,
                      "status": row.get("status"),
                      "selection_note": note or ""},
        "matrix_path": matrix_path,
        "n_cells": payload.get("n_cells"),
        "n_clusters": len(kept),
        "n_judged": n_judged,
        "n_clusters_dropped_below_min_cells": len(dropped),
        "leaf_layer": payload.get("leaf_layer_reported"),
        "cluster_source": payload.get("cluster_source"),
        "rng_seed": payload.get("rng_seed"),
        "tree_result_hash": payload.get("tree_result_hash"),
        "clusters": kept,
        "dropped_clusters": dropped,
        "timings": payload.get("timings"),
        "elapsed_s": round(time.perf_counter() - t0, 2),
        "off_tree_p_definition": OFF_TREE_P_DEF,
        "caliber_notes": [
            "本表是树通道的独立判定，不参与任何 KB 名次、不修改 celltype_ranking。",
            "本通道只有异议权、没有确认权：树与面板一致时不提升任何簇的置信度、不改任何标签；"
            "只有不一致或树外（unresolved）才触发人工复核。",
            "off_tree_p 只作置信度补数，不作\"树外\"判据。",
            "verdict=tree_not_covered / unmappable_leaf 均为\"判不了\"，禁折算成\"树判错\"。",
            "leaf_layer=absent(single-layer) 表示单层树，不与两层树比粗细。",
            "split_type 与 macro_f1_leaf 是留出性质披露，不作本工具的通过/失败判据。",
        ],
        "limits": (REF_ONLY_LIMITS if (row.get("status") or "").upper() == "REFERENCE_ONLY"
                   else ("树为同源/混合留出训练，没有一棵是外部研究级金标准验证；"
                         "本表是\"与作者注释的一致率\"口径下的读数材料，不是临床结论。")),
    }