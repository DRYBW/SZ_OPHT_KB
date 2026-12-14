#!/usr/bin/env python3
"""Full pairwise comparison of the four replayed configurations.

The reviewer's point: comparing each configuration with its own reference does not describe how the
configurations differ from each other, and equal totals hide offsetting per-row changes. GATE82 is
exactly that case -- P and A both score 59/82 while the group counts differ (cn +1, ret -1).

Writes every difference with its business key, kind, both predictions and both rankings, plus the
overlap analysis (does a verdict change also carry a ranking change on the same key).

Usage: cross_config_diffs.py [--out DIR] [--json PATH]
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def key153(r):
    return (r["study"], r["ct"], r["want"], r["n"])


def key82(r):
    return (r["probe"], str(r["cluster"]))


def load(root, optic, arm, gate):
    for cand in (os.path.join(root, optic, f"{gate}_REPLAY_{optic}_{arm}.json"),
                 os.path.join(root, f"{gate}_REPLAY_{optic}_{arm}.json")):
        if os.path.exists(cand):
            return json.load(open(cand))
    raise FileNotFoundError(f"{gate} {optic}/{arm}")


def diff_rows(a_rows, b_rows, keyfn):
    ai = {keyfn(r): r for r in a_rows}
    bi = {keyfn(r): r for r in b_rows}
    out = []
    for k in sorted(set(ai) | set(bi)):
        x, y = ai.get(k), bi.get(k)
        if x is None or y is None:
            out.append({"key": list(k), "kind": "missing", "in_a": x is not None, "in_b": y is not None})
            continue
        pred = x["pred"] != y["pred"]
        verdict = bool(x["ok"]) != bool(y["ok"])
        rank = [t[0] for t in x["top3"]] != [t[0] for t in y["top3"]]
        if pred or verdict or rank:
            out.append({"key": list(k), "kind_prediction": pred, "kind_verdict": verdict,
                        "kind_ranking": rank,
                        "a": {"pred": x["pred"], "ok": int(bool(x["ok"])), "top3": [t[0] for t in x["top3"]]},
                        "b": {"pred": y["pred"], "ok": int(bool(y["ok"])), "top3": [t[0] for t in y["top3"]]}})
    return out


def summarise(name, diffs, rows_a, rows_b):
    verdict_keys = [d["key"] for d in diffs if d.get("kind_verdict") or d.get("kind_prediction")]
    rank_only = [d["key"] for d in diffs if d.get("kind_ranking") and not d.get("kind_verdict")]
    return {
        "comparison": name,
        "rows_a": len(rows_a), "rows_b": len(rows_b),
        "ok_a": sum(1 for r in rows_a if bool(r["ok"])),
        "ok_b": sum(1 for r in rows_b if bool(r["ok"])),
        "changed_keys": len(diffs),
        "verdict_change_keys": len(verdict_keys),
        "ranking_only_keys": len(rank_only),
        "ranking_change_keys_total": sum(1 for d in diffs if d.get("kind_ranking")),
        "verdict_keys": verdict_keys,
        "ranking_only": rank_only,
        "all_diffs": diffs,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(HERE, "cleanroom_out"))
    ap.add_argument("--json", default=os.path.join(HERE, "out/CROSS_CONFIG_DIFFS.json"))
    a = ap.parse_args()

    report = {"source": a.out, "comparisons": {}, "summary": []}
    for gate, keyfn in (("g153", key153), ("g82", key82)):
        for c1, c2 in (("ON", "OFF"), ("P", "A")):
            for other in (("P", "A") if c1 == "ON" else ("ON", "OFF")):
                pass
    # Enumerate explicitly to keep the four required pairs unambiguous.
    pairs = [("g153", "arm", key153), ("g82", "arm", key82)]
    for gate, _, keyfn in pairs:
        for left_optic, right_optic in (("ON", "OFF"),):
            for arm in ("P", "A"):
                la = load(a.out, left_optic, arm, gate)
                rb = load(a.out, right_optic, arm, gate)
                d = diff_rows(la["rows"], rb["rows"], keyfn)
                name = f"{gate}_{arm}_{left_optic}_vs_{right_optic}"
                s = summarise(name, d, la["rows"], rb["rows"])
                report["comparisons"][name] = s
                report["summary"].append({k: s[k] for k in
                                          ("comparison", "ok_a", "ok_b", "changed_keys",
                                           "verdict_change_keys", "ranking_only_keys")})
        # P vs A axis, both optics.
        for optic in ("ON", "OFF"):
            la = load(a.out, optic, "P", gate)
            rb = load(a.out, optic, "A", gate)
            d = diff_rows(la["rows"], rb["rows"], keyfn)
            name = f"{gate}_{optic}_P_vs_A"
            s = summarise(name, d, la["rows"], rb["rows"])
            report["comparisons"][name] = s
            report["summary"].append({k: s[k] for k in
                                      ("comparison", "ok_a", "ok_b", "changed_keys",
                                       "verdict_change_keys", "ranking_only_keys")})

    print(f"{'comparison':26s} {'ok_a':>5s} {'ok_b':>5s} {'changed':>8s} {'verdict':>8s} {'rank-only':>10s}")
    for s in report["summary"]:
        print(f"{s['comparison']:26s} {s['ok_a']:5d} {s['ok_b']:5d} {s['changed_keys']:8d} "
              f"{s['verdict_change_keys']:8d} {s['ranking_only_keys']:10d}")

    os.makedirs(os.path.dirname(a.json), exist_ok=True)
    json.dump(report, open(a.json, "w"), ensure_ascii=False, indent=1)
    print("->", a.json)
    return 0


if __name__ == "__main__":
    sys.exit(main())