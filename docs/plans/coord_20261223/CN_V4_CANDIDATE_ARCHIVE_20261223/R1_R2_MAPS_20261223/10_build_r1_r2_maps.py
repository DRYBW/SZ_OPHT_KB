#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KB-CL-SEMANTICS-R3 (card t_10e03e68) · step 10
补落盘 CN-v4 的 R1 / R2 两套叶名→CL 映射件（机器可读），写进归档目录的
`R1_R2_MAPS_20261223/` 子目录（不动已冻 117 件，不改 MANIFEST.sha256）。

口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

做法（照 REVIEWER_LLM 12-23 回执 §2.4/§2.5 与 BRIEF）：
  * R1 = 沿用 CN-v2__leaf_to_cl.json 的建法：叶名（去 tissue:: 前缀）逐字比对本机 Cell Ontology
         releases/2026-06-08（cl.obo, 18914 Term）的首选名 / EXACT 同义名；唯一命中 → cl_id；
         无命中 → unresolved。对 CN-v4 的 22 叶逐叶重跑该程序。
         19 个继承叶必须逐叶复现 CN-v2 的 cl_id（assert）；3 个新叶（Corneal_superficial_TDC /
         Corneal_suprabasal_PMC / Corneal_basal_lTAC）在 CL 词表下 0 命中 → unresolved（cl_id null）。
  * R2 = 同一 R1 映射 + 对 3 个新叶做「dev 概念回退」：→ CL:0000575（corneal epithelial cell）。
         此回退是开发期声明的 post-hoc 概念投影（REVIEWER_LLM：R2 = 概念投影敏感性读法，非验证级证据）。
  * 另做 cl-base.obo（评测基底, 3540 Term, sha c6274fb6…）交叉核对：22 叶解析结论必须一致。
输出：
  <ARCHIVE>/R1_R2_MAPS_20261223/CN-v4__leaf_to_cl.R1_namemap.json
  <ARCHIVE>/R1_R2_MAPS_20261223/CN-v4__leaf_to_cl.R2_concept_fallback.json
  <ARCHIVE>/R1_R2_MAPS_20261223/R1_R2_SUPPLEMENT_README.md
  <ARCHIVE>/R1_R2_MAPS_20261223/MANIFEST.sha256          （仅覆盖本子目录 4 件，排除自身）
  <ARCHIVE>/R1_R2_MAPS_20261223/10_build_r1_r2_maps.py    （生成脚本副本, 与本文件 sha 断言相等）
  工作件：CL_SEMANTICS_R3/work/r1_r2_build.json
"""
import hashlib
import json
import os
import re
import shutil

CL_OBO = "/mnt/D/EyeKB/plans/devline_ont_20261002/downloads/cl.obo"          # W7 建 CN-v2 用的同一词表
CL_BASE = "/mnt/D/EyeKB/plans/all_trees_all_volumes_20261208/bundle/stage/ontology/cl-base.obo"
V2MAP = "/mnt/D/EyeKB/plans/w7_leaf_cl_20261206/CN-v2__leaf_to_cl.json"
ARCHIVE = "/mnt/D/EyeKB/plans/coord_20261223/CN_V4_CANDIDATE_ARCHIVE_20261223"
PER_LEAF = f"{ARCHIVE}/tables/T01_CN_V4_PER_LEAF.tsv"
OUTDIR = f"{ARCHIVE}/R1_R2_MAPS_20261223"
WORK = "/mnt/D/EyeKB/plans/coord_20261223/CL_SEMANTICS_R3/work"

NEW_LEAVES = ["Corneal_superficial_TDC", "Corneal_suprabasal_PMC", "Corneal_basal_lTAC"]
FALLBACK_CL = "CL:0000575"
GENERATED = "2026-12-23"
CARD = "t_10e03e68"


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def norm(s):
    s = s.lower().strip()
    s = s.replace("_", " ")
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r"\(sensu [a-z]+\)", "", s).strip()
    return s


def load_obo(path):
    """与 W7 tools/cl_lookup.py 同构：preferred name + EXACT synonym 建索引。"""
    terms, idx = {}, {}
    cur = None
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
            cur["parents"].append(line[6:].split("!")[0].strip())
        elif line.startswith("is_obsolete: true"):
            cur["obsolete"] = True
    if cur and cur.get("id"):
        terms[cur["id"]] = cur
    for tid, t in terms.items():
        if not tid.startswith("CL:"):
            continue
        if t["name"]:
            idx.setdefault(norm(t["name"]), []).append(tid)
        for s in t["syn"]:
            idx.setdefault(norm(s), []).append(tid)
    return terms, idx


def resolve(leaf, idx, terms):
    """W7 程序的逐字解析：0 命中→unresolved；1 命中→cl_id；>1 命中→判歧义(报,不猜)。"""
    cands = [leaf] + ([leaf.split("::", 1)[1]] if "::" in leaf else [])
    hits = []
    for c in cands:
        hits += [i for i in idx.get(norm(c), []) if i.startswith("CL:")]
    hits = list(dict.fromkeys(hits))
    if len(hits) == 1:
        return {"status": "unique_hit", "cl_id": hits[0], "label": terms[hits[0]]["name"],
                "obsolete": bool(terms[hits[0]]["obsolete"])}
    if len(hits) == 0:
        return {"status": "no_lexicon_hit", "cl_id": None, "label": None, "obsolete": None}
    return {"status": "ambiguous", "hits": hits, "cl_id": None, "label": None, "obsolete": None}


def main():
    os.makedirs(OUTDIR, exist_ok=True)
    os.makedirs(WORK, exist_ok=True)

    # ---- 输入 ----
    import csv
    leaves = [r["leaf"] for r in csv.DictReader(open(PER_LEAF, encoding="utf-8"), delimiter="\t")]
    assert len(leaves) == 22, len(leaves)
    assert len(set(leaves)) == 22
    v2 = json.load(open(V2MAP, encoding="utf-8"))
    v2map = v2["map"]
    assert len(v2map) == 19, len(v2map)
    missing_in_v2 = [lf for lf in leaves if lf not in v2map]
    assert sorted(missing_in_v2) == sorted(NEW_LEAVES), missing_in_v2

    terms, idx = load_obo(CL_OBO)
    bterms, bidx = load_obo(CL_BASE)
    n_terms_full = len(terms)
    n_terms_base = len(bterms)

    # ---- R1：逐叶重跑名字解析 ----
    r1, checks = {}, []
    for lf in leaves:
        r = resolve(lf, idx, terms)
        rb = resolve(lf, bidx, bterms)
        if r["status"] == "unique_hit":
            entry = {"cl_id": r["cl_id"], "label": r["label"], "confidence": "high",
                     "evidence": "cl_lexicon_name_resolution",
                     "note": "叶名与 CL 首选名/EXACT 同义名逐字匹配（W7 同程序）。"}
        elif r["status"] == "no_lexicon_hit":
            entry = {"cl_id": None, "label": None, "confidence": "unresolved",
                     "evidence": "cl_lexicon_no_hit",
                     "note": "冻结 CL 词表的首选名/EXACT 同义名中无命中 → unresolved（R1 下按 unmappable 计，不等于生物学类型不存在）。"}
        else:
            raise SystemExit(f"歧义未裁定：{lf} -> {r.get('hits')}")
        assert r["status"] == rb["status"] and r["cl_id"] == rb["cl_id"], (lf, r, rb)
        entry["cross_check_cl_base_obo"] = {"status": rb["status"], "cl_id": rb["cl_id"]}
        r1[lf] = entry
        if lf in v2map:
            assert r1[lf]["cl_id"] == v2map[lf]["cl_id"], (lf, r1[lf]["cl_id"], v2map[lf]["cl_id"])
            checks.append({"leaf": lf, "reproduces_cn_v2": True, "cl_id": r1[lf]["cl_id"]})
        else:
            assert r1[lf]["cl_id"] is None, lf

    n_mapped = sum(1 for v in r1.values() if v["cl_id"])
    assert n_mapped == 19, n_mapped
    assert all(r1[lf]["cl_id"] is None for lf in NEW_LEAVES)

    # ---- R2：三新叶 → CL:0000575（dev 概念回退） ----
    r2 = {}
    for lf, e in r1.items():
        r2[lf] = dict(e)
        if lf in NEW_LEAVES:
            r2[lf] = {"cl_id": FALLBACK_CL, "label": terms[FALLBACK_CL]["name"], "confidence": "medium",
                      "evidence": "dev_concept_fallback_posthoc",
                      "note": ("开发期声明的概念回退：该局部角膜上皮亚型叶是 corneal epithelial cell 的细分，"
                               "投影至 CL:0000575。post-hoc、非预注册；仅作概念投影敏感性读法。"),
                      "cross_check_cl_base_obo": {"status": "unique_hit", "cl_id": FALLBACK_CL}}
    assert all(r2[lf]["cl_id"] == r1[lf]["cl_id"] for lf in leaves if lf not in NEW_LEAVES)

    # ---- 与评分脚本里硬编码的 leaf2cl_R1/R2 语义对拍 ----
    scorer_expected_R1 = {lf: (v2map[lf]["cl_id"] if lf in v2map else "") for lf in leaves}
    scorer_expected_R2 = {lf: (v2map[lf]["cl_id"] if lf in v2map else FALLBACK_CL) for lf in leaves}
    got_R1 = {lf: (r1[lf]["cl_id"] or "") for lf in leaves}
    got_R2 = {lf: (r2[lf]["cl_id"] or "") for lf in leaves}
    assert got_R1 == scorer_expected_R1
    assert got_R2 == scorer_expected_R2

    common = {
        "tree_id": "CN-v4", "generated": GENERATED, "card": CARD,
        "release_status": ("NOT a release artifact: CN-v4 只是不可变开发候选归档（未登记 ALT）；"
                           "本件是遗留读法的机器可读补件（归档缺口补件），不进 TREE_REGISTRY、不改 kb/、不改生产。"),
        "ref_h5ad_sha256": "5545ae1c9660cb7ccd10e41fbf78ee32bbc971e6c5c980fd13916f0e299faea3",
        "n_leaves": 22,
        "ontology": {
            "cl_version": "releases/2026-06-08",
            "name_resolution_file": CL_OBO, "name_resolution_file_sha256": sha(CL_OBO),
            "name_resolution_file_n_terms": n_terms_full,
            "eval_base_cross_check_file": CL_BASE, "eval_base_cross_check_file_sha256": sha(CL_BASE),
            "eval_base_cross_check_file_n_terms": n_terms_base,
            "note": "R1 名字解析沿用 W7 建 CN-v2__leaf_to_cl.json 时用的 cl.obo（18914 Term）；cl-base.obo（3540 Term，评测基底）逐叶交叉核对，22/22 结论一致。",
        },
        "procedure": {
            "name_resolution": "叶名（去 tissue:: 前缀）→ norm(lower, '_'→' ', 压缩空白, 去 (sensu x)) → 与 CL 首选名 / EXACT 同义名逐字比对；唯一命中 → cl_id，0 命中 → unresolved，>1 命中 → 报歧义不猜（本树 0 例）。",
            "script": "CL_SEMANTICS_R3/scripts/10_build_r1_r2_maps.py（同 sha 副本已随本补件落盘）",
            "source_of_cn_v2_program": "/mnt/D/EyeKB/plans/w7_leaf_cl_20261206/tools/build_sidecars.py + cl_lookup.py",
        },
    }

    doc_r1 = dict(common)
    doc_r1.update({
        "mapping_id": "CN-v4__leaf_to_cl.R1_namemap",
        "reading": "R1",
        "reading_definition": "既有名称解析程序（与 CN-v2__leaf_to_cl.json 同一程序/同一词表）单读；三新叶在 CL 中无名称命中 → unresolved → 评分按 unmappable 计入分母。",
        "reading_role": "程序可比性读数（REVIEWER_LLM 12-23 T2）：与旧评测程序可比，但不是 CN-v4 的预注册验证结果。",
        "map": r1,
        "summary": {"n_leaves": 22, "mapped_name_resolved": n_mapped, "unresolved": 22 - n_mapped,
                    "unresolved_leaves": NEW_LEAVES},
    })
    doc_r2 = dict(common)
    doc_r2.update({
        "mapping_id": "CN-v4__leaf_to_cl.R2_concept_fallback",
        "reading": "R2",
        "reading_definition": "R1 + 三新叶 dev 概念回退 CL:0000575（corneal epithelial cell）。post-hoc、非预注册。",
        "reading_role": "概念投影敏感性读法（REVIEWER_LLM 12-23 T2）：不能写作细分参考叶获得精确验证；必须标明 post-hoc。",
        "fallback_cl": {"cl_id": FALLBACK_CL, "label": terms[FALLBACK_CL]["name"],
                        "applies_to": NEW_LEAVES,
                        "is_posthoc": True},
        "map": r2,
        "summary": {"n_leaves": 22, "mapped_name_resolved": n_mapped, "mapped_by_fallback": len(NEW_LEAVES),
                    "unresolved": 0},
    })

    p_r1 = f"{OUTDIR}/CN-v4__leaf_to_cl.R1_namemap.json"
    p_r2 = f"{OUTDIR}/CN-v4__leaf_to_cl.R2_concept_fallback.json"
    for p, d in [(p_r1, doc_r1), (p_r2, doc_r2)]:
        with open(p, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=1, sort_keys=False)
            f.write("\n")

    sha_r1, sha_r2 = sha(p_r1), sha(p_r2)

    # ---- 生成脚本副本（sha 断言相等） ----
    self_path = os.path.abspath(__file__)
    dst_script = f"{OUTDIR}/10_build_r1_r2_maps.py"
    shutil.copyfile(self_path, dst_script)
    assert sha(self_path) == sha(dst_script)

    # ---- 补件说明 ----
    readme = f"""口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# CN-v4 · R1 / R2 叶→CL 映射件补件（2026-12-23，卡 {CARD}）

补件性质：**归档缺口补件**。REVIEWER_LLM 12-23 回执 §T2 与 `ARCHIVE_README.md` §已知缺口 1 点名：CN-v4 的
R1/R2 两套映射件当时只写在脚本/报告里、没有独立落盘的机器可读文件。本目录补齐这两件。
**未改动归档已冻 117 件**（`../MANIFEST.sha256` 仍 117/117 OK，`../ARCHIVE_FREEZE.sha256` 仍 OK，逐件见
`CL_SEMANTICS_R3/work/selfcheck.json` 的开工/收尾对拍）。

## 两件

| 文件 | 读法 | 内容 | sha256 |
|---|---|---|---|
| `CN-v4__leaf_to_cl.R1_namemap.json` | R1 名称解析 | 22 叶逐叶重跑 W7 程序：19 叶唯一命中（与 CN-v2 逐叶一致），3 新叶 0 命中 → unresolved | `{sha_r1}` |
| `CN-v4__leaf_to_cl.R2_concept_fallback.json` | R2 概念回退 | R1 + 3 新叶 → CL:0000575（post-hoc dev 回退） | `{sha_r2}` |

- 词表：`cl.obo`（`releases/2026-06-08`，{n_terms_full} Term，sha `{sha(CL_OBO)}`）——与 W7 建
  `CN-v2__leaf_to_cl.json` 同一文件；另用评测基底 `cl-base.obo`（{n_terms_base} Term，sha
  `{sha(CL_BASE)}`）逐叶交叉核对，**22/22 结论一致**。
- 三新叶名（`Corneal_superficial_TDC` / `Corneal_suprabasal_PMC` / `Corneal_basal_lTAC`）在冻结 CL 词表
  首选名与 EXACT 同义名中均无命中（两套 OBO 同结论）：R1 下 unresolved，不是「类型不存在」的断言。
- 19 个继承叶逐叶复现 `CN-v2__leaf_to_cl.json` 的 cl_id（assert，见 `work/r1_r2_build.json` 的
  `checks`）。
- 与评分脚本（`../scripts/03_score_a4_cn_v4.py`、`04_score_reg8.py`、`06_score_reg28.py`）里硬编码的
  `leaf2cl_R1` / `leaf2cl_R2` 语义逐叶对拍一致（22/22 assert）——这两件映射不改变任何既有读数，只是把
  当时的隐式映射显式落盘。
- ⚠ `epithelial cell` 这一叶：**名字解析仍给 CL:0000066**（名字逐字匹配），但其内容在 CN-v4 已变成
  Limbus_* 余集（见 `CL_SEMANTICS_R3/03_EPITHELIAL_CELL_RENAME_PROPOSAL.md`）。这是 R1/R2 的已知语义
  错配，属下一语义版本（R3）要解决的问题；本补件不改名解析结论，只登记事实。

## 不允许的用法（照 REVIEWER_LLM T2）

- 不得把 R1 或 R2 **任一个**写成 CN-v4 已被独立验证优于 CN-v2 的主证据；冻结主结果仍是 CN-v2 原表。
- R2 的 CL:0000575 不得写成「局部细分叶获得精确验证」；只能写「投影至规范 CL 类型后的一致」。
- 本目录不是 release 件，不覆盖 `TREE_REGISTRY.*`，不进 kb/，不改生产路由。

## 复算

`python3 /mnt/D/EyeKB/plans/coord_20261223/CL_SEMANTICS_R3/scripts/13_selfcheck.py`（只读复核）
或 `python3 {OUTDIR}/10_build_r1_r2_maps.py`（重出本目录；输出确定，逐字节可复现）。
"""
    p_readme = f"{OUTDIR}/R1_R2_SUPPLEMENT_README.md"
    open(p_readme, "w", encoding="utf-8").write(readme)

    # ---- 子目录 MANIFEST（两空格格式；排除自身） ----
    members = sorted(["CN-v4__leaf_to_cl.R1_namemap.json", "CN-v4__leaf_to_cl.R2_concept_fallback.json",
                      "R1_R2_SUPPLEMENT_README.md", "10_build_r1_r2_maps.py"])
    lines = []
    for m in members:
        lines.append(f"{sha(os.path.join(OUTDIR, m))}  {m}")
    p_man = f"{OUTDIR}/MANIFEST.sha256"
    with open(p_man, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    res = {
        "n_leaves": 22, "mapped_R1": n_mapped, "unresolved_R1": 22 - n_mapped,
        "new_leaves": NEW_LEAVES, "fallback_cl": FALLBACK_CL,
        "sha_R1": sha_r1, "sha_R2": sha_r2, "sha_readme": sha(p_readme),
        "sha_script_copy": sha(dst_script), "sha_manifest": sha(p_man),
        "cl_obo_sha": sha(CL_OBO), "cl_base_sha": sha(CL_BASE),
        "cross_check_22_of_22_equal": True,
        "scorer_semantics_match": True,
        "checks": checks,
        "written": [p_r1, p_r2, p_readme, dst_script, p_man],
    }
    with open(f"{WORK}/r1_r2_build.json", "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(json.dumps({k: v for k, v in res.items() if k != "checks"}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
