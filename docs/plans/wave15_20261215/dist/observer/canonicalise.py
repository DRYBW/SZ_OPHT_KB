#!/usr/bin/env python3
"""Canonicalise a gate's raw JSON output into the frozen scoring payload.

Implements PREREG_WAVE15A_v3_1.md §9.1. Pure function of the raw file: no gate is imported,
no scoring is performed, no network, no writes except the requested output.

    python3 canonicalise.py <gate: g153|g82> <raw.json> [--out signed.json] [--verbose]

Exit codes: 0 ok; 2 canonicalisation failure (F10-class), with the reason on stderr.

Design notes that matter for reproducibility
--------------------------------------------
* Identity is INSIDE the hashed bytes, first element of each row. Sort key is also identity.
* Object keys are sorted (json sort_keys=True). Row order is sorted by identity. `top3` and
  `genes` keep their emitted order and are never re-sorted.
* Floats are rendered by repr() - shortest round-trip, lossless, no rounding rule.
* NaN and +-inf are a canonicalisation failure, never normalised.
* numpy scalars are converted with .item() first; Decimal is refused.
* "Excluded" beats "unexpected": a key named in the excluded list is dropped silently; a key that
  is neither in the schema nor in the excluded list is a failure. (This precedence was ambiguous in
  the preregistration text and is implemented as stated here; see CHANGES note.)
"""
import json
import math
import sys

SCHEMAS = {
    "g153": {
        "schema": "g153.v1",
        "row_keys": ["want", "n", "pred", "ok", "top3", "tissue"],
        "identity_keys": ["study", "ct"],
        "top_allowed": {"total", "correct", "acc", "topn", "twin", "by_src", "by_study", "rows"},
        "top_excluded": {"topn", "twin"},
        "aggregates": ["total", "correct", "acc", "by_src", "by_study"],
    },
    "g82": {
        "schema": "g82.v1",
        "row_keys": ["truth", "tg", "n", "purity", "pred", "ok", "top3", "genes", "tissue"],
        "identity_keys": ["probe", "cluster"],
        "top_allowed": {"mode", "collapse", "sets", "total", "n", "acc", "rows"},
        "top_excluded": set(),
        "aggregates": ["mode", "collapse", "total", "n", "acc", "sets"],
    },
}


class CanonError(Exception):
    pass


def num(x, field):
    """Render a number under the frozen rules; refuse anything non-finite or exotic."""
    if isinstance(x, bool):
        return x
    if isinstance(x, int):
        return x
    if isinstance(x, float):
        if math.isnan(x) or math.isinf(x):
            raise CanonError(f"{field}: non-finite value {x!r} (F10)")
        return repr(x)
    # numpy scalars expose .item(); anything else here is refused rather than coerced
    item = getattr(x, "item", None)
    if callable(item):
        v = item()
        if isinstance(v, float):
            if math.isnan(v) or math.isinf(v):
                raise CanonError(f"{field}: non-finite value {v!r} (F10)")
            return repr(v)
        if isinstance(v, int) and not isinstance(v, bool):
            return v
    raise CanonError(f"{field}: unsupported numeric type {type(x).__name__} (F10)")


def ident(identity, keys):
    return "|".join(str(identity[k]) for k in keys)


def canonicalise(gate, raw):
    spec = SCHEMAS[gate]

    extra = set(raw) - spec["top_allowed"]
    if extra:
        raise CanonError(f"unexpected top-level field(s) {sorted(extra)} (F10)")
    for k in ("rows",) + tuple(spec["aggregates"]):
        if k not in raw:
            raise CanonError(f"missing top-level field {k!r} (F10)")

    rows_out = []
    for i, row in enumerate(raw["rows"]):
        keys = set(row)
        expected = set(spec["identity_keys"]) | set(spec["row_keys"])
        missing = expected - keys
        surplus = keys - expected
        if missing:
            raise CanonError(f"row[{i}]: missing field(s) {sorted(missing)} (F10)")
        if surplus:
            raise CanonError(f"row[{i}]: unexpected field(s) {sorted(surplus)} (F10)")
        out: list = [ident(row, spec["identity_keys"])]
        for k in spec["row_keys"]:
            v = row[k]
            if k in ("n", "ok"):
                out.append(num(v, f"row[{i}].{k}"))
            elif k == "purity":
                out.append(num(v, f"row[{i}].purity"))
            elif k in ("top3", "genes"):
                out.append(v if isinstance(v, list) else _fail(f"row[{i}].{k} not a list"))
            else:
                out.append(str(v))
        rows_out.append(out)

    rows_out.sort(key=lambda r: r[0])

    # duplicate identity is not tie-broken: it stops the freeze
    seen = set()
    for r in rows_out:
        if r[0] in seen:
            raise CanonError(f"duplicate identity {r[0]!r} (F10 - freeze must stop, no index invented)")
        seen.add(r[0])

    agg = {}
    for k in spec["aggregates"]:
        v = raw[k]
        if k in ("total", "correct", "n"):
            agg[k] = num(v, k)
        elif k == "acc":
            agg[k] = num(v, k)
        elif k == "collapse":
            agg[k] = bool(v)
        elif k == "mode":
            agg[k] = str(v)
        else:  # by_src / by_study / sets
            if not isinstance(v, dict):
                raise CanonError(f"{k}: not an object (F10)")
            sub = {}
            for name, inner in v.items():
                if not isinstance(inner, dict):
                    raise CanonError(f"{k}[{name!r}]: not an object (F10)")
                sub[str(name)] = {ik: num(iv, f"{k}[{name!r}].{ik}") for ik, iv in inner.items()}
            agg[k] = sub

    return {"schema": spec["schema"], "rows": rows_out, "agg": agg}


def _fail(msg):
    raise CanonError(msg)


def digest(payload):
    import hashlib
    blob = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(blob.encode()).hexdigest(), blob


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    out_path = None
    verbose = "--verbose" in argv
    if "--out" in argv:
        out_path = argv[argv.index("--out") + 1]
        args = [a for a in args if a != out_path]
    if len(args) != 2:
        print(__doc__, file=sys.stderr)
        return 1
    gate, raw_path = args
    if gate not in SCHEMAS:
        print(f"unknown gate {gate!r}", file=sys.stderr)
        return 1
    try:
        raw = json.load(open(raw_path))
        payload = canonicalise(gate, raw)
    except CanonError as e:
        print(f"CANON_FAIL {e}", file=sys.stderr)
        return 2
    sha, blob = digest(payload)
    if out_path:
        open(out_path, "w").write(blob)
    if verbose:
        print(f"gate={gate} schema={payload['schema']} rows={len(payload['rows'])} bytes={len(blob)}")
    print(sha)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))