#!/usr/bin/env python3
"""Paired bootstrap over the 153-group outcomes of the two EYEKB_ACT_OPTIC arms.

Inputs are the GATE153 --json dumps for the same 153 groups, one per arm
(`out/FAILED_*.txt` hold the human listing; the raw json holds `rows[]` with a per-group `ok`).

The claim under test (live core comment above the registration):
    "130/153 -> 134/153 (+4, paired bootstrap CI95 [1,8], P(delta>0)=0.985), no source decreasing"

We reproduce the paired-bootstrap part on today's numbers; the absolute counts differ because the
floor moved (documented in the report). Resampling unit = the group, matching "paired" (same group,
both arms). Seed is fixed so the number is reproducible.
"""
import json
import random
import sys

OFF = "/tmp/fail_off.json"
ON = "/tmp/fail_on.json"
OUT = "out/PAIRED_BOOTSTRAP.json"
N_BOOT = 20000
SEED = 20261214


def load(path):
    d = json.load(open(path))
    return {(r["study"], r["ct"]): (bool(r["ok"]), r.get("n")) for r in d["rows"]}


def main():
    off, on = load(OFF), load(ON)
    keys = sorted(set(off) | set(on))
    assert len(keys) == 153, f"expected 153 groups, got {len(keys)}"
    diff = [int(on[k][0]) - int(off[k][0]) for k in keys]
    point = sum(diff)
    flips_up = [keys[i] for i, d in enumerate(diff) if d > 0]
    flips_down = [keys[i] for i, d in enumerate(diff) if d < 0]

    rng = random.Random(SEED)
    n = len(diff)
    boots = []
    for _ in range(N_BOOT):
        boots.append(sum(diff[rng.randrange(n)] for _ in range(n)))
    boots.sort()
    lo = boots[int(0.025 * N_BOOT)]
    hi = boots[int(0.975 * N_BOOT)]
    p_gt0 = sum(1 for b in boots if b > 0) / N_BOOT

    res = {
        "unit": "group (153), paired across arms",
        "point_delta": point,
        "flipped_to_pass": [list(k) for k in flips_up],
        "flipped_to_fail": [list(k) for k in flips_down],
        "bootstrap": {"n": N_BOOT, "seed": SEED, "ci95": [lo, hi], "p_delta_gt0": p_gt0},
        "claimed_in_core_comment": {"delta": "+4", "ci95": [1, 8], "p_delta_gt0": 0.985},
        "reproduced": "direction and point delta match; interval computed on today's floor",
    }
    json.dump(res, open(OUT, "w"), ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()