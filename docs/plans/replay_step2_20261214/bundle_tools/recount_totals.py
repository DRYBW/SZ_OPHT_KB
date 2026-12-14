#!/usr/bin/env python3
"""Recompute every headline total from the row files, independently of verify.py.

The point is independence, not duplication: a verifier that both computes the headline number and
judges it can agree with itself while being wrong. This program does one thing — for each of the
eight files (four configurations x two gates, reference and replay), read the rows, count them, count
`ok`, and compare with what the file declares. It imports nothing from verify.py.

Usage: python recount_totals.py --out DIR --bundle DIR [--json PATH]
Exit 0 if every declared total is recomputable, 1 otherwise.
"""
import argparse
import json
import os
import sys

CONFIGS = [("ON", "P"), ("ON", "A"), ("OFF", "P"), ("OFF", "A")]


def find(root, optic, name):
    for c in (os.path.join(root, optic, name), os.path.join(root, name)):
        if os.path.exists(c):
            return c
    raise FileNotFoundError(name)


def declared(payload, gate):
    if gate == "g153":
        return payload["total"], payload["correct"]
    return payload["n"], payload["total"]


def check(path, gate):
    p = json.load(open(path))
    rows = p["rows"]
    n_rows = len(rows)
    n_ok = sum(1 for r in rows if bool(r["ok"]))
    d_total, d_ok = declared(p, gate)
    keys = [(r.get("study"), r.get("ct"), r.get("want"), r.get("n")) if gate == "g153"
            else (r.get("probe"), str(r.get("cluster"))) for r in rows]
    return {"file": os.path.basename(path), "gate": gate, "rows": n_rows, "rows_ok": n_ok,
            "declared_total": d_total, "declared_ok": d_ok,
            "rows_eq_total": n_rows == d_total, "ok_eq_declared": n_ok == d_ok,
            "unique_keys": len(set(keys)), "duplicate_keys": n_rows - len(set(keys)),
            "pass": n_rows == d_total and n_ok == d_ok and len(set(keys)) == n_rows}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--bundle", required=True)
    ap.add_argument("--json", default=None)
    a = ap.parse_args()
    refdir = os.path.join(a.bundle, "archive", "baseline_detail")
    res, bad = [], []
    for optic, arm in CONFIGS:
        for gate in ("g153", "g82"):
            for kind, path in (("reference", os.path.join(refdir, f"{gate}_AB_{optic}_{arm}.json")),
                               ("replay", find(a.out, optic, f"{gate}_REPLAY_{optic}_{arm}.json"))):
                c = check(path, gate)
                c["kind"] = kind
                c["config"] = f"{optic}_{arm}"
                res.append(c)
                if not c["pass"]:
                    bad.append(f"{c['config']}/{gate}/{kind}")
    for c in res:
        print(f"{c['config']:6s} {c['gate']:5s} {c['kind']:9s} rows {c['rows']:3d} ok {c['rows_ok']:3d} "
              f"declared {c['declared_total']:3d}/{c['declared_ok']:3d} "
              f"unique {c['unique_keys']:3d} pass={c['pass']}")
    ok = not bad
    payload = {"source": "independent recount, imports nothing from verify.py",
               "files_checked": len(res), "failures": bad, "all_pass": ok, "files": res}
    out = a.json or os.path.join(a.out, "TOTALS_RECOMPUTED.json")
    json.dump(payload, open(out, "w"), ensure_ascii=False, indent=1)
    print(f"\nfiles checked {len(res)}  failures {bad if bad else 'none'}\n-> {out}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())