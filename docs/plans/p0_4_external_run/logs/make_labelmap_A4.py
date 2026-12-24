#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S11：A4 标签映射 LABEL_MAP_A4_v1.tsv（预注册 §4.2/§4.2b/§4.4；RUNBOOK §6）

程序 = work/gen_routing_and_labelmap.py::resolve_label（逐字复制同一实现，sha 记入本件；
      不改 cl_* 库、不手改任何 CL 号）。
obs 实际字符串为论文缩写（OBS-2 允许「可解释的别名」）；先做字符串展开到论文 10 个粗类名
（A14 词表；LPC/Limb.supra/TAC 三条即 §4.2b 冻结表），再按 §4.2 程序解析。
展开后应为 8 mapped / 2 unmappable（= 预注册 §4.3 预测）。
"""
import csv
import hashlib
import json
import os
import sys

SCR = "/mnt/D/EyeKB/plans/oss_check_20261019/scorer_guard_20261020"
sys.path.insert(0, SCR)
from cl_cl_audit import load_cl, norm, build_index, build_exact_index  # noqa: E402

CL_OBO = "/mnt/D/OcularKB/ocularkb/rag/ontology/cl-base.obo"
RUN = "/mnt/D/EyeKB/plans/p0_4_external_run"
PROC_SRC = "/mnt/D/EyeKB/plans/coord_20261221/p0_4_prereg_20261221/work/gen_routing_and_labelmap.py"

TERMS = load_cl(CL_OBO)
EXACT = build_exact_index(TERMS)
SYN = build_index(TERMS)


def _cand_keys(k):
    out = [k]
    if k.endswith("s"):
        out.append(k[:-1])
    if k.endswith("es"):
        out.append(k[:-2])
    return out


def resolve_label(name):
    """逐字同 work/gen_routing_and_labelmap.py::resolve_label。"""
    k = norm(name)
    if not k:
        return None, "none"
    keys = _cand_keys(k)
    for idx, tag in ((EXACT, "exact"), (SYN, "synonym")):
        for i, key in enumerate(keys):
            hits = idx.get(key, set())
            if hits:
                path = f"{tag}-{'raw' if i == 0 else 'plural'}"
                if len(hits) == 1:
                    return next(iter(hits)), path
                return sorted(hits, key=lambda t: (len(TERMS[t]["name"] or ""), t))[0], path + "-ambig"
    return None, "none"


# obs 缩写 → 论文 10 粗类名（A14 词表；每条给依据）
ALIAS = {
    "LPC": ("limbal progenitor cells", "section 4.2b frozen abbreviation table (paper: 'limbal progenitor cells (LPC)')"),
    "Limb.supra": ("limbal suprabasal epithelial cells", "section 4.2b frozen abbreviation table (paper: 'limbal suprabasal (Limb. supra)')"),
    "Cor.TAC": ("transient amplifying cells", "section 4.2b frozen abbreviation table (paper: 'corneal transient amplifying cells (TAC)')"),
    "Conj. ep.": ("conjunctival epithelial cells", "paper class name (A14) abbreviation; OBS-2 'explainable alias'"),
    "Cornea ep.": ("corneal epithelial cells", "paper class name (A14) abbreviation; OBS-2 'explainable alias'"),
    "Mela": ("melanocytes", "paper class name (A14) abbreviation; OBS-2 'explainable alias'"),
    "Goblet": ("goblet cells", "paper class name (A14) abbreviation; OBS-2 'explainable alias'"),
    "Immune": ("immune cells", "paper class name (A14) abbreviation; OBS-2 'explainable alias'"),
    "Fibro": ("fibroblasts", "paper class name (A14) abbreviation; OBS-2 'explainable alias'"),
    "Vasc.": ("vascular endothelial cells", "paper class name (A14) abbreviation; OBS-2 'explainable alias'"),
}

truth = [l.split("\t") for l in open(os.path.join(RUN, "03_blind/A4/truth_per_cell.tsv")).read().splitlines()]
labels = sorted(set(r[1] for r in truth[1:]))

rows = []
for lab in labels:
    if lab in ALIAS:
        exp, basis = ALIAS[lab]
    else:
        exp, basis = lab, "no alias (used as-is)"
    cid, path = resolve_label(exp)
    rows.append({"label": lab, "alias_expanded_to": exp, "alias_basis": basis,
                 "norm": norm(exp), "match_path": path,
                 "cl_id": cid or "", "cl_name": TERMS[cid]["name"] if cid else "",
                 "status": "mapped" if cid else "unmappable"})
op = os.path.join(RUN, "08_score/LABEL_MAP_A4_v1.tsv")
with open(op, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), delimiter="\t")
    w.writeheader()
    w.writerows(rows)
proc_sha = hashlib.sha256(open(PROC_SRC, "rb").read()).hexdigest()
meta = {"labels": len(rows), "mapped": sum(1 for r in rows if r["status"] == "mapped"),
        "unmappable": sum(1 for r in rows if r["status"] == "unmappable"),
        "procedure_sha256": proc_sha,
        "cl_obo_sha256": hashlib.sha256(open(CL_OBO, "rb").read()).hexdigest()}
json.dump(meta, open(os.path.join(RUN, "08_score/LABEL_MAP_A4_v1.meta.json"), "w"), ensure_ascii=False, indent=1)
for r in rows:
    print(f"{r['label']:14s} -> {r['alias_expanded_to']:34s} {r['match_path']:15s} {r['cl_id']:12s} {r['cl_name']}")
print(meta)
