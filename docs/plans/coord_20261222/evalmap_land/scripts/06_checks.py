#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R13 KB-EVALMAP-LAND · step 6: acceptance assertions (02_EVAL_MAPPING_SPEC §7 + 03 plan §6).

Every assertion is executed against the files on disk (not against a narrative). Writes
checks/VALIDATION_REPORT.txt and POSTCHECK.sha256 (the frozen-input sha after the run, to be
diffed against PRECHECK.sha256 → frozen artifacts must be byte-identical, zero rewrite).

口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。
"""
import collections
import csv
import hashlib
import io
import json
import os
import re
import sys

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PREV = "/mnt/D/EyeKB/plans/coord_20261222/cl_eval_mapping"
RUN = "/mnt/D/EyeKB/plans/p0_4_external_run"
OBO = "/mnt/D/OcularKB/ocularkb/rag/ontology/cl-base.obo"
MAP = f"{OUT}/markers_cl_eval_mapping_v1.0.tsv"
TMAP = f"{OUT}/eval_truth_map_A4_v1.0.tsv"
READ = f"{OUT}/05_A4_POSTHOC_EVALMAP_V1_READINGS.tsv"
ONT_VER = "cl/releases/2026-06-08|cl-base.obo|c6274fb65cdf740b983a06b74cb678814249d7f8e580c2ec9de54bf204a2b1c7"
REQ7 = ["production_label_key", "production_cl_id", "evaluation_cl_id", "mapping_status",
        "mapping_evidence", "ontology_version", "reviewer_status"]
MS = {"same_as_production", "resolved_by_review", "no_acceptable_cl_mapping",
      "pending_review", "unresolved_disagreement"}
RS = {"pending", "confirmed_2of2", "confirmed_tiebreak", "unresolved"}
DERIV = {"identity_carry", "name_exact", "synonym_exact", "parent_term_review", "none"}
FORBIDDEN = re.compile(r"(38\.89|77\.78|27\.78|50\.00|69\.98|55\.56|77\.44|94\.44|"
                       r"PER_CLUSTER|FIVE_CATEGORY|SENSITIVITY|wide_n|簇\s*\d)")

sys.path.insert(0, "/mnt/D/EyeKB/plans/oss_check_20261019/scorer_guard_20261020")
from cl_cl_audit import load_cl  # noqa: E402

TERMS = load_cl(OBO)
results = []


def check(name, cond, detail=""):
    results.append((name, bool(cond), detail))
    print(("PASS  " if cond else "FAIL  ") + name + ((" — " + str(detail)) if detail else ""))
    return bool(cond)


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    m = list(csv.DictReader(open(MAP, encoding="utf-8"), delimiter="\t"))
    tm = list(csv.DictReader(open(TMAP, encoding="utf-8"), delimiter="\t"))
    wl = list(csv.DictReader(open(f"{PREV}/04_CANDIDATE_UNIVERSE_WORKLIST.tsv", encoding="utf-8"),
                             delimiter="\t"))

    # ---------- coverage / uniqueness (spec §7)
    check("S1 coverage: candidate rows = 91", len(m) == 91, len(m))
    check("S2 coverage: truth rows = 10", len(tm) == 10, len(tm))
    keys = [r["production_label_key"] for r in m]
    check("S3 production_label_key unique (91)", len(set(keys)) == 91)
    check("S4 keys == candidate worklist keys",
          set(keys) == {r["class_name_as_in_CANDIDATE_SET"] for r in wl})
    check("S5 truth keys == LABEL_MAP_A4_v1 labels",
          {r["production_label_key"] for r in tm} ==
          {r["label"] for r in csv.DictReader(
              open(f"{RUN}/08_score/LABEL_MAP_A4_v1.tsv", encoding="utf-8"), delimiter="\t")})

    # ---------- required columns & vocab
    hdr = list(m[0].keys())
    check("S6 7 required columns present, in order", hdr[:7] == REQ7, hdr[:7])
    check("S7 no pending_review rows", not any(r["mapping_status"] == "pending_review" for r in m))
    check("S8 no reviewer_status=pending rows", not any(r["reviewer_status"] == "pending" for r in m))
    check("S9 mapping_status in vocab", all(r["mapping_status"] in MS for r in m),
          sorted({r["mapping_status"] for r in m}))
    check("S10 reviewer_status in vocab", all(r["reviewer_status"] in RS for r in m),
          sorted({r["reviewer_status"] for r in m}))
    check("S11 derivation_rule in vocab", all(r["derivation_rule"] in DERIV for r in m),
          dict(collections.Counter(r["derivation_rule"] for r in m)))
    check("S12 ontology_version single value & correct",
          {r["ontology_version"] for r in m} == {ONT_VER})
    check("S13 ontology_version single value in truth map",
          {r["ontology_version"] for r in tm} == {ONT_VER})

    # ---------- evidence & resolvability
    check("S14 every mapping_evidence non-empty", all(r["mapping_evidence"].strip() for r in m))
    check("S15 no A4 score token inside mapping_evidence / truth evidence",
          not any(FORBIDDEN.search(r["mapping_evidence"]) for r in m + tm))
    bad = [r["production_label_key"] for r in m if r["evaluation_cl_id"] and
           r["evaluation_cl_id"] not in TERMS]
    check("S16 every non-empty evaluation_cl_id resolves in frozen OBO", not bad, bad[:5])
    badt = [r["production_label_key"] for r in tm if r["evaluation_cl_id"] and
            r["evaluation_cl_id"] not in TERMS]
    check("S17 truth-side non-empty evaluation_cl_id resolves", not badt, badt[:5])
    check("S18 unresolved rows = 0 (else must be listed in limitations)",
          sum(1 for r in m if r["reviewer_status"] == "unresolved") == 0,
          sum(1 for r in m if r["reviewer_status"] == "unresolved"))
    check("S19 vote-type counts sum to 91",
          sum(1 for r in m if r["reviewer_status"] in
              ("confirmed_2of2", "confirmed_tiebreak", "unresolved")) == 91)
    # mapping_status <-> evaluation_cl_id consistency
    cons = all((r["mapping_status"] == "no_acceptable_cl_mapping") == (r["evaluation_cl_id"] == "")
               for r in m)
    check("S20 mapping_status no_acceptable_cl_mapping <=> empty evaluation_cl_id", cons)
    cons2 = all((r["mapping_status"] == "same_as_production") ==
                (bool(r["evaluation_cl_id"]) and r["evaluation_cl_id"] == r["production_cl_id"])
                for r in m)
    check("S21 mapping_status same_as_production <=> eval==prod (non-empty)", cons2)

    # ---------- vote tables present, complete, A4-free
    votes_ok = True
    for rid in ("R1", "R2"):
        vc = list(csv.DictReader(open(f"{OUT}/blind_pack/votes/votes_candidates_{rid}.tsv",
                                      encoding="utf-8"), delimiter="\t"))
        vt = list(csv.DictReader(open(f"{OUT}/blind_pack/votes/votes_truth_{rid}.tsv",
                                      encoding="utf-8"), delimiter="\t"))
        votes_ok &= (len(vc) == 91 and len(vt) == 10 and
                     set(x["production_label_key"] for x in vc) == set(keys) and
                     {x["reviewer_id"] for x in vc} == {rid})
        votes_ok &= not any(FORBIDDEN.search(" ".join(x.values())) for x in vc + vt)
    check("S22 both raw vote tables complete (91+10 each) and A4-free", votes_ok)
    r3 = list(csv.DictReader(open(f"{OUT}/r3_pack/r3_decisions.tsv", encoding="utf-8"),
                             delimiter="\t"))
    check("S23 R3 decisions = 3 rows, adjudicator_id R3, evidence non-empty",
          len(r3) == 3 and all(x["adjudicator_id"] == "R3" and x["r3_evidence"].strip() for x in r3))
    adj = list(csv.DictReader(open(f"{OUT}/adjudication_log.tsv", encoding="utf-8"), delimiter="\t"))
    check("S24 adjudication_log rows == tiebreak rows (3)", len(adj) == 3)
    check("S25 unreviewed-pending-free: blind pack manifest still verifies (pre-dispatch hash)",
          sha(f"{OUT}/blind_pack/MANIFEST_BLIND_PACK.sha256") ==
          open(f"{OUT}/checks/blind_pack_hash.txt", encoding="utf-8").read()
          .split("manifest_sha256      : ")[1].split("\n")[0])

    # ---------- truth-side companion reproduces the frozen truth map (not a change)
    lm = {r["label"]: (r["cl_id"] or "") for r in csv.DictReader(
        open(f"{RUN}/08_score/LABEL_MAP_A4_v1.tsv", encoding="utf-8"), delimiter="\t")}
    tm_map = {r["production_label_key"]: r["evaluation_cl_id"] for r in tm}
    check("S26 truth-side evaluation_cl_id == frozen LABEL_MAP_A4_v1 for all 10 rows",
          tm_map == lm, [k for k in lm if lm[k] != tm_map.get(k)])

    # ---------- A4 post-hoc readings: self-check + cross-check with R11 sensitivity table
    r11 = list(csv.DictReader(open(f"{PREV}/05_SENSITIVITY_A4_READONLY.tsv", encoding="utf-8"),
                              delimiter="\t"))
    rd = list(csv.DictReader(open(READ, encoding="utf-8"), delimiter="\t"))
    check("S27 readings table = 4 arms x 2 weights x 2 readings = 16 rows", len(rd) == 16, len(rd))
    key = lambda r: (r["arm"], r["weight"], r["reading_id"])
    r11_post = {key(r): r for r in r11 if r["reading_id"] == "POSTHOC_EVALMAP"}
    ours_post = {(r["arm"], r["weight"], "POSTHOC_EVALMAP"): r for r in rd
                 if r["reading_id"] == "POSTHOC_EVALMAP_V1"}
    mism = []
    for k, r in r11_post.items():
        o = ours_post[k]
        if (r["wide_n"], r["wide_pct"], r["strict_n"], r["strict_pct"]) != \
           (o["wide_n"], o["wide_pct"], o["strict_n"], o["strict_pct"]):
            mism.append((k, r["wide_n"], o["wide_n"]))
    check("S28 post-hoc readings reproduce R11 §05 sensitivity values exactly (8 cells)",
          not mism, mism)
    r11_frz = {key(r): r for r in r11 if r["reading_id"] == "FROZEN_MAIN"}
    ours_frz = {key(r): r for r in rd if r["reading_id"] == "FROZEN_MAIN"}
    mism2 = [k for k in r11_frz if (r11_frz[k]["wide_n"], r11_frz[k]["strict_n"]) !=
             (ours_frz[k]["wide_n"], ours_frz[k]["strict_n"])]
    check("S29 frozen readings reproduced exactly (8 cells)", not mism2, mism2)
    check("S30 is_main_track=YES only on FROZEN_MAIN rows",
          all((r["is_main_track"] == "YES") == (r["reading_id"] == "FROZEN_MAIN") for r in rd))
    check("S31 post_hoc=YES only on POSTHOC_EVALMAP_V1 rows",
          all((r["post_hoc"] == "YES") == (r["reading_id"] == "POSTHOC_EVALMAP_V1") for r in rd))
    # denom unchanged
    check("S32 denominators unchanged (cluster 18 / cell 22042)",
          all(int(r["denom"]) == (18 if r["weight"] == "cluster" else 22042) for r in rd))
    # guard-zero-impact + parallel pure-is_a column present
    sub_guard = sum(int(r["n_subsumed_blocked_root"]) + int(r["n_subsumed_deep"]) for r in rd)
    check("S33 coarseness guard blocks/deepens 0 pairs on A4 (guard has zero effect here)",
          sub_guard == 0, sub_guard)
    check("S34 pure-is_a parallel readout column present on every row",
          all(r["pure_isa_wide_n"] != "" and r["pure_isa_wide_pct"] != "" for r in rd))
    gv = list(csv.DictReader(open(f"{OUT}/06_GUARD_HOP_CHECK_V1.tsv", encoding="utf-8"),
                             delimiter="\t"))
    check("S35 guard hop check: 4 subsumed pairs, all 2 hops, all PASS",
          len(gv) == 4 and all(x["isa_hops"] == "2" and x["guard_rule_PASS"] == "PASS" for x in gv),
          [(x["arm"], x["cluster_or_label"], x["isa_hops"]) for x in gv])

    # ---------- mapping semantics vs touched labels
    touched = list(csv.DictReader(open(f"{OUT}/07_EVALMAP_TOUCHED_LABELS.tsv", encoding="utf-8"),
                                  delimiter="\t"))
    check("S36 touched labels (eval != prod) = 7, all resolved_by_review",
          len(touched) == 7 and all(r["mapping_status"] == "resolved_by_review" for r in touched),
          [r["production_label_key"] for r in touched])
    check("S37 kept_separate row resolved to CL:1000432 in v1",
          next(r for r in m if r["production_label_key"] == "conjunctival epithelial cell")
          ["evaluation_cl_id"] == "CL:1000432")

    # ---------- zero rewrite of frozen artifacts (post vs pre)
    pre = {}
    for ln in open(f"{OUT}/PRECHECK.sha256", encoding="utf-8"):
        if ln.startswith("#") or not ln.strip():
            continue
        h, p = ln.strip().split("  ", 1)
        pre[p] = h
    post_lines, drift = [], []
    for p, h in sorted(pre.items()):
        got = sha(p) if os.path.exists(p) else "MISSING"
        post_lines.append(f"{got}  {p}")
        if got != h:
            drift.append(p)
    open(f"{OUT}/POSTCHECK.sha256", "w", encoding="utf-8").write(
        "# R13 KB-EVALMAP-LAND post-run snapshot of the same frozen inputs + R11 files\n"
        "# diff vs PRECHECK.sha256 must be empty (zero rewrite)\n" + "\n".join(post_lines) + "\n")
    check("S38 frozen artifacts byte-identical pre vs post (zero rewrite)", not drift, drift)

    npass = sum(1 for _, ok, _ in results if ok)
    with open(f"{OUT}/checks/VALIDATION_REPORT.txt", "w", encoding="utf-8") as f:
        f.write("R13 KB-EVALMAP-LAND · acceptance assertions (executed against files on disk)\n")
        f.write(f"generated: {__import__('time').strftime('%Y-%m-%dT%H:%M:%S%z')}\n")
        f.write(f"PASS {npass}/{len(results)}\n\n")
        for n, ok, d in results:
            f.write(("PASS  " if ok else "FAIL  ") + n + ((" — " + str(d)) if d != "" else "") + "\n")
    print(f"[checks] PASS {npass}/{len(results)}")
    if npass != len(results):
        sys.exit(2)


if __name__ == "__main__":
    main()
