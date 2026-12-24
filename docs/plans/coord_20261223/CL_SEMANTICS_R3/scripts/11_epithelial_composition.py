#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KB-CL-SEMANTICS-R3 (card t_10e03e68) · step 11
只读取证：
  (a) CN-v4 22 叶的盲评用「叶档案」（不含任何得分/正确性读数）；
  (b) `epithelial cell` 剩余叶的实际组成（抽样 1,500 + dev-20 池 97,295 的总体口径），
      按组成（不是按前缀）判断能否规范映射到某个 limbal CL 类型；
  (c) 冻结 CL（cl-base.obo / cl.obo）里与角膜缘上皮相关的候选规范类型、父子链与最具体共同祖先。

口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

输出：
  work/epithelial_composition.json
  tables/T01_BLIND_LEAF_DOSSIER_22LEAVES.tsv
  tables/T02_EPITHELIAL_RESIDUAL_COMPOSITION.tsv
  tables/T03_LIMBAL_CL_ANCHOR_CANDIDATES.tsv
"""
import csv
import hashlib
import json
import os
import re
import sys

import anndata as ad
import pandas as pd

ARCHIVE = "/mnt/D/EyeKB/plans/coord_20261223/CN_V4_CANDIDATE_ARCHIVE_20261223"
REF4 = f"{ARCHIVE}/cn_ref_v4.h5ad"
D002 = "/mnt/D/OcularKB/data/D002_ocularsurface/D002_allcells_578K.h5ad"
CL_OBO = "/mnt/D/EyeKB/plans/devline_ont_20261002/downloads/cl.obo"
CL_BASE = "/mnt/D/EyeKB/plans/all_trees_all_volumes_20261208/bundle/stage/ontology/cl-base.obo"
OUT = "/mnt/D/EyeKB/plans/coord_20261223/CL_SEMANTICS_R3"
sys.path.insert(0, "/mnt/D/EyeKB/plans/refmap_plan_20261201")
from subset_lib import read_obs  # noqa: E402

NEW_LEAVES = ["Corneal_superficial_TDC", "Corneal_suprabasal_PMC", "Corneal_basal_lTAC"]
CHEN = {"chen_cornea", "chen_limbus", "chen_sclera", "chen_pub_GSE153515"}
SEED, N_DEV = 2026, 20


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def load_obo(path):
    terms, cur = {}, None
    for line in open(path, encoding="utf-8"):
        line = line.rstrip("\n")
        if line == "[Term]":
            if cur and cur.get("id"):
                terms[cur["id"]] = cur
            cur = {"id": None, "name": None, "syn": [], "parents": [], "obsolete": False}
            continue
        if line.startswith("[") and line != "[Term]":
            if cur and cur.get("id"):
                terms[cur["id"]] = cur
            cur = None
            continue
        if cur is None:
            continue
        if line.startswith("id: "):
            cur["id"] = line[4:].strip()
        elif line.startswith("name: "):
            cur["name"] = line[6:].strip()
        elif line.startswith("synonym: "):
            m = re.match(r'synonym: "(.*?)" (EXACT|RELATED|BROAD|NARROW)', line)
            if m and m.group(2) == "EXACT":
                cur["syn"].append(m.group(1))
        elif line.startswith("is_a: "):
            cur["parents"].append(line[6:].split("!")[0].split("{")[0].strip())
        elif line.startswith("is_obsolete: true"):
            cur["obsolete"] = True
    if cur and cur.get("id"):
        terms[cur["id"]] = cur
    return terms


def anc(terms, tid):
    seen, stack = set(), list(terms.get(tid, {}).get("parents", []))
    while stack:
        p = stack.pop()
        if p in seen or p not in terms:
            continue
        seen.add(p)
        stack.extend(terms.get(p, {}).get("parents", []))
    return seen


def lca(terms, tids):
    sets = [anc(terms, t) | {t} for t in tids]
    common = set.intersection(*sets)
    common = {c for c in common if c.startswith("CL:") and c in terms}
    if not common:
        return None
    # 最具体共同祖先 = 共同祖先里 is_a 深度最大者（CL 内）
    depths = {c: len(anc(terms, c)) for c in common}
    mx = max(depths.values())
    best = sorted([c for c, d in depths.items() if d == mx])
    return [(b, terms[b]["name"]) for b in best]


def main():
    os.makedirs(f"{OUT}/tables", exist_ok=True)
    os.makedirs(f"{OUT}/work", exist_ok=True)

    a = ad.read_h5ad(REF4, backed="r")
    obs = a.obs.copy()
    leaves = sorted(obs["cell_type"].astype(str).unique())
    assert len(leaves) == 22

    # ---------- (a) 盲评用叶档案（无任何得分列） ----------
    rows = []
    for i, lf in enumerate(leaves, 1):
        sub = obs[obs["cell_type"].astype(str) == lf]
        auth = sub["author_cell_type"].astype(str).value_counts()
        top = ";".join(f"{k}:{v}" for k, v in auth.head(6).items())
        st = sub["study"].astype(str).value_counts().sort_index()
        rows.append({
            "local_leaf_id": f"CNV4:L{i:02d}",
            "display_name": lf,
            "majorclass": str(sub["majorclass"].astype(str).mode()[0]),
            "is_new_leaf_in_cn_v4": lf in NEW_LEAVES,
            "n_cells_ref": int(len(sub)),
            "n_donors": int(sub["donor_id"].nunique()),
            "n_studies": int(sub["study"].nunique()),
            "authors_labels_top": top,
            "author_label_n_distinct": int(auth.size),
            "studies": ";".join(f"{k}:{v}" for k, v in st.items()),
            "leaf_definition_short": None,
        })
    # 显式补上四类解释（不由条件式缩写）
    defs = {
        "Corneal_superficial_TDC": "作者标签 Corneal_superficial_TDC 的细胞（D002 author_cell_type 层，原属 CN-v2 的 epithelial cell 叶）",
        "Corneal_suprabasal_PMC": "作者标签 Corneal_suprabasal_PMC 的细胞（同上）",
        "Corneal_basal_lTAC": "作者标签 Corneal_basal_lTAC 的细胞（同上）",
        "epithelial cell": "CN-v2 `epithelial cell` 叶的余集：cell_type='epithelial cell' 且作者标签不在三条角膜分支里（即 Limbus_* 四个作者标签）",
    }
    for r in rows:
        lf = r["display_name"]
        if lf in defs:
            r["leaf_definition_short"] = defs[lf]
        elif r["leaf_definition_short"] is None:
            r["leaf_definition_short"] = "CN-v2 继承叶：cell_type 与 CN-v2 同叶逐细胞相同（18 个未重组叶之一）"
    df = pd.DataFrame(rows)
    df.to_csv(f"{OUT}/tables/T01_BLIND_LEAF_DOSSIER_22LEAVES.tsv", sep="\t", index=False)

    # ---------- (b) epithelial cell 剩余叶的实际组成 ----------
    res = obs[obs["cell_type"].astype(str) == "epithelial cell"]
    auth_s = res["author_cell_type"].astype(str).value_counts()
    study_s = res["study"].astype(str).value_counts()
    tissue_s = res["tissue"].astype(str).value_counts()

    # dev-20 池（总体）口径：从 D002 obs 复算（与 01_build_cn_v4.py 同 donor 抽样）
    h = __import__("h5py").File(D002, "r")
    o2 = read_obs(h)
    h.close()
    lg = o2["celltype_legency"].astype(str).str.contains("Fetal", na=False)
    o2 = o2[~lg]
    chen = o2[o2["study"].astype(str).isin(CHEN)]
    donors = sorted(chen["donor_id"].astype(str).unique())
    rng = __import__("numpy").random.default_rng(SEED)
    rng.shuffle(donors)
    dev = set(donors[:N_DEV])
    pool = chen[chen["donor_id"].astype(str).isin(dev)]
    epi_pool = pool[pool["cell_type"].astype(str) == "epithelial cell"]
    auth_p = epi_pool["author_cell_type"].astype(str).value_counts()
    res_pool = epi_pool[~epi_pool["author_cell_type"].astype(str).isin(NEW_LEAVES)]
    auth_rp = res_pool["author_cell_type"].astype(str).value_counts()
    study_rp = res_pool["study"].astype(str).value_counts()
    tissue_rp = res_pool["tissue"].astype(str).value_counts()
    donor_rp = res_pool["donor_id"].nunique()

    comp_rows = []
    for k, v in auth_rp.items():
        comp_rows.append({"scope": "pool_dev20_residual(31,872)", "axis": "author_cell_type",
                          "value": k, "n": int(v), "frac": round(v / len(res_pool), 4)})
    for k, v in auth_s.items():
        comp_rows.append({"scope": "sampled_ref_v4(1,500)", "axis": "author_cell_type",
                          "value": k, "n": int(v), "frac": round(v / len(res), 4)})
    for k, v in study_rp.items():
        comp_rows.append({"scope": "pool_dev20_residual(31,872)", "axis": "study", "value": k,
                          "n": int(v), "frac": round(v / len(res_pool), 4)})
    for k, v in study_s.items():
        comp_rows.append({"scope": "sampled_ref_v4(1,500)", "axis": "study", "value": k,
                          "n": int(v), "frac": round(v / len(res), 4)})
    for k, v in tissue_rp.items():
        comp_rows.append({"scope": "pool_dev20_residual(31,872)", "axis": "tissue", "value": k,
                          "n": int(v), "frac": round(v / len(res_pool), 4)})
    for k, v in tissue_s.items():
        comp_rows.append({"scope": "sampled_ref_v4(1,500)", "axis": "tissue", "value": k,
                          "n": int(v), "frac": round(v / len(res), 4)})
    pd.DataFrame(comp_rows).to_csv(f"{OUT}/tables/T02_EPITHELIAL_RESIDUAL_COMPOSITION.tsv",
                                   sep="\t", index=False)

    # ---------- (c) CL 候选规范类型 + 父子链 ----------
    tb = load_obo(CL_BASE)
    tf = load_obo(CL_OBO)
    cand_ids = ["CL:4033093", "CL:0000575", "CL:1000432", "CL:0000066", "CL:0000036",
                "CL:0000357", "CL:1000085", "CL:2000084"]
    cand_rows = []
    for cid in cand_ids:
        t = tb.get(cid) or tf.get(cid)
        assert t, cid
        chain = []
        cur = cid
        while cur and len(chain) < 12:
            chain.append(f"{cur} {tb.get(cur, tf.get(cur, {})).get('name', '?')}")
            ps = (tb.get(cur) or tf.get(cur) or {}).get("parents", [])
            cur = ps[0] if ps else None
        cand_rows.append({
            "cl_id": cid, "name": t["name"], "in_cl_base": cid in tb, "in_cl_obo": cid in tf,
            "n_is_a_parents": len(t["parents"]),
            "parents": ";".join(t["parents"]), "exact_synonyms": ";".join(t["syn"][:6]),
            "is_a_chain": " > ".join(chain),
            "covers_residual_basal_LSC_LPC": "partial" if cid == "CL:4033093" else "",
        })
    pd.DataFrame(cand_rows).to_csv(f"{OUT}/tables/T03_LIMBAL_CL_ANCHOR_CANDIDATES.tsv",
                                   sep="\t", index=False)

    lca_base = lca(tb, ["CL:4033093", "CL:1000432", "CL:0000575"])
    lca_full = lca(tf, ["CL:4033093", "CL:1000432", "CL:0000575"])
    assert [x[0] for x in lca_base] == [x[0] for x in lca_full], (lca_base, lca_full)

    out = {
        "ref4_sha256": sha(REF4),
        "cl_base_sha256": sha(CL_BASE), "cl_obo_sha256": sha(CL_OBO),
        "leaves": 22,
        "epithelial_residual": {
            "sampled_n": int(len(res)),
            "sampled_donors": int(res["donor_id"].nunique()),
            "sampled_author_counts": {k: int(v) for k, v in auth_s.items()},
            "sampled_study_counts": {k: int(v) for k, v in study_s.items()},
            "sampled_tissue_counts": {k: int(v) for k, v in tissue_s.items()},
            "pool_epithelial_n": int(len(epi_pool)),
            "pool_epithelial_author_counts": {k: int(v) for k, v in auth_p.items()},
            "pool_residual_n": int(len(res_pool)),
            "pool_residual_donors": int(donor_rp),
            "pool_residual_author_counts": {k: int(v) for k, v in auth_rp.items()},
            "pool_residual_study_counts": {k: int(v) for k, v in study_rp.items()},
            "pool_residual_tissue_counts": {k: int(v) for k, v in tissue_rp.items()},
            "note": "池口径 = 01_build_cn_v4.py 的同一 dev-20 donor 抽样（seed 2026, N_DEV=20）；残差 = author 不在三条角膜分支者（全部为 Limbus_* 四个标签）。",
        },
        "cl_facts": {
            "CL:4033093": {"name": tb["CL:4033093"]["name"], "parents": tb["CL:4033093"]["parents"],
                           "children_in_base": [], "synonyms": tb["CL:4033093"]["syn"]},
            "lca_of_three_specific_terms": lca_base,
            "CL:0000066_parents": tb["CL:0000066"]["parents"],
            "conjunctival_goblet_children": [c for c, t in tb.items()
                                             if "CL:0000066" in t.get("parents", [])],
        },
    }
    # children of CL:4033093 / CL:0000066 in base
    out["cl_facts"]["CL:4033093"]["children_in_base"] = sorted(
        [c for c, t in tb.items() if "CL:4033093" in t.get("parents", [])])
    out["cl_facts"]["CL:0000066_children_in_base"] = sorted(
        [c for c, t in tb.items() if "CL:0000066" in t.get("parents", [])])

    with open(f"{OUT}/work/epithelial_composition.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(json.dumps(out["epithelial_residual"], ensure_ascii=False, indent=1))
    print("\nLCA:", lca_base)
    print("\nCL:0000066 children:", out["cl_facts"]["CL:0000066_children_in_base"])
    print("\nCL:4033093:", out["cl_facts"]["CL:4033093"])


if __name__ == "__main__":
    main()
