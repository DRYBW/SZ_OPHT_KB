#!/usr/bin/env python3
"""Recompute the P-vs-A and ON-vs-OFF axes from the replayed row files, from scratch.

Written because an independent reviewer found the F11 table mathematically impossible: equal totals
(59/82) cannot coexist with an odd number of binary verdict flips. This script does not reuse the
earlier counting code; it counts each quantity once, with a definition printed next to it.
"""
import itertools
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.join(HERE, "phases_out_v3", "run")


def load(gate, optic, arm):
    f = os.path.join(RUN, optic, f"{gate}_REPLAY_{optic}_{arm}.json")
    d = json.load(open(f))
    if gate == "g153":
        key = lambda r: (r["study"], r["ct"], r["want"], r["n"])
    else:
        key = lambda r: (r["probe"], str(r["cluster"]))
    return {key(r): r for r in d["rows"]}


def axis(gate, a_side, b_side):
    """a_side / b_side are (optic, arm). Count each event type once, disjointly."""
    A = load(gate, *a_side)
    B = load(gate, *b_side)
    only_a = set(A) - set(B)
    only_b = set(B) - set(A)
    common = set(A) & set(B)

    ok_a = sum(1 for k in A if bool(A[k]["ok"]))
    ok_b = sum(1 for k in B if bool(B[k]["ok"]))

    fail_to_pass = [k for k in common if not bool(A[k]["ok"]) and bool(B[k]["ok"])]
    pass_to_fail = [k for k in common if bool(A[k]["ok"]) and not bool(B[k]["ok"])]
    verdict_keys = set(fail_to_pass) | set(pass_to_fail)

    pred_only = [k for k in common if A[k]["pred"] != B[k]["pred"] and k not in verdict_keys]
    rank_only = [k for k in common if [t[0] for t in A[k]["top3"]] != [t[0] for t in B[k]["top3"]]
                 and k not in verdict_keys and k not in set(pred_only)]
    rank_all = [k for k in common if [t[0] for t in A[k]["top3"]] != [t[0] for t in B[k]["top3"]]]
    pred_all = [k for k in common if A[k]["pred"] != B[k]["pred"]]
    changed = verdict_keys | set(pred_only) | set(rank_only)

    return {
        "a": f"{a_side[0]}/{a_side[1]}", "b": f"{b_side[0]}/{b_side[1]}", "gate": gate,
        "n_a": len(A), "n_b": len(B), "keys_only_a": len(only_a), "keys_only_b": len(only_b),
        "ok_a": ok_a, "ok_b": ok_b, "net": ok_b - ok_a,
        "fail_to_pass": len(fail_to_pass), "pass_to_fail": len(pass_to_fail),
        "verdict_flips_total": len(verdict_keys),
        "parity_check": (len(verdict_keys) - abs(ok_b - ok_a)) % 2 == 0,
        "pred_all_keys": len(pred_all), "pred_only": len(pred_only),
        "rank_all_keys": len(rank_all), "rank_only": len(rank_only), "changed_keys": len(changed),
        "examples_verdict": [list(k) for k in list(verdict_keys)[:5]],
        "examples_pred_all": [(list(k), A[k]["pred"], B[k]["pred"],
                              [t[0] for t in A[k]["top3"]][:2], [t[0] for t in B[k]["top3"]][:2])
                             for k in sorted(pred_all)],
    }


def main():
    out = {"axes": []}
    for gate in ("g153", "g82"):
        for arm in ("P", "A"):
            out["axes"].append(axis(gate, ("ON", arm), ("OFF", arm)))     # ON vs OFF
        for optic in ("ON", "OFF"):
            out["axes"].append(axis(gate, (optic, "P"), (optic, "A")))    # P vs A
    for r in out["axes"]:
        print(f"{r['gate']:5s} {r['a']:8s} vs {r['b']:8s} ok {r['ok_a']:3d}->{r['ok_b']:3d} "
              f"net {r['net']:+d}  flips {r['verdict_flips_total']:2d} "
              f"(f2p {r['fail_to_pass']}, p2f {r['pass_to_fail']}) parity_ok={r['parity_check']}  "
              f"pred {r['pred_all_keys']:2d} rank {r['rank_all_keys']:2d} changed {r['changed_keys']:2d}")
    p = os.path.join(HERE, "out", "AXES_RECOMPUTED.json")
    json.dump(out, open(p, "w"), ensure_ascii=False, indent=1)
    print("->", p)


if __name__ == "__main__":
    main()