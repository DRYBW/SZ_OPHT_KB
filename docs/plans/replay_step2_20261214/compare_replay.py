#!/usr/bin/env python3
"""Compare the off-mirror replay with the recorded 2026-12-14 numbers, group by group and
cluster by cluster.

Totals can agree while individual groups move in opposite directions, so the comparison is done on
every row: 153 groups keyed by (study, cell type, want, n) and 82 clusters keyed by (probe set,
cluster). For each row the prediction, the pass/fail flag and the top-3 ranking are compared.

Inputs
  reference : FROZEN_ARCHIVE/baseline_detail/{g153,g82}_AB_{ON,OFF}_{P,A}.json
  replay    : /tmp/replay_step2/{ON,OFF}/{g153,g82}_REPLAY_{ON,OFF}_{P,A}.json

Usage: compare_replay.py [--replay-root DIR] [--json OUT.json]
"""
import argparse
import json
import os
import sys

ARCHIVE = "/mnt/D/EyeKB/plans/core_fork_inventory_20261214/FROZEN_ARCHIVE/baseline_detail"
REPO = "/home/ubuntu/EYEKB_REPO"
DEFAULT_JSON = os.path.join(REPO, "docs/plans/replay_step2_20261214/out/REPLAY_COMPARISON.json")

CONFIGS = [("ON", "P"), ("ON", "A"), ("OFF", "P"), ("OFF", "A")]


def load(path):
    with open(path) as f:
        return json.load(f)


def g153_index(d):
    idx = {}
    for r in d["rows"]:
        key = (r["study"], r["ct"], r["want"], r["n"])
        idx[key] = r
    return idx


def g82_index(d):
    idx = {}
    for r in d["rows"]:
        key = (r["probe"], str(r["cluster"]))
        idx[key] = r
    return idx


def diff_153(ref, rep):
    out = []
    for key in sorted(set(ref) | set(rep)):
        a, b = ref.get(key), rep.get(key)
        if a is None or b is None:
            out.append({"key": key, "missing_in": "reference" if a is None else "replay",
                        "reference": a and {"pred": a["pred"], "ok": a["ok"]},
                        "replay": b and {"pred": b["pred"], "ok": b["ok"]}})
            continue
        if a["ok"] != b["ok"] or a["pred"] != b["pred"]:
            out.append({"key": key, "kind": "verdict",
                        "reference": {"pred": a["pred"], "ok": a["ok"]},
                        "replay": {"pred": b["pred"], "ok": b["ok"]}})
        elif [t[0] for t in a["top3"]] != [t[0] for t in b["top3"]]:
            out.append({"key": key, "kind": "ranking",
                        "reference": [t[0] for t in a["top3"]],
                        "replay": [t[0] for t in b["top3"]]})
    return out


def diff_82(ref, rep):
    out = []
    for key in sorted(set(ref) | set(rep)):
        a, b = ref.get(key), rep.get(key)
        if a is None or b is None:
            out.append({"key": key, "missing_in": "reference" if a is None else "replay"})
            continue
        if a["ok"] != b["ok"] or a["pred"] != b["pred"]:
            out.append({"key": key, "kind": "verdict",
                        "reference": {"pred": a["pred"], "ok": a["ok"]},
                        "replay": {"pred": b["pred"], "ok": b["ok"]}})
        elif [t[0] for t in a["top3"]] != [t[0] for t in b["top3"]]:
            out.append({"key": key, "kind": "ranking",
                        "reference": [t[0] for t in a["top3"]],
                        "replay": [t[0] for t in b["top3"]]})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--replay-root", default="/tmp/replay_step2")
    ap.add_argument("--json", default=DEFAULT_JSON)
    a = ap.parse_args()

    report = {"reference_dir": ARCHIVE, "replay_root": a.replay_root, "configs": {}}
    print(f"{'config':10s} {'153 rows':>9s} {'identical':>10s} {'verdict diffs':>14s} "
          f"{'rank diffs':>11s} | {'82 rows':>8s} {'identical':>10s} {'diffs':>6s}")
    all_ok = True
    for optic, arm in CONFIGS:
        r153 = load(os.path.join(ARCHIVE, f"g153_AB_{optic}_{arm}.json"))
        r82 = load(os.path.join(ARCHIVE, f"g82_AB_{optic}_{arm}.json"))
        p153 = load(os.path.join(a.replay_root, optic, f"g153_REPLAY_{optic}_{arm}.json"))
        p82 = load(os.path.join(a.replay_root, optic, f"g82_REPLAY_{optic}_{arm}.json"))

        d153 = diff_153(g153_index(r153), g153_index(p153))
        d82 = diff_82(g82_index(r82), g82_index(p82))
        v153 = sum(1 for d in d153 if d.get("kind") == "verdict" or "missing_in" in d)
        k153 = sum(1 for d in d153 if d.get("kind") == "ranking")
        v82 = sum(1 for d in d82 if d.get("kind") == "verdict" or "missing_in" in d)
        k82 = sum(1 for d in d82 if d.get("kind") == "ranking")

        same_totals = (r153["correct"], r153["total"], r82["total"], r82["n"]) == \
                      (p153["correct"], p153["total"], p82["total"], p82["n"])
        identical = not d153 and not d82
        all_ok &= identical and same_totals
        report["configs"][f"{optic}_{arm}"] = {
            "reference_totals": {"153": f'{r153["correct"]}/{r153["total"]}',
                                 "82": f'{r82["total"]}/{r82["n"]}'},
            "replay_totals": {"153": f'{p153["correct"]}/{p153["total"]}',
                              "82": f'{p82["total"]}/{p82["n"]}'},
            "totals_match": same_totals,
            "rows_153": len(g153_index(r153)),
            "verdict_diffs_153": v153, "ranking_diffs_153": k153,
            "rows_82": len(g82_index(r82)),
            "verdict_diffs_82": v82, "ranking_diffs_82": k82,
            "diffs": {"153": d153, "82": d82},
        }
        print(f"{optic + '/' + arm:10s} {len(g153_index(r153)):9d} "
              f"{len(g153_index(r153)) - v153 - k153:10d} {v153:14d} {k153:11d} | "
              f"{len(g82_index(r82)):8d} {len(g82_index(r82)) - v82 - k82:10d} {v82 + k82:6d}")

        for d in d153[:5] + d82[:5]:
            print("    diff:", d)

    report["verdict"] = "IDENTICAL" if all_ok else "DIVERGENT"
    os.makedirs(os.path.dirname(a.json), exist_ok=True)
    json.dump(report, open(a.json, "w"), ensure_ascii=False, indent=1)
    print("\nreplay vs reference:", report["verdict"], "->", a.json)
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())