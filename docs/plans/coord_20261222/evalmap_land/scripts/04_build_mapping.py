#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R13 KB-EVALMAP-LAND · step 4: assemble EVAL_MAPPING_v1.0 (+ truth-side companion, meta, manifest).

Inputs (all read-only): blind_pack/01_CANDIDATE_WORKLIST.tsv, blind_pack/02_TRUTH_SIDE_LABELS_A4.tsv,
blind_pack/votes/{votes_candidates,votes_truth}_R1/R2.tsv, r3_pack/r3_decisions.tsv, frozen OBO.
Outputs (this dir): markers_cl_eval_mapping_v1.0.tsv, markers_cl_eval_mapping_v1.0.meta.json,
eval_truth_map_A4_v1.0.tsv, adjudication_log.tsv, mapping_build.json

Rules implemented verbatim from 02_EVAL_MAPPING_SPEC_v0.1.md §3 (7 required columns + optional) and
03_ADJUDICATION_PLAN_v0.1.md §4 (vote types / agreement / tiebreak / unresolved):

  · 2/2 一致（evaluation_cl_id 逐字相同，或同为空）→ reviewer_status=confirmed_2of2
  · 不一致 → 匿名 R3 裁定 → confirmed_tiebreak；R3 裁不出 → reviewer_status=unresolved +
    mapping_status=unresolved_disagreement（评分按 unmappable，fail-closed）
  · mapping_status: same_as_production / resolved_by_review / no_acceptable_cl_mapping
  · ontology_version 全表同一值（当前 cl-base.obo 版本 + sha256）
  · 不写任何 A4 结果/得分/簇号进 mapping_evidence

口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。
"""
import collections
import csv
import hashlib
import json
import os
import re
import sys

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACK = os.path.join(OUT, "blind_pack")
OBO = "/mnt/D/OcularKB/ocularkb/rag/ontology/cl-base.obo"
OBO_SHA = "c6274fb65cdf740b983a06b74cb678814249d7f8e580c2ec9de54bf204a2b1c7"
ONT_VER = f"cl/releases/2026-06-08|cl-base.obo|{OBO_SHA}"

sys.path.insert(0, "/mnt/D/EyeKB/plans/oss_check_20261019/scorer_guard_20261020")
from cl_cl_audit import load_cl  # noqa: E402

TERMS = load_cl(OBO)
FORBIDDEN = re.compile(r"(38\.89|77\.78|27\.78|50\.00|69\.98|55\.56|77\.44|94\.44|"
                       r"PER_CLUSTER|FIVE_CATEGORY|SENSITIVITY|wide_n|簇\s*\d)")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def clean(s):
    return re.sub(r"\s+", " ", (s or "").replace("\t", " ").replace("\n", " ")).strip()


def isa_chain(cid, maxd=12):
    """shortest is_a path from cid up to the root term: 'CL:a <- CL:b <- ...' (deterministic)."""
    if cid not in TERMS:
        return ""
    seen = {cid: 0}
    q = collections.deque([cid])
    par = {cid: None}
    root = None
    while q:
        cur = q.popleft()
        ps = sorted(TERMS.get(cur, {}).get("parents", []))
        if not ps:
            root = cur
            break
        if seen[cur] >= maxd:
            continue
        for p in ps:
            if p in TERMS and p not in seen:
                seen[p] = seen[cur] + 1
                par[p] = cur
                q.append(p)
    if root is None:
        # fall back: pick the deepest seen term with no known parent
        cands = [c for c in seen if not [p for p in TERMS.get(c, {}).get("parents", []) if p in TERMS]]
        if not cands:
            return ""
        root = sorted(cands)[0]
    path, cur = [], root
    while cur is not None:
        path.append(cur)
        cur = par.get(cur)
    return " <- ".join(path)


def main():
    wl = list(csv.DictReader(open(f"{PACK}/01_CANDIDATE_WORKLIST.tsv", encoding="utf-8"), delimiter="\t"))
    truth = list(csv.DictReader(open(f"{PACK}/02_TRUTH_SIDE_LABELS_A4.tsv", encoding="utf-8"), delimiter="\t"))
    r = {}
    for rid in ("R1", "R2"):
        r[("c", rid)] = {x["production_label_key"]: x
                         for x in csv.DictReader(open(f"{PACK}/votes/votes_candidates_{rid}.tsv",
                                                       encoding="utf-8"), delimiter="\t")}
        r[("t", rid)] = {x["production_label_key"]: x
                         for x in csv.DictReader(open(f"{PACK}/votes/votes_truth_{rid}.tsv",
                                                       encoding="utf-8"), delimiter="\t")}
    r3 = {x["production_label_key"]: x for x in csv.DictReader(
        open(f"{OUT}/r3_pack/r3_decisions.tsv", encoding="utf-8"), delimiter="\t")}
    # the anonymised option A/B values exactly as R3 saw them (authoritative for equals_A/equals_B)
    anon_ab = {}
    for x in csv.DictReader(open(f"{OUT}/checks/R3_REQUEST_candidates.tsv", encoding="utf-8"),
                            delimiter="\t"):
        def _val(v):
            return "" if v.startswith("(empty") else v.strip()
        anon_ab[x["production_label_key"]] = (_val(x["option_A_cl_id"]), _val(x["option_B_cl_id"]))

    DEFS = [
        ("production_label_key", "str; unique; = candidate class_name (91 unique keys)"),
        ("production_cl_id", "str; frozen production alignment cl_id, '' when kept_separate/no_match/not_in_alignment"),
        ("evaluation_cl_id", "str; CL term used for scoring; '' = no acceptable mapping (scored unmappable)"),
        ("mapping_status", "enum: same_as_production|resolved_by_review|no_acceptable_cl_mapping|"
                           "pending_review|unresolved_disagreement"),
        ("mapping_evidence", "str; evidence type + source + ontology_version + review record ids; no A4 outcome"),
        ("ontology_version", "str; fixed for the whole table"),
        ("reviewer_status", "enum: pending|confirmed_2of2|confirmed_tiebreak|unresolved"),
    ]

    out_rows, adjud_rows, tie_count, unresolved = [], [], 0, 0
    stat = collections.Counter()
    for w in wl:
        key = w["class_name_as_in_CANDIDATE_SET"]
        prod = (w["prod_cl_id"] or "").strip()
        v1, v2 = r[("c", "R1")][key], r[("c", "R2")][key]
        e1, e2 = (v1["evaluation_cl_id"] or "").strip(), (v2["evaluation_cl_id"] or "").strip()
        note_ids = [v1["adjudication_note_id"].strip(), v2["adjudication_note_id"].strip()]
        rules = [v1["derivation_rule"].strip(), v2["derivation_rule"].strip()]
        if e1 == e2:
            ev, rstat = e1, "confirmed_2of2"
            der = rules[0] if rules[0] == rules[1] else f"{rules[0]}+{rules[1]}"
            ev_text = clean(v1["mapping_evidence"])
            if clean(v2["mapping_evidence"]) != ev_text:
                ev_text = ev_text + " || second reviewer: " + clean(v2["mapping_evidence"])
        else:
            tie_count += 1
            d = r3[key]
            note_ids.append(d["adjudication_note_id"].strip() if "adjudication_note_id" in d else f"RV-R3-{d['row_id']}")
            if d["decision"] in ("equals_A", "equals_B"):
                a, b = anon_ab[key]
                ev = a if d["decision"] == "equals_A" else b
                der = "parent_term_review"
                ev_text = "R3 tiebreak (" + d["decision"] + "): " + clean(d["r3_evidence"])
                rstat = "confirmed_tiebreak"
            elif d["decision"] == "third_cl_id":
                ev = (d["chosen_cl_id"] or "").strip()
                der = "parent_term_review"
                ev_text = "R3 tiebreak (third CL id): " + clean(d["r3_evidence"])
                rstat = "confirmed_tiebreak"
            elif d["decision"] == "no_acceptable_mapping":
                ev, der = "", "none"
                ev_text = "R3 tiebreak (no acceptable mapping): " + clean(d["r3_evidence"])
                rstat = "confirmed_tiebreak"
            else:  # unresolved
                ev, der = "", "none"
                ev_text = "R3 could not adjudicate: " + clean(d["r3_evidence"])
                rstat = "unresolved"
                unresolved += 1
            if not ev:
                der = "none"   # an empty evaluation_cl_id is always derivation_rule=none
            adjud_rows.append({
                "row_id": d["row_id"], "production_label_key": key,
                "option_A": anon_ab[key][0],
                "option_B": anon_ab[key][1],
                "R1_evaluation_cl_id": e1, "R2_evaluation_cl_id": e2,
                "R3_decision": d["decision"], "R3_chosen_cl_id": ev,
                "R3_evidence": clean(d["r3_evidence"]),
                "adjudication_note_id": note_ids[-1],
                "date": "2026-12-22",
            })
        # mapping_status
        if rstat == "unresolved":
            ms = "unresolved_disagreement"
        elif not ev:
            ms = "no_acceptable_cl_mapping"
        elif prod and ev == prod:
            ms = "same_as_production"
        elif not prod:
            ms = "resolved_by_review"
        else:
            ms = "resolved_by_review"   # production cl_id overridden by independent review
        if ev and ev not in TERMS:
            raise SystemExit(f"[build] evaluation_cl_id not resolvable: {key} -> {ev}")
        base = (f"{der} | source: cl-base.obo(2026-06-08) | ontology_version: {ONT_VER} | "
                f"review: {','.join(note_ids)}")
        text = base + " | " + (ev_text if ev_text else "no acceptable concept in frozen CL release")
        if FORBIDDEN.search(text):
            raise SystemExit(f"[build] forbidden A4 token leaked into mapping_evidence: {key}: {text[:200]}")
        out_rows.append({
            "production_label_key": key,
            "production_cl_id": prod,
            "evaluation_cl_id": ev,
            "mapping_status": ms,
            "mapping_evidence": text,
            "ontology_version": ONT_VER,
            "reviewer_status": rstat,
            # optional audit columns
            "plain_label_key": w["plain_label_key"],
            "production_alignment_status": w["prod_alignment_status"],
            "evaluation_cl_name": TERMS[ev]["name"] if ev else "",
            "derivation_rule": der,
            "isa_path": isa_chain(ev) if ev else "",
            "source_library": w["source_library_file"],
            "adjudication_note_id": ";".join(note_ids),
            "supersedes": "none",
        })
        stat[(ms, rstat)] += 1

    hdr = [c for c, _ in DEFS] + ["plain_label_key", "production_alignment_status",
                                  "evaluation_cl_name", "derivation_rule", "isa_path",
                                  "source_library", "adjudication_note_id", "supersedes"]
    with open(f"{OUT}/markers_cl_eval_mapping_v1.0.tsv", "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f, delimiter="\t", lineterminator="\n")
        wr.writerow(hdr)
        for row in out_rows:
            wr.writerow([row[c] for c in hdr])

    # ---------------- truth-side companion (same rules; does NOT change LABEL_MAP_A4_v1)
    trows = []
    for t in truth:
        key = t["label"]
        cur = (t["cl_id"] or "").strip()
        v1, v2 = r[("t", "R1")][key], r[("t", "R2")][key]
        e1, e2 = (v1["evaluation_cl_id"] or "").strip(), (v2["evaluation_cl_id"] or "").strip()
        assert e1 == e2, (key, e1, e2)
        ev = e1
        notes = [v1["adjudication_note_id"].strip(), v2["adjudication_note_id"].strip()]
        der = v1["derivation_rule"].strip() if v1["derivation_rule"] == v2["derivation_rule"] else \
            f"{v1['derivation_rule']}+{v2['derivation_rule']}"
        ms = "no_acceptable_cl_mapping" if not ev else ("same_as_production" if ev == cur else "resolved_by_review")
        text = (f"{der} | source: cl-base.obo(2026-06-08) | ontology_version: {ONT_VER} | "
                f"review: {','.join(notes)} | " + clean(v1["mapping_evidence"]))
        if FORBIDDEN.search(text):
            raise SystemExit(f"[build] forbidden A4 token in truth evidence: {key}")
        trows.append({
            "production_label_key": key,
            "production_cl_id": cur,
            "evaluation_cl_id": ev,
            "mapping_status": ms,
            "mapping_evidence": text,
            "ontology_version": ONT_VER,
            "reviewer_status": "confirmed_2of2",
            "truth_row": t["truth_row"],
            "alias_expanded_to": t["alias_expanded_to"],
            "current_truth_match_path": t["match_path"],
            "current_truth_status": t["status"],
            "evaluation_cl_name": TERMS[ev]["name"] if ev else "",
            "derivation_rule": der,
            "adjudication_note_id": ";".join(notes),
            "supersedes": "none",
        })
    thdr = [c for c, _ in DEFS] + ["truth_row", "alias_expanded_to", "current_truth_match_path",
                                    "current_truth_status", "evaluation_cl_name", "derivation_rule",
                                    "adjudication_note_id", "supersedes"]
    with open(f"{OUT}/eval_truth_map_A4_v1.0.tsv", "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f, delimiter="\t", lineterminator="\n")
        wr.writerow(thdr)
        for row in trows:
            wr.writerow([row[c] for c in thdr])

    # ---------------- adjudication log
    with open(f"{OUT}/adjudication_log.tsv", "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f, delimiter="\t", lineterminator="\n")
        wr.writerow(["row_id", "production_label_key", "option_A_cl_id", "option_B_cl_id",
                     "R1_evaluation_cl_id", "R2_evaluation_cl_id", "R3_decision", "R3_chosen_cl_id",
                     "R3_evidence", "adjudication_note_id", "date"])
        for a in adjud_rows:
            wr.writerow([a["row_id"], a["production_label_key"], a["option_A"], a["option_B"],
                         a["R1_evaluation_cl_id"], a["R2_evaluation_cl_id"], a["R3_decision"],
                         a["R3_chosen_cl_id"], a["R3_evidence"], a["adjudication_note_id"], a["date"]])

    # ---------------- meta
    stats = json.load(open(f"{OUT}/checks/tally_stats.json", encoding="utf-8"))
    meta = {
        "artifact": "markers_cl_eval_mapping_v1.0",
        "schema": "eyekb-cl-eval-mapping/0.1",
        "status": "LANDED",
        "card": "R13 t_b140830b (KB-EVALMAP-LAND, 2026-12-22); approved by PI 2026-12-22 (「其他的都可以」)",
        "caliber_line": "口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。",
        "nature": "evaluation system revision (评测体系修订) — NOT errata, NOT a bug fix, NOT a KB capability improvement",
        "path_tsv": f"{OUT}/markers_cl_eval_mapping_v1.0.tsv",
        "path_tsv_sha256": sha(f"{OUT}/markers_cl_eval_mapping_v1.0.tsv"),
        "path_truth_tsv": f"{OUT}/eval_truth_map_A4_v1.0.tsv",
        "path_truth_tsv_sha256": sha(f"{OUT}/eval_truth_map_A4_v1.0.tsv"),
        "path_adjudication_log": f"{OUT}/adjudication_log.tsv",
        "supersedes": "none",
        "ontology_version": ONT_VER,
        "ontology": {"release": "cl/releases/2026-06-08",
                     "file": OBO, "sha256": OBO_SHA, "terms_loaded": len(TERMS)},
        "columns_required": [{"name": c, "definition": d} for c, d in DEFS],
        "columns_optional": ["plain_label_key", "production_alignment_status", "evaluation_cl_name",
                             "derivation_rule", "isa_path", "source_library",
                             "adjudication_note_id", "supersedes"],
        "production_label_key_definition": "candidate class_name as in CANDIDATE_SET (91 unique keys); "
                                          "plain_label_key kept as an audit column because 5 plain keys "
                                          "recur across libraries (spec §3.1 'unique per row')",
        "coverage": {
            "candidate_rows": len(out_rows),
            "truth_rows": len(trows),
            "candidate_rows_with_evaluation_cl_id": sum(1 for x in out_rows if x["evaluation_cl_id"]),
            "candidate_rows_empty": sum(1 for x in out_rows if not x["evaluation_cl_id"]),
            "truth_rows_with_evaluation_cl_id": sum(1 for x in trows if x["evaluation_cl_id"]),
            "mapping_status_counts": dict(collections.Counter(x["mapping_status"] for x in out_rows)),
            "reviewer_status_counts": dict(collections.Counter(x["reviewer_status"] for x in out_rows)),
            "derivation_rule_counts": dict(collections.Counter(x["derivation_rule"] for x in out_rows)),
            "production_alignment_status_counts": dict(collections.Counter(
                x["production_alignment_status"] for x in out_rows)),
        },
        "agreement_statistics": {
            "candidate_rows": stats["candidate_rows"],
            "raw_agreement_rows": stats["agreement_rows"],
            "raw_agreement": stats["raw_agreement"],
            "kappa_3class": stats["kappa_3class"],
            "kappa_categories": stats["kappa_categories"],
            "kappa_po": stats["kappa_po"], "kappa_pe": stats["kappa_pe"],
            "note": "descriptive only; NO kappa pass threshold (口径令: 不自设更严门)",
            "disagreement_rows": stats["disagreement_rows"],
            "disagreement_keys": stats["disagreement_keys"],
            "tiebreak_rows": tie_count,
            "unresolved_rows": unresolved,
            "truth_side_rows": stats["truth_rows"],
            "truth_side_raw_agreement": stats["truth_raw_agreement"],
            "truth_side_disagreement_rows": stats["truth_disagreement_rows"],
        },
        "blind_package": {
            "dir": f"{PACK}",
            "manifest": f"{PACK}/MANIFEST_BLIND_PACK.sha256",
            "manifest_sha256": open(f"{OUT}/checks/blind_pack_hash.txt", encoding="utf-8").read()
            .split("manifest_sha256      : ")[1].split("\n")[0],
            "frozen_before_dispatch": True,
            "r3_package_manifest_sha256": open(f"{OUT}/checks/r3_pack_hash.txt", encoding="utf-8").read()
            .split("manifest_sha256  : ")[1].split("\n")[0],
        },
        "reviewers": {
            "R1": "independent reviewer, blind package only (attestation in blind_pack/votes/attestation_R1.md)",
            "R2": "independent reviewer, blind package only (attestation in blind_pack/votes/attestation_R2.md)",
            "R3": "anonymous tiebreak adjudicator, option A/B only (attestation in r3_pack/attestation_R3.md)",
        },
        "wording": {
            "this_is": "evaluation system revision (评测体系修订)",
            "this_is_not": ["KB capability improvement", "errata", "bug fix"],
            "a4_reuse": "post-hoc exploratory only; not independent external validation (review §4.1)",
        },
        "frozen_sources_sha256": {
            "/mnt/D/EyeKB/kb/markers/markers_cl_alignment_v2_unified.json":
                "cd05ad71ae779e24e38dfa5074c3517e47baead0ea10c16d6c41eda240d0c93f",
            OBO: OBO_SHA,
            "/mnt/D/EyeKB/plans/p0_4_external_run/08_score/LABEL_MAP_A4_v1.tsv":
                "e4e443092f3c3039e656dae75a305fbd0af772cf0ace4a2264aa4fc9d1d080f6",
            "/mnt/D/EyeKB/plans/p0_4_external_run/08_score/CANDIDATE_SET.tsv":
                "3fd46cfe4b0d8cf38d5e48f99af22f16b78f41332e7f5942615d9a401dbf5583",
        },
    }
    json.dump(meta, open(f"{OUT}/markers_cl_eval_mapping_v1.0.meta.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)

    build = {"rows": out_rows, "truth_rows": trows,
             "counts": {"mapping_status": dict(collections.Counter(x["mapping_status"] for x in out_rows)),
                        "reviewer_status": dict(collections.Counter(x["reviewer_status"] for x in out_rows))},
             "tie_count": tie_count, "unresolved": unresolved}
    json.dump(build, open(f"{OUT}/checks/mapping_build.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    print(f"[build] candidate rows {len(out_rows)} | mapping_status {meta['coverage']['mapping_status_counts']} "
          f"| reviewer_status {meta['coverage']['reviewer_status_counts']}")
    print(f"[build] truth rows {len(trows)} | non-empty {meta['coverage']['truth_rows_with_evaluation_cl_id']}")
    print(f"[build] tiebreak {tie_count} | unresolved {unresolved}")
    print(f"[build] mapping sha256 = {meta['path_tsv_sha256']}")


if __name__ == "__main__":
    main()
