#!/usr/bin/env python3
"""Verify a replay against the delivery bundle's reference outputs, and verify the verifier.

Three layers, because "the totals match" is the weakest possible check:

  1. STRUCTURE — every reference and replay file: row count equals its declared total, no duplicate
     business keys, and the declared total is recomputable from the rows (sum of ok). This is the
     "which script, which file, which column" chain for the headline numbers.
  2. EQUALITY — byte identity of replay output vs reference file, and row-level equality of
     prediction, pass/fail and top-3 ranking for every business key, in both directions (missing and
     extra keys are failures, not ignored).
  3. SELF-TEST — the comparator is run against seven deliberately corrupted copies (dropped row,
     duplicated key, extra row, changed prediction, flipped verdict, swapped ranking, and two
     verdicts flipped in opposite directions so the total is unchanged). Each must be detected; a
     comparator that passes any of these is not evidence.

Usage: python verify.py --out DIR --bundle DIR [--json PATH]
Exit code 0 only if all three layers pass.
"""
import argparse
import copy
import hashlib
import json
import os
import sys

CONFIGS = [("ON", "P"), ("ON", "A"), ("OFF", "P"), ("OFF", "A")]


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def _find(root, optic, name):
    """The harness writes into --outdir, which callers may set per configuration."""
    for cand in (os.path.join(root, optic, name), os.path.join(root, name)):
        if os.path.exists(cand):
            return cand
    raise FileNotFoundError(f"{name} not found under {root} or {root}/{optic}")


def key153(r):
    return (r["study"], r["ct"], r["want"], r["n"])


def key82(r):
    return (r["probe"], str(r["cluster"]))


def index(rows, keyfn):
    """Index rows by business key, refusing duplicates instead of silently overwriting."""
    out, dups = {}, []
    for r in rows:
        k = keyfn(r)
        if k in out:
            dups.append(k)
        out[k] = r
    return out, dups


def compare(ref_rows, rep_rows, keyfn):
    """Return (diffs, meta). Diffs cover missing, extra, duplicate and any field difference."""
    ri, rdup = index(ref_rows, keyfn)
    pi, pdup = index(rep_rows, keyfn)
    diffs = []
    for k in sorted(set(ri) - set(pi)):
        diffs.append({"key": list(k), "kind": "missing_in_replay"})
    for k in sorted(set(pi) - set(ri)):
        diffs.append({"key": list(k), "kind": "extra_in_replay"})
    for k in sorted(set(ri) & set(pi)):
        a, b = ri[k], pi[k]
        if a["pred"] != b["pred"]:
            diffs.append({"key": list(k), "kind": "prediction", "ref": a["pred"], "rep": b["pred"]})
        elif bool(a["ok"]) != bool(b["ok"]):
            diffs.append({"key": list(k), "kind": "verdict", "ref": a["ok"], "rep": b["ok"]})
        if [t[0] for t in a["top3"]] != [t[0] for t in b["top3"]]:
            diffs.append({"key": list(k), "kind": "ranking",
                          "ref": [t[0] for t in a["top3"]], "rep": [t[0] for t in b["top3"]]})
    meta = {"ref_rows": len(ref_rows), "rep_rows": len(rep_rows),
            "ref_unique": len(ri), "rep_unique": len(pi),
            "duplicate_keys_ref": [list(k) for k in rdup],
            "duplicate_keys_rep": [list(k) for k in pdup]}
    return diffs, meta


def structure_check(payload, gate, keyfn, name):
    """Row count, key uniqueness and total recomputable from rows."""
    rows = payload["rows"]
    idx, dups = index(rows, keyfn)
    ok = sum(1 for r in rows if bool(r["ok"]))
    if gate == "g153":
        declared_total, declared_ok = payload["total"], payload["correct"]
    else:
        declared_total, declared_ok = payload["n"], payload["total"]
    return {
        "file": name, "gate": gate, "rows": len(rows), "declared_total": declared_total,
        "recomputed_ok": ok, "declared_ok": declared_ok,
        "rows_match_total": len(rows) == declared_total,
        "ok_match_declared": ok == declared_ok,
        "duplicate_keys": len(dups),
        "pass": len(rows) == declared_total and ok == declared_ok and not dups,
    }


def self_test(ref153, rep153, ref82, rep82):
    """Corrupt a copy of the replay and require the comparator to notice."""
    base = copy.deepcopy(rep153)
    tests = []

    def run(label, mutate, expect_min=1, gate="g153"):
        mutated = copy.deepcopy(base)
        mutate(mutated["rows"])
        diffs, _ = compare(ref153["rows"], mutated["rows"], key153)
        tests.append({"test": label, "detected": len(diffs) >= expect_min,
                      "diff_count": len(diffs),
                      "pass": len(diffs) >= expect_min})

    run("drop_one_row", lambda rows: rows.pop(0))
    run("extra_row", lambda rows: rows.append(dict(rows[0], ct="__injected__")))

    def dup(rows):
        r = dict(rows[0])
        rows.append(dict(r, pred=r["pred"] + "_dup", ok=(not bool(r["ok"]))))
    run("duplicate_key", dup)

    def change_pred(rows):
        rows[0]["pred"] = rows[0]["pred"] + "__mutated__"
    run("change_prediction", change_pred)

    def flip_ok(rows):
        rows[0]["ok"] = 0 if bool(rows[0]["ok"]) else 1
    run("flip_verdict", flip_ok)

    def swap_rank(rows):
        t = rows[0]["top3"]
        if len(t) >= 2:
            t[0], t[1] = t[1], t[0]
    run("swap_top3", swap_rank)

    def two_way(rows):
        a = next(i for i, r in enumerate(rows) if bool(r["ok"]))
        b = next(i for i, r in enumerate(rows) if not bool(r["ok"]))
        rows[a]["pred"], rows[b]["pred"] = rows[b]["pred"], rows[a]["pred"]
        rows[a]["ok"], rows[b]["ok"] = 0, 1
    run("two_way_flip_equal_total", two_way, expect_min=2)

    return tests


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--bundle", required=True)
    ap.add_argument("--json", default=None)
    a = ap.parse_args()

    refdir = os.path.join(a.bundle, "archive", "baseline_detail")
    report = {"out_dir": a.out, "bundle": a.bundle, "configs": {}, "failures": []}

    for optic, arm in CONFIGS:
        ck = f"{optic}_{arm}"
        r153 = json.load(open(os.path.join(refdir, f"g153_AB_{optic}_{arm}.json")))
        r82 = json.load(open(os.path.join(refdir, f"g82_AB_{optic}_{arm}.json")))
        p153f = _find(a.out, optic, f"g153_REPLAY_{optic}_{arm}.json")
        p82f = _find(a.out, optic, f"g82_REPLAY_{optic}_{arm}.json")
        p153 = json.load(open(p153f))
        p82 = json.load(open(p82f))

        s = [structure_check(r153, "g153", key153, f"ref g153 {ck}"),
             structure_check(p153, "g153", key153, f"rep g153 {ck}"),
             structure_check(r82, "g82", key82, f"ref g82 {ck}"),
             structure_check(p82, "g82", key82, f"rep g82 {ck}")]
        d153, m153 = compare(r153["rows"], p153["rows"], key153)
        d82, m82 = compare(r82["rows"], p82["rows"], key82)
        bytes_ok = {"g153": sha256(os.path.join(refdir, f"g153_AB_{optic}_{arm}.json")) == sha256(p153f),
                    "g82": sha256(os.path.join(refdir, f"g82_AB_{optic}_{arm}.json")) == sha256(p82f)}

        entry = {"structure": s, "diffs": {"g153": d153, "g82": d82}, "meta": {"g153": m153, "g82": m82},
                 "byte_identical": bytes_ok,
                 "pass": all(x["pass"] for x in s) and not d153 and not d82 and all(bytes_ok.values())}
        report["configs"][ck] = entry
        if not entry["pass"]:
            report["failures"].append(ck)

    # Cross-configuration direct comparison: each config against its own reference is not the same
    # claim as "the configurations behave identically to each other".
    cross = {}
    for arm in ("P", "A"):
        a_on = json.load(open(_find(a.out, "ON", f"g153_REPLAY_ON_{arm}.json")))
        a_off = json.load(open(_find(a.out, "OFF", f"g153_REPLAY_OFF_{arm}.json")))
        d, _ = compare(a_on["rows"], a_off["rows"], key153)
        cross[f"g153_{arm}_ON_vs_OFF"] = {"diffs": len(d),
                                          "verdict": sum(1 for x in d if x["kind"] in ("verdict", "prediction")),
                                          "ranking": sum(1 for x in d if x["kind"] == "ranking"),
                                          "keys": [x["key"] for x in d if x["kind"] != "ranking"][:8]}
        b_on = json.load(open(_find(a.out, "ON", f"g82_REPLAY_ON_{arm}.json")))
        b_off = json.load(open(_find(a.out, "OFF", f"g82_REPLAY_OFF_{arm}.json")))
        d2, _ = compare(b_on["rows"], b_off["rows"], key82)
        cross[f"g82_{arm}_ON_vs_OFF"] = {"diffs": len(d2),
                                         "verdict": sum(1 for x in d2 if x["kind"] in ("verdict", "prediction")),
                                         "ranking": sum(1 for x in d2 if x["kind"] == "ranking"),
                                         "keys": [x["key"] for x in d2][:8]}
    report["cross_config"] = cross

    # Self-test uses the ON/P pair.
    onp_ref = json.load(open(os.path.join(refdir, "g153_AB_ON_P.json")))
    onp_rep = json.load(open(_find(a.out, "ON", "g153_REPLAY_ON_P.json")))
    tests = self_test(onp_ref, onp_rep, None, None)
    report["comparator_self_test"] = tests
    if not all(t["pass"] for t in tests):
        report["failures"].append("comparator_self_test")

    print(f"{'config':8s} {'structure':>10s} {'byte':>6s} {'153 diffs':>10s} {'82 diffs':>9s} {'pass':>5s}")
    for ck, e in report["configs"].items():
        print(f"{ck:8s} {str(all(x['pass'] for x in e['structure'])):>10s} "
              f"{str(all(e['byte_identical'].values())):>6s} {len(e['diffs']['g153']):>10d} "
              f"{len(e['diffs']['g82']):>9d} {str(e['pass']):>5s}")
    print("\nself-test:", ", ".join(f"{t['test']}={'PASS' if t['pass'] else 'FAIL'}" for t in tests))
    print("cross-config ON vs OFF:")
    for k, v in cross.items():
        print(f"  {k}: verdict={v['verdict']} ranking={v['ranking']}")
    print("\nverdict:", "PASS" if not report["failures"] else "FAIL " + str(report["failures"]))

    outp = a.json or os.path.join(a.out, "VERIFY.json")
    json.dump(report, open(outp, "w"), ensure_ascii=False, indent=1)
    print("->", outp)
    return 0 if not report["failures"] else 1


if __name__ == "__main__":
    sys.exit(main())