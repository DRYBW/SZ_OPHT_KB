#!/usr/bin/env python3
"""KB-PARA-RETEST step 02: H-panel sampling (REVIEWER_LLM §4.3 four requirements).

Frame = part3_hpanel/units_frame_v2.tsv (2,025 units; 86 entries; 406 claims).
Anti-leakage exclusions (pre-registered, PROTOCOL §3.1):
  (a) exclude claims present in the v1.0 frozen 100-unit sample (key = library|cell_type|stage|gene)
  (b) PMID grouping isolation: exclude all units whose pmid occurs >= 3 times among the 70 v1.0
      returned-paragraph units.
Pool -> strata (tissue, availability, stage, rarity) -> n=100, 1 per non-empty cell + rest by
largest-remainder (Hamilton) proportional to N_h; within cell uniform random without replacement,
RNG seed 20261223; weight w_i = N_h / n_h over the POOL.

Writes part3_hpanel/sample_100_units_h.tsv and sample_100_allocation_h.json.
"""
import collections
import csv
import json
import random
from pathlib import Path

OUT = Path("/mnt/D/EyeKB/plans/coord_20261223/PARA_RETEST")
HP = OUT / "part3_hpanel"
V1 = Path("/mnt/D/EyeKB/plans/coord_20261221/PARA_EVIDENCE_AUDIT_M1_20261221")
SEED = 20261223
N_TARGET = 100
KEY = ("tissue", "availability", "stage", "rarity")


def ckey(r):
    return (r["library"], r["cell_type"], r["stage"], r["gene"])


def main():
    units = list(csv.DictReader(open(HP / "units_frame_v2.tsv", encoding="utf-8"), delimiter="\t"))
    v1 = list(csv.DictReader(open(V1 / "sample_100_units.tsv", encoding="utf-8"), delimiter="\t"))
    used_claims = {ckey(r) for r in v1}
    pm = collections.Counter(r["pmid"] for r in v1 if r["rank"] != "0" and r["pmid"])
    hot_pmids = sorted(k for k, v in pm.items() if v >= 3)

    excl_claim = [u for u in units if ckey(u) in used_claims]
    rest = [u for u in units if ckey(u) not in used_claims]
    excl_pmid = [u for u in rest if u["pmid"] in hot_pmids]
    pool = [u for u in rest if u["pmid"] not in hot_pmids]

    info = {
        "seed": SEED, "n_target": N_TARGET,
        "frame_units": len(units), "frame_claims": len({ckey(u) for u in units}),
        "eligible_v1_claims_by_key": len(used_claims),
        "excluded_units_v1_claim": len(excl_claim),
        "excluded_units_v1_claim_pct": round(100 * len(excl_claim) / len(units), 2),
        "hot_pmids_ge3_in_v1_returned": hot_pmids,
        "excluded_units_hot_pmid": len(excl_pmid),
        "excluded_units_hot_pmid_pct_of_rest": round(100 * len(excl_pmid) / len(rest), 2),
        "pool_units": len(pool), "pool_claims": len({ckey(u) for u in pool}),
    }

    cells = collections.defaultdict(list)
    for u in pool:
        cells[tuple(u[k] for k in KEY)].append(u)
    N_h = {k: len(v) for k, v in cells.items()}
    alloc = {k: 1 for k in cells}
    remaining = N_TARGET - len(cells)
    tot = sum(N_h.values())
    raw = {k: remaining * N_h[k] / tot for k in cells}
    base = {k: int(raw[k]) for k in cells}
    for k in cells:
        alloc[k] += base[k]
    left = N_TARGET - sum(alloc.values())
    if left > 0:
        for k in sorted(cells, key=lambda k: (-(raw[k] - base[k]), k))[:left]:
            alloc[k] += 1
    assert sum(alloc.values()) == N_TARGET, sum(alloc.values())

    rng = random.Random(SEED)
    sample = []
    for k in sorted(cells):
        pl = sorted(cells[k], key=lambda u: u["unit_id"])
        n_h = alloc[k]
        picked = rng.sample(pl, n_h) if n_h < len(pl) else list(pl)
        assert len(picked) == n_h, (k, n_h, len(pl))
        for u in picked:
            v = dict(u)
            v["stratum"] = "|".join(k)
            v["N_h_pool"] = N_h[k]
            v["n_h"] = n_h
            v["weight"] = round(N_h[k] / n_h, 6)
            v["pi_i"] = round(n_h / N_h[k], 6)
            sample.append(v)

    cols = list(sample[0].keys())
    with open(HP / "sample_100_units_h.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, delimiter="\t", quoting=csv.QUOTE_MINIMAL,
                           lineterminator="\n")
        w.writeheader()
        for r in sample:
            w.writerow({k: str(r.get(k, "")).replace("\t", " ").replace("\n", " ") for k in cols})

    alloc_out = dict(info)
    alloc_out["n_strata"] = len(cells)
    alloc_out["allocation_rule"] = ("1 per non-empty stratum + %d by largest-remainder proportional "
                                    "to N_h (pool)") % remaining
    alloc_out["sum_weights"] = round(sum(N_h[k] / alloc[k] for k in cells), 2)
    alloc_out["strata"] = [
        {"stratum": "|".join(k), "N_h_pool": N_h[k], "n_h": alloc[k],
         "weight": round(N_h[k] / alloc[k], 4),
         "N_h_frame": sum(1 for u in units if tuple(u[kk] for kk in KEY) == k),
         "excluded": sum(1 for u in units if tuple(u[kk] for kk in KEY) == k) - N_h[k]}
        for k in sorted(cells)]
    (HP / "sample_100_allocation_h.json").write_text(
        json.dumps(alloc_out, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps({k: info[k] for k in ("frame_units", "excluded_units_v1_claim",
                                           "excluded_units_hot_pmid", "pool_units", "pool_claims")},
                     ensure_ascii=False))
    print("n_strata", len(cells), "sample", len(sample), "sum weights", alloc_out["sum_weights"])


if __name__ == "__main__":
    main()
