#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R13 KB-EVALMAP-LAND · step 3: mechanical tally of the two independent blind vote tables.

Does (never guesses):
  1. asserts both vote tables exist, have 91 / 10 data rows, unique keys, key set == worklist key set,
     no empty reviewer_id / mapping_evidence, every non-empty evaluation_cl_id resolves in the frozen OBO,
     derivation_rule within the controlled vocab, no A4-score-like wording inside the votes;
  2. computes row-level raw agreement on evaluation_cl_id (string equality incl. both empty) and
     Cohen's kappa on the 3-class mapping outcome (same_as_production / resolved_by_review /
     no_acceptable_cl_mapping) — **descriptive only, no pass threshold** (口径令);
  3. writes the disagreement list, ANONYMISED into option A / option B (reviewer identities hidden),
     as the adjudication request for the anonymous third adjudicator (R3).

口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。
"""
import collections
import csv
import json
import os
import re
import sys

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACK = os.path.join(OUT, "blind_pack")
OBO = "/mnt/D/OcularKB/ocularkb/rag/ontology/cl-base.obo"
sys.path.insert(0, "/mnt/D/EyeKB/plans/oss_check_20261019/scorer_guard_20261020")
from cl_cl_audit import load_cl  # noqa: E402

TERMS = load_cl(OBO)
DERIV = {"identity_carry", "name_exact", "synonym_exact", "parent_term_review", "none"}
# words that must never appear in a blind vote (A4 score leakage)
FORBIDDEN = re.compile(r"(38\.89|77\.78|27\.78|50\.00|69\.98|55\.56|77\.44|94\.44|"
                       r"PER_CLUSTER|FIVE_CATEGORY|SENSITIVITY|same_cl|subsumed|wide_n|簇\s*\d)")


def read_votes(path):
    rows = list(csv.DictReader(open(path, encoding="utf-8"), delimiter="\t"))
    return rows


def classify(eval_id, prod_id):
    if not eval_id:
        return "no_acceptable_cl_mapping"
    if prod_id and eval_id == prod_id:
        return "same_as_production"
    return "resolved_by_review"


def kappa(a, b, cats):
    n = len(a)
    po = sum(1 for x, y in zip(a, b) if x == y) / n
    ca = collections.Counter(a)
    cb = collections.Counter(b)
    pe = sum((ca[c] / n) * (cb[c] / n) for c in cats)
    return None if pe == 1 else round((po - pe) / (1 - pe), 4), round(po, 4), round(pe, 4)


def main():
    wl = list(csv.DictReader(open(f"{PACK}/01_CANDIDATE_WORKLIST.tsv", encoding="utf-8"), delimiter="\t"))
    wkeys = [r["class_name_as_in_CANDIDATE_SET"] for r in wl]
    prod = {r["class_name_as_in_CANDIDATE_SET"]: r["prod_cl_id"] for r in wl}
    truth = list(csv.DictReader(open(f"{PACK}/02_TRUTH_SIDE_LABELS_A4.tsv", encoding="utf-8"), delimiter="\t"))
    tkeys = [r["label"] for r in truth]

    V = {}
    for rid in ("R1", "R2"):
        V[("cand", rid)] = read_votes(f"{PACK}/votes/votes_candidates_{rid}.tsv")
        V[("truth", rid)] = read_votes(f"{PACK}/votes/votes_truth_{rid}.tsv")

    problems = []
    for (kind, rid), rows in V.items():
        exp = wkeys if kind == "cand" else tkeys
        keys = [r["production_label_key"] for r in rows]
        if len(rows) != len(exp):
            problems.append(f"{kind}/{rid}: {len(rows)} rows != {len(exp)}")
        if len(set(keys)) != len(keys):
            problems.append(f"{kind}/{rid}: duplicate keys")
        if set(keys) != set(exp):
            problems.append(f"{kind}/{rid}: key set mismatch "
                            f"(missing {sorted(set(exp) - set(keys))[:5]}, extra {sorted(set(keys) - set(exp))[:5]})")
        for r in rows:
            if (r["reviewer_id"] or "").strip() != rid:
                problems.append(f"{kind}/{rid}: reviewer_id column = {r['reviewer_id']!r}")
            if not (r["mapping_evidence"] or "").strip():
                problems.append(f"{kind}/{rid}: empty mapping_evidence at {r['production_label_key']}")
            if not (r["adjudication_note_id"] or "").strip():
                problems.append(f"{kind}/{rid}: empty adjudication_note_id at {r['production_label_key']}")
            dr = (r["derivation_rule"] or "").strip()
            if dr not in DERIV:
                problems.append(f"{kind}/{rid}: derivation_rule {dr!r} at {r['production_label_key']}")
            ev = (r["evaluation_cl_id"] or "").strip()
            if ev and ev not in TERMS:
                problems.append(f"{kind}/{rid}: evaluation_cl_id {ev!r} not resolvable at {r['production_label_key']}")
            for col in ("evaluation_cl_id", "derivation_rule", "mapping_evidence", "adjudication_note_id"):
                m = FORBIDDEN.search(r[col] or "")
                if m:
                    problems.append(f"{kind}/{rid}: forbidden token {m.group(0)!r} in {col} at {r['production_label_key']}")
    if problems:
        print("[tally] VALIDATION FAIL:")
        for p in problems:
            print("  -", p)
        sys.exit(2)
    print("[tally] vote tables valid: 91+10 rows x 2 reviewers, keys unique & complete, "
          "all CL ids resolvable, no A4-score wording, derivation_rule in vocab")

    # ---------------- candidate side tally
    def index(rows):
        return {r["production_label_key"]: r for r in rows}

    c1, c2 = index(V[("cand", "R1")]), index(V[("cand", "R2")])
    agree, dis = [], []
    for k in wkeys:
        a = (c1[k]["evaluation_cl_id"] or "").strip()
        b = (c2[k]["evaluation_cl_id"] or "").strip()
        (agree if a == b else dis).append(k)
    agree_rate = len(agree) / len(wkeys)

    # kappa on 3-class mapping outcome (descriptive only)
    cats = ["same_as_production", "resolved_by_review", "no_acceptable_cl_mapping"]
    cls1 = [classify((c1[k]["evaluation_cl_id"] or "").strip(), prod[k]) for k in wkeys]
    cls2 = [classify((c2[k]["evaluation_cl_id"] or "").strip(), prod[k]) for k in wkeys]
    kap, po, pe = kappa(cls1, cls2, cats)

    # truth side
    t1, t2 = index(V[("truth", "R1")]), index(V[("truth", "R2")])
    tagree, tdis = [], []
    for k in tkeys:
        a = (t1[k]["evaluation_cl_id"] or "").strip()
        b = (t2[k]["evaluation_cl_id"] or "").strip()
        (tagree if a == b else tdis).append(k)

    stats = {
        "candidate_rows": len(wkeys),
        "agreement_rows": len(agree),
        "disagreement_rows": len(dis),
        "raw_agreement": round(agree_rate, 4),
        "kappa_3class": kap,
        "kappa_po": po,
        "kappa_pe": pe,
        "kappa_categories": cats,
        "kappa_note": "descriptive only; no pass threshold (caliber order)",
        "truth_rows": len(tkeys),
        "truth_agreement_rows": len(tagree),
        "truth_disagreement_rows": len(tdis),
        "truth_raw_agreement": round(len(tagree) / len(tkeys), 4),
        "disagreement_keys": dis,
        "truth_disagreement_keys": tdis,
    }
    json.dump(stats, open(f"{OUT}/checks/tally_stats.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)

    # ---------------- disagreement tables (both sides + anonymised options)
    with open(f"{OUT}/votes/disagreements_candidates.tsv", "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f, delimiter="\t", lineterminator="\n")
        wr.writerow(["production_label_key", "production_cl_id", "R1_evaluation_cl_id", "R1_rule",
                     "R2_evaluation_cl_id", "R2_rule"])
        for k in dis:
            wr.writerow([k, prod[k], c1[k]["evaluation_cl_id"], c1[k]["derivation_rule"],
                         c2[k]["evaluation_cl_id"], c2[k]["derivation_rule"]])
    with open(f"{OUT}/votes/disagreements_truth.tsv", "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f, delimiter="\t", lineterminator="\n")
        wr.writerow(["production_label_key", "R1_evaluation_cl_id", "R1_rule", "R2_evaluation_cl_id", "R2_rule"])
        for k in tdis:
            wr.writerow([k, t1[k]["evaluation_cl_id"], t1[k]["derivation_rule"],
                         t2[k]["evaluation_cl_id"], t2[k]["derivation_rule"]])

    # anonymised request for R3: option A / option B, order decided by a fixed rule (not reviewer id)
    # (A = the non-empty option if exactly one is non-empty, else the lexicographically smaller CL id)
    def anon(a, b):
        if bool(a) != bool(b):
            return (a, b) if a else (b, a)
        return (a, b) if a <= b else (b, a)

    def scrub(ev, rid_to_neutral=("R1", "R2")):
        """R3 must not see reviewer identities: strip RV-Rn-xx note ids and bare Rn tokens."""
        ev = re.sub(r"RV-R\d+-(?:T\d+|\d+)", "RV-XX", ev or "")
        for t in rid_to_neutral:
            ev = re.sub(rf"\b{t}\b", "XX", ev)
        return ev

    with open(f"{OUT}/checks/R3_REQUEST_candidates.tsv", "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f, delimiter="\t", lineterminator="\n")
        wr.writerow(["row_id", "production_label_key", "plain_label_key", "source_library",
                     "option_A_cl_id", "option_B_cl_id", "A_evidence", "B_evidence"])
        for i, k in enumerate(dis, 1):
            a, b = anon((c1[k]["evaluation_cl_id"] or "").strip(), (c2[k]["evaluation_cl_id"] or "").strip())
            ea = (c1[k] if (c1[k]["evaluation_cl_id"] or "").strip() == a else c2[k])["mapping_evidence"]
            eb = (c1[k] if (c1[k]["evaluation_cl_id"] or "").strip() == b else c2[k])["mapping_evidence"]
            if a == b:  # both non-empty but from different rows: use the row that carries each id
                ea = c1[k]["mapping_evidence"] if (c1[k]["evaluation_cl_id"] or "").strip() == a else c2[k]["mapping_evidence"]
                eb = c1[k]["mapping_evidence"] if (c1[k]["evaluation_cl_id"] or "").strip() == b else c2[k]["mapping_evidence"]
            wlrow = next(r for r in wl if r["class_name_as_in_CANDIDATE_SET"] == k)
            wr.writerow([f"D{i:02d}", k, wlrow["plain_label_key"], wlrow["source_library_file"],
                         a or "(empty: no acceptable mapping)", b or "(empty: no acceptable mapping)",
                         scrub(ea), scrub(eb)])

    print(f"[tally] candidates: agreement {len(agree)}/{len(wkeys)} = {agree_rate:.4f}; "
          f"kappa(3-class) = {kap} (po={po}, pe={pe}); disagreements = {dis}")
    print(f"[tally] truth side: agreement {len(tagree)}/{len(tkeys)} = {len(tagree)/len(tkeys):.4f}; "
          f"disagreements = {tdis}")
    if dis:
        print("[tally] R3 needed for", len(dis), "candidate rows -> checks/R3_REQUEST_candidates.tsv")


if __name__ == "__main__":
    main()
