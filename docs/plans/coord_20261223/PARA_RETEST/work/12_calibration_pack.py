#!/usr/bin/env python3
"""KB-PARA-RETEST step 12: build the human-expert calibration pack for PI (REVIEWER_LLM §4.3 third point).

Sections:
  A. positive Direct calibration samples (full-text passage judged Direct in Part 1; any NEW-arm
     returned paragraph judged Direct in H-panel)
  B. expression-only boundary samples (Partial/expression_only in Part 1; scope=expression_only in H)
  C. random blind audit items (10 units sampled from the H-panel NEW arm, seed 20261223)
Each row carries blank vote columns (verdict_vote / scope_vote / reason_vote) and the rubric text.
"""
import csv
import json
import random
from pathlib import Path

OUT = Path("/mnt/D/EyeKB/plans/coord_20261223/PARA_RETEST")
P1 = OUT / "part1_ceiling"
HP = OUT / "part3_hpanel"
CP = HP / "CALIBRATION_PACK"
SEED = 20261223

RUBRIC = """# PI 人类专家校准包（KB-PARA-RETEST）

本包是给 PI/领域专家做**独立盲审校准**用的（REVIEWER_LLM §4.3 第三点）：模型间一致性不等于判据有效性。
请**只看每条给的段落文本**判断，不要查外部知识；拿不准就写 Unverifiable。

## 判据（与 v1.0 冻结 rubric 逐字一致）

Q1 verdict（5 级，恰选 1 个）：
- **Direct**：段落直接支持该主张（该基因被点名为该细胞类型的 marker / characteristic / 表达特征，
  且所述组织、阶段上下文一致）。
- **Partial**：段落支持主张的一部分，但组织、阶段、特异性或细胞类型层级不完全匹配。
- **Context only**：段落主题相关，但不支持这条具体主张。
- **Contradictory**：段落与所声称的关系相反。
- **Unverifiable**：从该段落无法核实该主张（或来源无法定位）。

Q2 scope（4 择 1）：
- **expression_only**：该细胞类型（被报道）表达该基因；不涉及能否区分它。
- **specific_discrimination**：该基因能区分/标识该细胞类型（特异性、富集、独占或定义性 marker）。
- **none**：无支持。
- **not_applicable**：Q1 = Context only / Contradictory / Unverifiable。

## 怎么填
`vote_sheet.tsv` 每行一条：在 `verdict_vote` 填 Direct|Partial|Context only|Contradictory|Unverifiable；
`scope_vote` 填 expression_only|specific_discrimination|none|not_applicable；`reason_vote` 一句话（≤30 词）。
**不要看 `notes` 列以外的提示**（`notes` 列只给该条的所属分区，如 A 阳性 / B 边界 / C 随机盲审）。
"""


def write_tsv(path, rows, cols):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, delimiter="\t", quoting=csv.QUOTE_MINIMAL,
                           lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: str(r.get(k, "")).replace("\t", " ").replace("\n", " ") for k in cols})


def main():
    CP.mkdir(parents=True, exist_ok=True)
    (CP / "CALIBRATION_README.md").write_text(RUBRIC)

    # ---- A/B from Part 1 ceiling
    crows = list(csv.DictReader(open(P1 / "ceiling_scored.tsv", encoding="utf-8"), delimiter="\t"))
    cands = json.load(open(P1 / "ceiling_candidates.json"))
    pack = []

    def passage_for(anon, best_label):
        ps = cands[anon]["passages"]
        if best_label and best_label != "none":
            for p in ps:
                if p["label"] == best_label:
                    return p["text"], p.get("section", ""), p["label"]
        if ps:
            return ps[0]["text"], ps[0].get("section", ""), ps[0]["label"]
        return "", "", ""

    for r in crows:
        if r["final_verdict"] == "Direct":
            txt, sec, lab = passage_for(r["anon_id"], r["best_passage"])
            pack.append({"pack_id": f"P1-DIR-{r['anon_id']}", "section": "A", "origin": "ceiling_fulltext",
                         "claim_text": "", "cell_type": "", "gene": r["gene"], "tissue": r["tissue"],
                         "stage": "", "pmid": r["pmid"], "journal": "", "year": "",
                         "section_label": f"{sec} [{lab}]", "passage": txt,
                         "notes": "A 阳性 Direct（Part 1 原文全 chunk 终判 Direct）"})
    # fill claim fields for Part 1 from diag_subset_25.tsv
    vis = {r["anon_id"]: r for r in csv.DictReader(open(P1 / "diag_subset_25.tsv", encoding="utf-8"),
                                                   delimiter="\t")}
    for p in pack:
        a = p["pack_id"].replace("P1-DIR-", "")
        v = vis[a]
        p["claim_text"], p["cell_type"], p["stage"] = v["claim_text"], v["cell_type"], v["stage"]
        p["journal"], p["year"] = v["journal"], v["year"]

    for r in crows:
        if r["final_verdict"] == "Partial" and r["final_scope"] == "expression_only":
            txt, sec, lab = passage_for(r["anon_id"], r["best_passage"])
            v = vis[r["anon_id"]]
            pack.append({"pack_id": f"P1-EXP-{r['anon_id']}", "section": "B",
                         "origin": "ceiling_fulltext", "claim_text": v["claim_text"],
                         "cell_type": v["cell_type"], "gene": r["gene"], "tissue": r["tissue"],
                         "stage": v["stage"], "pmid": r["pmid"], "journal": v["journal"],
                         "year": v["year"], "section_label": f"{sec} [{lab}]", "passage": txt,
                         "notes": "B 只有 expression-only 边界（Part 1 Partial/expression_only）"})

    # ---- supplementary ceiling scan (45 remaining units): extra positives / boundary samples
    S1 = OUT / "part1_ceiling_supp"
    srows = list(csv.DictReader(open(S1 / "ceiling_supp_scored.tsv", encoding="utf-8"), delimiter="\t"))
    scand = json.load(open(S1 / "ceiling_candidates_rest45.json"))
    svis = {r["anon_id"]: r for r in csv.DictReader(open(S1 / "diag_subset_rest45.tsv", encoding="utf-8"),
                                                    delimiter="\t")}

    def spassage(anon, best_label):
        ps = scand[anon]["passages"]
        if best_label and best_label != "none":
            for q in ps:
                if q["label"] == best_label:
                    return q["text"], q.get("section", ""), q["label"]
        if ps:
            return ps[0]["text"], ps[0].get("section", ""), ps[0]["label"]
        return "", "", ""

    for r in srows:
        v = svis[r["anon_id"]]
        if r["final_verdict"] == "Direct":
            txt, sec, lab = spassage(r["anon_id"], r["best_passage"])
            pack.append({"pack_id": f"P1S-DIR-{r['anon_id']}", "section": "A", "origin": "ceiling_fulltext_supp",
                         "claim_text": v["claim_text"], "cell_type": v["cell_type"], "gene": r["gene"],
                         "tissue": r["tissue"], "stage": v["stage"], "pmid": r["pmid"],
                         "journal": v["journal"], "year": v["year"],
                         "section_label": f"{sec} [{lab}]", "passage": txt,
                         "notes": "A 阳性 Direct（补充 ceiling 扫描 45 单元）"})
        elif r["final_verdict"] == "Partial" and r["final_scope"] == "expression_only":
            txt, sec, lab = spassage(r["anon_id"], r["best_passage"])
            pack.append({"pack_id": f"P1S-EXP-{r['anon_id']}", "section": "B",
                         "origin": "ceiling_fulltext_supp", "claim_text": v["claim_text"],
                         "cell_type": v["cell_type"], "gene": r["gene"], "tissue": r["tissue"],
                         "stage": v["stage"], "pmid": r["pmid"], "journal": v["journal"],
                         "year": v["year"], "section_label": f"{sec} [{lab}]", "passage": txt,
                         "notes": "B 只有 expression-only 边界（补充 ceiling 扫描 45 单元）"})

    # ---- H-panel
    hrows = list(csv.DictReader(open(HP / "scored_h.tsv", encoding="utf-8"), delimiter="\t"))
    paired = {r["unit_id"]: r for r in csv.DictReader(open(HP / "paired_units.tsv", encoding="utf-8"),
                                                      delimiter="\t")}
    for r in hrows:
        if r["arm"] != "new":
            continue
        p = paired[r["unit_id"]]
        base = {"claim_text": p["claim_text"], "cell_type": p["cell_type"], "gene": p["gene"],
                "tissue": p["tissue"], "stage": p["stage"], "pmid": p["new_pmid"],
                "journal": p["new_journal"], "year": p["new_year"],
                "section_label": p["new_section"], "passage": p["new_snippet"]}
        if r["final_verdict"] == "Direct":
            pack.append({"pack_id": f"HP-DIR-{r['anon_id']}", "section": "A", "origin": "H_new_arm",
                         **base, "notes": "A 阳性 Direct（H-panel NEW 臂返回段落终判 Direct）"})
        elif r["final_scope"] == "expression_only":
            pack.append({"pack_id": f"HP-EXP-{r['anon_id']}", "section": "B",
                         "origin": "H_new_arm", **base,
                         "notes": "B 只有 expression-only 边界（H-panel NEW 臂 scope=expression_only）"})

    # ---- C random blind audit (10 NEW-arm units)
    newrows = [r for r in hrows if r["arm"] == "new"]
    rng = random.Random(SEED)
    pick = rng.sample(newrows, 10)
    for r in pick:
        p = paired[r["unit_id"]]
        pack.append({"pack_id": f"HP-RND-{r['unit_id']}", "section": "C", "origin": "H_new_arm",
                     "claim_text": p["claim_text"], "cell_type": p["cell_type"], "gene": p["gene"],
                     "tissue": p["tissue"], "stage": p["stage"], "pmid": p["new_pmid"],
                     "journal": p["new_journal"], "year": p["new_year"],
                     "section_label": p["new_section"], "passage": p["new_snippet"],
                     "notes": "C 随机盲审（H-panel NEW 臂随机 10 条）"})

    for i, p in enumerate(pack, 1):
        p["vote_verdict"] = ""
        p["vote_scope"] = ""
        p["vote_reason"] = ""
    cols = ["pack_id", "section", "origin", "claim_text", "cell_type", "gene", "tissue", "stage",
            "pmid", "journal", "year", "section_label", "passage", "vote_verdict", "vote_scope",
            "vote_reason", "notes"]
    write_tsv(CP / "vote_sheet.tsv", pack, cols)
    counts = {"A": sum(1 for p in pack if p["section"] == "A"),
              "B": sum(1 for p in pack if p["section"] == "B"),
              "C": sum(1 for p in pack if p["section"] == "C"),
              "total": len(pack)}
    (CP / "CALIBRATION_PACK_SUMMARY.json").write_text(json.dumps(counts, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(counts, ensure_ascii=False))


if __name__ == "__main__":
    main()
