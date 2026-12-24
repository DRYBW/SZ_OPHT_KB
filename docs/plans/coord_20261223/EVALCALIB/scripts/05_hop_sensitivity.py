#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KB-EVALCALIB step 5: is_a hop-count boundary sensitivity (fixed 0 / 1 / 2).

Descriptive only — no "best hop" search.  HOP CAP h means: a predicted_ancestor /
predicted_descendant pair counts as wide-compatible only when the shortest is_a
distance is <= h.  h=0 is equivalent to exact-only.

Writes:
  tables/03_ISA_HOP_SENSITIVITY.tsv      (corpus x arm x hopcap)
  tables/03_ISA_HOP_PAIRS_A4.tsv         (the 4 A4 subsumed pairs, per pair)
"""
import collections
import csv
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_atomic as LA  # noqa: E402

TAB = os.path.join(HERE, "tables")


def path(child, ancestor, terms=None):
    """Shortest is_a path (list of ids) from child up to ancestor, or None."""
    terms = terms or LA.get_terms()
    if child == ancestor:
        return [child]
    from collections import deque
    q = deque([[child]])
    seen = {child}
    while q:
        cur = q.popleft()
        for p in terms.get(cur[-1], {}).get("parents", []):
            if p == ancestor:
                return cur + [p]
            if p in terms and p not in seen:
                seen.add(p)
                q.append(cur + [p])
    return None


def main():
    out = []

    # ---------- A4 (cluster level, 18) ----------
    a4 = list(csv.DictReader(open(os.path.join(TAB, "02_A4_ATOMIC_PER_CLUSTER.tsv"),
                                  encoding="utf-8"), delimiter="\t"))
    for arm in ("kb", "tree_cnv2", "baseline", "tree_cnv3"):
        rs = [r for r in a4 if r["arm"] == arm]
        n = len(rs)
        for h in (0, 1, 2):
            wide = 0
            s_anc = 0
            for r in rs:
                rel = r["atomic_relation"]
                hops = int(r["isa_hops"]) if r["isa_hops"] else None
                if rel == "exact":
                    wide += 1
                    s_anc += 1
                elif rel in ("predicted_ancestor", "predicted_descendant"):
                    if hops is not None and hops <= h:
                        wide += 1
                    if rel == "predicted_ancestor" and hops is not None and hops <= h:
                        s_anc += 1
            out.append({"corpus": "A4", "unit": "cluster", "arm": arm, "hop_cap": h,
                        "denominator": n, "wide_n": wide, "wide_pct": round(100.0 * wide / n, 2),
                        "strict_exact_only_n": sum(1 for r in rs if r["atomic_relation"] == "exact"),
                        "strict_exact_only_pct": round(100.0 * sum(1 for r in rs if r["atomic_relation"] == "exact") / n, 2),
                        "strict_same_plus_pred_ancestor_n": s_anc,
                        "strict_same_plus_pred_ancestor_pct": round(100.0 * s_anc / n, 2)})

    # ---------- 8-volume (150 clusters, tree arm) ----------
    r8 = list(csv.DictReader(open(os.path.join(TAB, "02_REG8_ATOMIC_PER_CLUSTER.tsv"),
                                  encoding="utf-8"), delimiter="\t"))
    for arm in ("CN-v2", "CN-v4_R1", "CN-v4_R2"):
        rs = [r for r in r8 if r["arm"] == arm]
        n = len(rs)
        for h in (0, 1, 2):
            wide = s_anc = 0
            for r in rs:
                rel = r["atomic_relation"]
                hops = int(r["isa_hops"]) if r["isa_hops"] else None
                if rel == "exact":
                    wide += 1
                    s_anc += 1
                elif rel in ("predicted_ancestor", "predicted_descendant"):
                    if hops is not None and hops <= h:
                        wide += 1
                    if rel == "predicted_ancestor" and hops is not None and hops <= h:
                        s_anc += 1
            out.append({"corpus": "reg8", "unit": "cluster", "arm": arm, "hop_cap": h,
                        "denominator": n, "wide_n": wide, "wide_pct": round(100.0 * wide / n, 2),
                        "strict_exact_only_n": sum(1 for r in rs if r["atomic_relation"] == "exact"),
                        "strict_exact_only_pct": round(100.0 * sum(1 for r in rs if r["atomic_relation"] == "exact") / n, 2),
                        "strict_same_plus_pred_ancestor_n": s_anc,
                        "strict_same_plus_pred_ancestor_pct": round(100.0 * s_anc / n, 2)})

    # ---------- 28-volume (cell level, 1,511,831) ----------
    r28 = list(csv.DictReader(open(os.path.join(TAB, "03_REG28_ATOMIC_PER_VOL.tsv"),
                                   encoding="utf-8"), delimiter="\t"))
    for arm in ("CN-v2", "CN-v4_R1", "CN-v4_R2"):
        rs = [r for r in r28 if r["arm"] == arm]
        n = sum(int(r["n_cells"]) for r in rs)
        for h in (0, 1, 2):
            exact = sum(int(r["exact"]) for r in rs)
            anc = sum(int(r["predicted_ancestor"]) for r in rs)
            desc = sum(int(r["predicted_descendant"]) for r in rs)
            hops_le = 0
            if h >= 1:
                for row in rs:
                    for k in range(1, h + 1):
                        hops_le += int(row[f"hops_{k}"])
            # hops hist counts ALL subsumed (anc + desc) at that hop
            wide = exact + hops_le
            # predicted_ancestor only subset is not separately available per hop;
            # report wide only for 28 (strict_same_plus_anc needs direction x hop,
            # not stored -> left blank, honest)
            out.append({"corpus": "reg28", "unit": "cell", "arm": arm, "hop_cap": h,
                        "denominator": n, "wide_n": wide, "wide_pct": round(100.0 * wide / n, 2),
                        "strict_exact_only_n": exact,
                        "strict_exact_only_pct": round(100.0 * exact / n, 2),
                        "strict_same_plus_pred_ancestor_n": "",
                        "strict_same_plus_pred_ancestor_pct": ""})

    with open(os.path.join(TAB, "03_ISA_HOP_SENSITIVITY.tsv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()), delimiter="\t")
        w.writeheader()
        w.writerows(out)
    for r in out:
        print(r["corpus"], r["arm"], "cap", r["hop_cap"], "wide", r["wide_n"], r["wide_pct"],
              "| strict_exact", r["strict_exact_only_n"], "| strict_same+anc",
              r["strict_same_plus_pred_ancestor_n"])

    # ---------- A4 subsumed pairs, per pair instance (4 rows) ----------
    terms = LA.get_terms()
    pairs = []
    for r in a4:
        if r["atomic_relation"] in ("predicted_ancestor", "predicted_descendant"):
            if r["atomic_relation"] == "predicted_ancestor":
                p = path(r["truth_cl"], r["pred_cl"], terms)
                direction = "we_coarser (pred = ancestor of truth)"
            else:
                p = path(r["pred_cl"], r["truth_cl"], terms)
                direction = "we_finer (pred = descendant of truth)"
            pairs.append({
                "arm": r["arm"], "cluster": r["cluster"],
                "truth_cl": r["truth_cl"], "pred_cl": r["pred_cl"],
                "atomic_relation": r["atomic_relation"], "direction": direction,
                "isa_hops": r["isa_hops"],
                "isa_path": " <- ".join(p) if p else "",
                "path_names": " <- ".join(terms[x].get("name", x) for x in p) if p else "",
                "in_weighted_reading": "yes",
                "hop_cap_1_effect": "would flip to incompatible_branch (wide loss) at cap<=1",
            })
    with open(os.path.join(TAB, "03_ISA_HOP_PAIRS_A4.tsv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(pairs[0].keys()), delimiter="\t")
        w.writeheader()
        w.writerows(pairs)
    print("\n=== A4 subsumed pairs ===")
    for p in pairs:
        print(p)

    # hop histogram per corpus (descriptive)
    print("\n=== 8-vol hop histogram (per arm) ===")
    for arm in ("CN-v2", "CN-v4_R1", "CN-v4_R2"):
        c = collections.Counter(r["isa_hops"] for r in r8 if r["arm"] == arm and r["isa_hops"] != "")
        print(arm, dict(sorted(c.items(), key=lambda x: int(x[0]))))


if __name__ == "__main__":
    main()
