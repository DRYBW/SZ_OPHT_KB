#!/usr/bin/env python3
"""Wave 1.5-A frozen scoring-item extractor.

Computes the set of items each gate will score, WITHOUT touching the scoring path.

Design constraint, and the reason this file exists at all: to pre-freeze "which items
get scored" one has to re-evaluate each gate's own inclusion rules. Each of these rules
has been argued to be independent of the prediction outcome — NOT because it happens to
run before the single `query_marker` call. At least one of them demonstrably does not:

  GATE153  N[i] >= MIN_CELLS(200)                     :273
  GATE153  top_genes(...) non-empty (MIN_DET=0.10)    :279-281
  GATE153  ct in T2G (T2G_O / KB2G are source literals) :292-294   <- AFTER :283
  GATE82   purity >= 0.80 and tg != "UNMAPPED"        :96

So this file never imports `eyekb_core`, never calls `query_marker`, and refuses to run
if a protected module is already in `sys.modules`.

Two things it deliberately does NOT do hands-free:

  1. It does not transcribe the gate's truth-mapping literals. It `exec`s the literal
     block of GATE153.py (byte range recorded below) in a bare namespace. Transcription
     drift is a real failure mode and hashing the source is a better contract than
     retyping 80 lines of dict assignments.
  2. It does not decide whether comparing against an existing artefact is admissible
     provenance. `--compare` takes an artefact and reports the diff; whether that diff
     counts as validation is a ruling, not a script decision.

Subcommands
  id153   --parts DIR [--merged] [--out FILE]
  id82    --cache DIR [--out FILE]
  compare --gate 153|82 --frozen FILE --artefact FILE

Every invocation writes a provenance block: gate source sha256, input file sha256,
argv, and interpreter.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

TAG = "WAVE15A_EXTRACT_V1"

# GATE153.py: pure-literal truth-mapping block, no I/O, no KB access.
# Verified by inspection: lines 34-117 are dict construction and string literals only.
T2G_BLOCK = (34, 117)

MIN_CELLS = 200
MIN_DET = 0.10
TOPN = 100


# ---------------------------------------------------------------- provenance

def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def guard_no_core() -> None:
    """Refuse to run if a protected module has already been imported."""
    protected = {"eyekb_core", "eyekb_states", "eyekb_tree_matrix", "tree_matrix_helper"}
    hit = sorted(protected & set(sys.modules))
    if hit:
        raise SystemExit(
            f"{TAG}: refusing to run — protected module(s) already imported: {hit}. "
            "This tool must not run in a process that has loaded a core."
        )


def guard_identity_unique(items: list, id_keys: tuple, gate_label: str) -> None:
    """Freeze-stage identity checks I1, I2 and I3 of §5.4.1, on the EXPECTED set.

    I1  every expected identity occurs exactly once (multiplicity == 1)
    I2  the derived sort key is unique across distinct identities
    I3  every identity element is a non-empty string, with no coercion

    These are freeze conditions: failure stops the freeze (§14 item 3). None of the three is a
    tie-break, and none of them repairs the input. I1 runs before I2 on purpose — two identical
    identities also share a sort key, so running I2 first would relabel every genuine duplicate
    as a separator collision.
    """
    idents, keys = [], []
    for n, it in enumerate(items):
        tup = []
        for k in id_keys:
            v = it.get(k)
            if not isinstance(v, str):
                raise SystemExit(
                    f"[{TAG}] I3 FAIL: {gate_label} item[{n}].{k} must be a JSON string, got "
                    f"{type(v).__name__} {v!r}. str() coercion is refused."
                )
            if v == "":
                raise SystemExit(f"[{TAG}] I3 FAIL: {gate_label} item[{n}].{k} is empty")
            tup.append(v)
        tup = tuple(tup)
        idents.append(tup)
        keys.append("|".join(tup))

    seen: dict = {}
    for n, t in enumerate(idents):
        if t in seen:
            raise SystemExit(
                f"[{TAG}] I1 FAIL: duplicate identity {t!r} at items {seen[t]} and {n} "
                f"({gate_label}). Multiplicity must be 1; no index is invented."
            )
        seen[t] = n

    kseen: dict = {}
    for n, k in enumerate(keys):
        if k in kseen:
            raise SystemExit(
                f"[{TAG}] I2 FAIL: sort-key collision in {gate_label}: distinct identities "
                f"{idents[kseen[k]]!r} and {idents[n]!r} both render as {k!r}"
            )
        kseen[k] = n

    print(f"[{TAG}] identity checks I1/I2/I3 passed on {gate_label}: n={len(idents)} unique")


def provenance(gate_path: str | None, inputs: list[str], argv: list[str]) -> dict:
    return {
        "tag": TAG,
        "argv": argv,
        "python": sys.version.split()[0],
        "executable": sys.executable,
        "gate_source": gate_path,
        "gate_sha256": sha256_file(gate_path) if gate_path else None,
        "inputs": [{"path": p, "sha256": sha256_file(p)} for p in inputs],
    }


# ---------------------------------------------------------------- GATE153

def load_truth_block(gate_path: str, merged: bool = False) -> dict:
    """Exec the literal block of GATE153.py and return the truth-mapping dicts.

    The block is pure dict/string construction. It is exec'd in a namespace with no
    builtins access to the knowledge base, no argparse, no file handles.

    Two names from the gate's own argv handling are supplied deliberately:
      MERGED  selects T2G_M over T2G_O, exactly as the gate does on --merged
      ARGS    only matters for `--twin`, which rewrites KB2G (used by `ok`), not T2G
              (used by `want`); identity is unaffected, so it is empty and recorded
    """
    src = open(gate_path, encoding="utf-8").read().splitlines()
    lo, hi = T2G_BLOCK
    block = "\n".join(src[lo - 1:hi])
    if "query_marker" in block or "_load_marker_dbs" in block or "open(" in block:
        raise SystemExit(f"{TAG}: literal block range {T2G_BLOCK} is no longer pure literals")
    # The block needs a handful of builtins (dict/list/set/str/...) and nothing else.
    # No open, no import, no attribute reaching into a module: this slice cannot touch
    # the filesystem or the knowledge base even if its range drifts.
    safe = {k: __builtins__[k] if isinstance(__builtins__, dict) else getattr(__builtins__, k)
            for k in ("dict", "list", "set", "tuple", "str", "int", "float", "bool",
                      "len", "range", "sorted", "enumerate", "zip", "repr")}
    ns: dict = {"__builtins__": safe, "MERGED": bool(merged), "ARGS": []}
    exec(compile(block, f"{gate_path}:{lo}-{hi}", "exec"), ns)
    out = {"T2G": ns["T2G"], "T2G_O": ns["T2G_O"], "T2G_M": ns["T2G_M"], "KB2G": ns["KB2G"]}
    out["block_sha256"] = hashlib.sha256(block.encode()).hexdigest()
    out["block_range"] = [lo, hi]
    out["twin_applied"] = False
    out["merged"] = bool(merged)
    return out


def cmd_id153(args) -> None:
    import collections

    import numpy as np

    gate = args.gate_source
    truth = load_truth_block(gate, merged=args.merged)
    T2G = truth["T2G"]

    parts = sorted(
        os.path.join(args.parts, f) for f in os.listdir(args.parts) if f.startswith("part_") and f.endswith(".npz")
    )
    if not parts:
        raise SystemExit(f"{TAG}: no part_*.npz under {args.parts}")

    union: list[str] = []
    gidx: dict[str, int] = {}
    S_list, SS_list, NZ_list, N_list, keys, tis, srcs = [], [], [], [], [], [], []

    for pi, fp in enumerate(parts):
        z = np.load(fp, allow_pickle=True)
        g = [str(x) for x in z["genes"]]
        pos = []
        for x in g:
            if x not in gidx:
                gidx[x] = len(union)
                union.append(x)
            pos.append(gidx[x])
        pos = np.array(pos, dtype=np.int64)
        S_list.append((z["S"].astype(np.float64), pos))
        SS_list.append((z["SS"].astype(np.float64), pos))
        NZ_list.append((z["NZ"].astype(np.float64), pos))
        N_list.append(z["N"].astype(np.float64))
        keys += [f"p{pi}|{k}" for k in z["keys"]]
        tis += [str(x) for x in z["tissue"]]
        srcs += [pi] * len(z["keys"])

    ncol = len(union)

    def expand(item):
        M, pos = item
        out = np.zeros((M.shape[0], ncol), dtype=np.float64)
        out[:, pos] = M
        return out

    S = np.vstack([expand(x) for x in S_list])
    SS = np.vstack([expand(x) for x in SS_list])
    NZ = np.vstack([expand(x) for x in NZ_list])
    N = np.concatenate(N_list)
    srcs_a = np.array(srcs, dtype=np.int32)

    by_src: dict[int, list[int]] = collections.defaultdict(list)
    for i, s in enumerate(srcs_a):
        by_src[int(s)].append(i)

    def group_stats(i, same_src_rows):
        n_in = N[i]
        s_in, q_in = S[i], SS[i]
        n_out = N[same_src_rows].sum() - n_in
        s_out = S[same_src_rows].sum(0) - s_in
        q_out = SS[same_src_rows].sum(0) - q_in
        m_in = s_in / n_in
        m_out = s_out / n_out
        v_in = np.maximum(q_in / n_in - m_in ** 2, 1e-12)
        v_out = np.maximum(q_out / n_out - m_out ** 2, 1e-12)
        t = (m_in - m_out) / np.sqrt(v_in / n_in + v_out / n_out)
        det_in = NZ[i] / n_in
        det_out = (NZ[same_src_rows].sum(0) - NZ[i]) / n_out
        return t, det_in, det_out, n_in, n_out

    def top_genes(i, same_src_rows, k=TOPN):
        t, det_in, det_out, _, _ = group_stats(i, same_src_rows)
        t2 = np.where(det_in >= MIN_DET, t, -np.inf)
        order = np.argsort(-t2)[:k]
        return [union[j] for j in order if np.isfinite(t2[j])]

    items, skipped = [], []
    for i, k in enumerate(keys):
        n_in = N[i]
        if n_in < MIN_CELLS:
            skipped.append({"key": k, "reason": "n_below_MIN_CELLS", "n": int(n_in)})
            continue
        seg = k.split("|")
        src_code = seg[0]
        study = seg[1] if len(seg) > 2 else "?"
        ct = seg[-1]
        gs = top_genes(i, by_src[int(srcs_a[i])])
        if not gs:
            skipped.append({"key": k, "reason": "top_genes_empty", "n": int(n_in)})
            continue
        want = T2G.get(ct)
        if not want:
            skipped.append({"key": k, "reason": "ct_not_in_T2G", "n": int(n_in), "ct": ct})
            continue
        items.append(
            {
                "src": src_code,
                "study": study,
                "ct": ct,
                "n": int(n_in),
                "want": want,
                "tissue": str(tis[i]),
                "genes": gs,
                "row_index": i,
            }
        )

    payload = {
        "gate": "GATE153",
        "source": gate,
        "merged": bool(args.merged),
        "min_cells": MIN_CELLS,
        "min_det": MIN_DET,
        "topn": TOPN,
        "n_items": len(items),
        "n_keys": len(keys),
        "truth_block": {"range": truth["block_range"], "sha256": truth["block_sha256"],
                        "merged": truth["merged"], "twin_applied": truth["twin_applied"],
                        "note": "block exec'd in a namespace with no open/import; MERGED supplied, ARGS empty"},
        "items": items,
        "skipped": skipped,
        "provenance": provenance(gate, parts, sys.argv),
    }
    guard_identity_unique(items, ("study", "ct"), "GATE153")
    write_json(args.out, payload)
    print(
        f"[{TAG}] GATE153 items={len(items)} keys={len(keys)} skipped={len(skipped)} "
        f"(n<{MIN_CELLS}: {sum(1 for s in skipped if s['reason']=='n_below_MIN_CELLS')}, "
        f"no_genes: {sum(1 for s in skipped if s['reason']=='top_genes_empty')}, "
        f"no_t2g: {sum(1 for s in skipped if s['reason']=='ct_not_in_T2G')})"
    )


# ---------------------------------------------------------------- GATE82

def cmd_id82(args) -> None:
    sets = args.sets
    items, skipped = [], []
    inputs = []
    for tag in sets:
        fp = os.path.join(args.cache, tag + ".tsv")
        if not os.path.exists(fp):
            raise SystemExit(f"{TAG}: missing {fp}")
        inputs.append(fp)
        rows = open(fp, encoding="utf-8").read().splitlines()
        hdr = rows[0].split("\t")
        col = {c: j for j, c in enumerate(hdr)}
        for line in rows[1:]:
            if not line.strip():
                continue
            f = line.split("\t")
            r = {c: f[j] for c, j in col.items() if j < len(f)}
            try:
                purity = float(r.get("purity", "nan"))
            except ValueError:
                purity = float("nan")
            keep = (purity >= 0.80) and (r.get("tg") != "UNMAPPED")
            if not keep:
                skipped.append(
                    {"probe": tag, "cluster": r.get("cluster"), "reason": "purity_or_tg_filter",
                     "purity": purity, "tg": r.get("tg")}
                )
                continue
            genes = [g for g in str(r.get("genes", "")).split(",") if g]
            items.append(
                {
                    "probe": tag,
                    "cluster": str(r["cluster"]),
                    "n": int(float(r["n"])),
                    "purity": purity,
                    "truth": str(r["truth"]),
                    "tg": str(r["tg"]),
                    "tissue": str(r["tissue"]),
                    "genes": genes[:12],
                }
            )

    payload = {
        "gate": "GATE82",
        "cache": args.cache,
        "sets": sets,
        "filters": {"purity_min": 0.80, "tg_exclude": "UNMAPPED"},
        "n_items": len(items),
        "items": items,
        "skipped": skipped,
        "provenance": provenance(None, inputs, sys.argv),
    }
    guard_identity_unique(items, ("probe", "cluster"), "GATE82")
    write_json(args.out, payload)
    print(f"[{TAG}] GATE82 items={len(items)} skipped={len(skipped)}")


# ---------------------------------------------------------------- compare

CORE_INDEPENDENT_FIELDS = {
    # Fields whose values have been established to be independent of prediction outcomes.
    # Note GATE153's rows carry no `src` field even though its internal record does — the
    # artefact, not the source, is authoritative. The independence argument is about what each
    # field's value is derived from, NOT about when the row happened to be written: the row JSON
    # may be emitted after scoring. (R12)
    "153": ["study", "ct", "n", "want", "tissue"],
    "82": ["probe", "cluster", "n", "purity", "truth", "tg", "tissue"],
}


def cmd_compare(args) -> None:
    frozen = json.load(open(args.frozen, encoding="utf-8"))
    artefact = json.load(open(args.artefact, encoding="utf-8"))
    fields = CORE_INDEPENDENT_FIELDS[args.gate]

    art_rows = artefact["rows"] if isinstance(artefact, dict) and "rows" in artefact else artefact
    if not isinstance(art_rows, list):
        raise SystemExit(f"{TAG}: cannot find a row list in {args.artefact}")

    def key_of(r):
        return tuple(_norm(r.get(f)) for f in fields)

    f_keys = [key_of(r) for r in frozen["items"]]
    a_keys = [key_of(r) for r in art_rows]

    from collections import Counter

    cf, ca = Counter(f_keys), Counter(a_keys)
    only_frozen = list((cf - ca).elements())
    only_artefact = list((ca - cf).elements())

    report = {
        "gate": args.gate,
        "fields_compared": fields,
        "fields_withheld": {
            "153": ["pred", "ok", "top3", "genes"],
            "82": ["pred", "ok", "top3", "genes"],
        }[args.gate],
        "why_withheld": "their values have NOT been established to be independent of prediction "
                        "outcomes, so validating against them would be recovering from a scoring "
                        "result. Note this is a statement about what each value is derived from, not "
                        "about when the row was written: the row JSON may be emitted after scoring",
        "mismatch_means": "provenance or replication consistency UNRESOLVED. The historical artefact "
                          "is not treated as the correct answer, and the extractor must not be tuned "
                          "until it agrees. A mismatch suspends freezing pending investigation of at "
                          "least: input version, gate version, artefact completeness, static reading "
                          "of field semantics, and extractor implementation.",
        "match_means": "consistency with the historical reference within the compared scope. It does "
                       "not establish correctness.",
        "n_frozen": len(f_keys),
        "n_artefact": len(a_keys),
        "n_identical": len(f_keys) - len(only_frozen),
        "only_in_frozen": [dict(zip(fields, k)) for k in only_frozen],
        "only_in_artefact": [dict(zip(fields, k)) for k in only_artefact],
        "match": not only_frozen and not only_artefact,
        "provenance": provenance(None, [args.frozen, args.artefact], sys.argv),
    }
    write_json(args.out, report)
    print(
        f"[{TAG}] compare gate={args.gate} frozen={len(f_keys)} artefact={len(a_keys)} "
        f"identical={report['n_identical']} only_frozen={len(only_frozen)} only_artefact={len(only_artefact)} "
        f"=> {'MATCH' if report['match'] else 'MISMATCH'}"
    )
    if not report["match"]:
        sys.exit(2)


def _norm(v):
    if isinstance(v, float) and v == int(v):
        return int(v)
    return v


# ---------------------------------------------------------------- io

def write_json(path: str | None, payload: dict) -> None:
    text = json.dumps(payload, ensure_ascii=False, indent=1, sort_keys=False)
    if path:
        open(path, "w", encoding="utf-8").write(text + "\n")
    else:
        print(text)


def main() -> None:
    guard_no_core()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p1 = sub.add_parser("id153")
    p1.add_argument("--parts", required=True)
    p1.add_argument("--gate-source", default="/mnt/D/EyeKB/plans/panel_ops_20261203/GATE153.py")
    p1.add_argument("--merged", action="store_true")
    p1.add_argument("--out")
    p1.set_defaults(func=cmd_id153)

    p2 = sub.add_parser("id82")
    p2.add_argument("--cache", default="/mnt/D/EyeKB/plans/refmap_plan_20261201/probe_cache")
    p2.add_argument("--sets", nargs="+", default=["cn", "tm", "as", "ret"])
    p2.add_argument("--out")
    p2.set_defaults(func=cmd_id82)

    p3 = sub.add_parser("compare")
    p3.add_argument("--gate", required=True, choices=["153", "82"])
    p3.add_argument("--frozen", required=True)
    p3.add_argument("--artefact", required=True)
    p3.add_argument("--out")
    p3.set_defaults(func=cmd_compare)

    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()