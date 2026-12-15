#!/usr/bin/env python3
"""Canonicalise a gate's raw JSON output into the frozen scoring payload.

Implements PREREG_WAVE15A_v3_4.md §9.1, which is the ONLY normative definition of the
construction. §5.4 of that document defines the raw whitelist and nothing else; if the two
disagree, §9.1 governs and §5.4 is a defect.

    python3 canonicalise.py <gate: g153|g82> <raw.json> [--out signed.json] [--verbose]

Pure function of the raw file: no gate is imported, no scoring, no network, no writes except
the requested output.

Exit codes: 0 ok; 2 canonicalisation failure (F10-class), reason on stderr.

Why certain choices are made (each one is a falsification condition R09b must survive)
----------------------------------------------------------------------------------------
* Identity is STORED as a list, and the sort key is DERIVED from it and NOT stored.
  Storing the joined string would merge two distinct checks into one: "identity multiplicity
  is 1" and "derived sort key is unique" would become the same set lookup. It would also make
  a legitimate identity containing '|' indistinguishable from a genuine duplicate.
* Identity elements must already be JSON strings. No str() coercion: `str(None)` is "None",
  which would silently turn a missing value into a plausible-looking identity.
* Number rendering is type-directed from the raw JSON lexical form: `1` loads as int and
  renders as 1, `1.0` loads as float and renders as "1.0". Two compliant implementations
  cannot disagree, because the input text fixes the type before canonicalisation begins.
  (v3.3 §5.4 carried a per-field exception claiming top3[1] is non-integer on both gates and
  must go through repr(float); the artefacts refute it -- top3[1] is int on both gates.)
* `ok` is bool on GATE153 and int 0/1 on GATE82. Both are carried as-is. It is never compared
  across gates, so the type difference cannot produce a false equality.
* `topn` / `twin` are excluded from the payload by name, and changing only them must leave the
  canonical hash unchanged. `by_src` / `by_study` / `sets` are inside `agg`, and changing only
  them must change the hash. Both directions are asserted in test_canonicalise_synthetic.py.
* `agg` is the reduced top level: every whitelisted non-row, non-excluded field. This gives
  both gates the same three-key envelope (schema, rows, agg) and one structural rule. For
  GATE82 that places the two configuration scalars `mode` and `collapse` inside `agg`; they
  affect the score, so they must be inside the hashed bytes.
* "Excluded" beats "unexpected" is not left to prose. The schema table is checked at import
  time so that aggregates + rows + excluded == allowed exactly. A field that is not registered
  therefore cannot silently disappear through the excluded list: unknown is always F10.
"""
import json
import math
import sys

SCHEMAS = {
    "g153": {
        "schema": "g153.v2",
        "identity_keys": ["study", "ct"],
        "evidence_keys": ["want", "n", "pred", "ok", "top3", "tissue"],
        "top_allowed": {"total", "correct", "acc", "topn", "twin", "by_src", "by_study", "rows"},
        "top_excluded": {"topn", "twin"},
        "aggregates": ["total", "correct", "acc", "by_src", "by_study"],
        # declared, measured on the artefacts, not assumed
        "field_types": {"n": "int", "ok": "bool", "top3": "list2", "text": ("want", "pred", "tissue")},
    },
    "g82": {
        "schema": "g82.v2",
        "identity_keys": ["probe", "cluster"],
        "evidence_keys": ["truth", "tg", "n", "purity", "pred", "ok", "top3", "genes", "tissue"],
        "top_allowed": {"mode", "collapse", "sets", "total", "n", "acc", "rows"},
        "top_excluded": set(),
        "aggregates": ["mode", "collapse", "total", "n", "acc", "sets"],
        "field_types": {"n": "int", "ok": "int01", "purity": "float", "top3": "list2",
                        "genes": "liststr", "text": ("truth", "tg", "pred", "tissue")},
    },
}


class CanonError(Exception):
    pass


def _selfcheck_schema():
    """No unregistered field can vanish through the excluded list; no branch can drift."""
    for gate, s in SCHEMAS.items():
        allowed, excluded, aggs = set(s["top_allowed"]), set(s["top_excluded"]), set(s["aggregates"])
        if not excluded <= allowed:
            raise AssertionError(f"{gate}: excluded not a subset of allowed: {excluded - allowed}")
        covered = aggs | {"rows"} | excluded
        if covered != allowed:
            raise AssertionError(
                f"{gate}: allowed != aggregates+rows+excluded; unregistered-and-droppable: "
                f"{allowed - covered}; registered-but-absent: {covered - allowed}")
        if aggs & excluded:
            raise AssertionError(f"{gate}: a field is both aggregated and excluded: {aggs & excluded}")
        dup = set(s["identity_keys"]) & set(s["evidence_keys"])
        if dup:
            raise AssertionError(f"{gate}: identity keys also used as evidence: {dup}")


_selfcheck_schema()


def num(x, field):
    """Render a number under the frozen rules; refuse anything non-finite or exotic.

    Type-directed: the JSON lexical form decides. int -> int, bool -> true/false,
    float -> repr() (shortest round-trip, lossless, no rounding rule).
    """
    if isinstance(x, bool):
        return x
    if isinstance(x, int):
        return x
    if isinstance(x, float):
        if math.isnan(x) or math.isinf(x):
            raise CanonError(f"{field}: non-finite value {x!r} (F10)")
        return repr(x)
    item = getattr(x, "item", None)
    if callable(item):
        v = item()
        if isinstance(v, bool):
            return v
        if isinstance(v, int):
            return v
        if isinstance(v, float):
            if math.isnan(v) or math.isinf(v):
                raise CanonError(f"{field}: non-finite value {v!r} (F10)")
            return repr(v)
    raise CanonError(f"{field}: unsupported numeric type {type(x).__name__} (F10)")


def identity_of(row, keys, where):
    """Identity is a list of JSON strings. Non-str is refused, never coerced."""
    out = []
    for k in keys:
        if k not in row:
            raise CanonError(f"{where}: missing identity field {k!r} (F10)")
        v = row[k]
        if not isinstance(v, str):
            raise CanonError(
                f"{where}.{k}: identity element must be a JSON string, got {type(v).__name__} "
                f"{v!r} (F10 - str() coercion is refused: str(None) is 'None')")
        if v == "":
            raise CanonError(f"{where}.{k}: empty identity element (F10)")
        if "|" in v:
            # Not refused: it is legitimate data. It is registered as a collision risk and
            # detected by sort_key_uniqueness below, which reports it as a collision rather
            # than as a duplicate identity.
            pass
        out.append(v)
    return out


def sort_key(identity):
    return "|".join(identity)


def pair_list2(v, field):
    """top3: a list of exactly [str, finite number] pairs, carried in emitted order."""
    if not isinstance(v, list):
        raise CanonError(f"{field}: not a list (F10)")
    out = []
    for j, e in enumerate(v):
        if not isinstance(e, list) or len(e) != 2:
            raise CanonError(f"{field}[{j}]: not a 2-element list (F10)")
        label, qty = e
        if not isinstance(label, str):
            raise CanonError(f"{field}[{j}][0]: label must be a string (F10)")
        if isinstance(qty, bool) or not isinstance(qty, (int, float)):
            raise CanonError(f"{field}[{j}][1]: quantity must be a number (F10)")
        out.append([label, num(qty, f"{field}[{j}][1]")])
    return out


def str_list(v, field):
    if not isinstance(v, list):
        raise CanonError(f"{field}: not a list (F10)")
    out = []
    for j, e in enumerate(v):
        if not isinstance(e, str):
            raise CanonError(f"{field}[{j}]: element must be a string (F10)")
        out.append(e)
    return out


def canonicalise(gate, raw):
    spec = SCHEMAS[gate]

    extra = set(raw) - spec["top_allowed"]
    if extra:
        raise CanonError(f"unexpected top-level field(s) {sorted(extra)} (F10)")
    for k in ["rows"] + list(spec["aggregates"]) + list(spec["top_excluded"]):
        if k not in raw:
            raise CanonError(f"missing top-level field {k!r} (F10)")

    ft = spec["field_types"]
    rows_out, idents, keys = [], [], []
    for i, row in enumerate(raw["rows"]):
        where = f"row[{i}]"
        if not isinstance(row, dict):
            raise CanonError(f"{where}: not an object (F10)")
        expected = set(spec["identity_keys"]) | set(spec["evidence_keys"])
        missing, surplus = expected - set(row), set(row) - expected
        if missing:
            raise CanonError(f"{where}: missing field(s) {sorted(missing)} (F10)")
        if surplus:
            raise CanonError(f"{where}: unexpected field(s) {sorted(surplus)} (F10)")

        ident = identity_of(row, spec["identity_keys"], where)
        out: list = [ident]
        for k in spec["evidence_keys"]:
            v = row[k]
            if k == "top3":
                out.append(pair_list2(v, f"{where}.top3"))
            elif k == "genes":
                out.append(str_list(v, f"{where}.genes"))
            elif k == "purity":
                out.append(num(v, f"{where}.purity"))
            elif k in ("n", "ok"):
                out.append(num(v, f"{where}.{k}"))
            elif k in ft.get("text", ()):
                if not isinstance(v, str):
                    raise CanonError(f"{where}.{k}: must be a string (F10)")
                out.append(v)
            else:
                raise CanonError(f"{where}.{k}: no registered rendering rule (F11 - construction defect)")
        rows_out.append(out)
        idents.append(tuple(ident))
        keys.append(sort_key(ident))

    # Check 1: identity multiplicity is 1. A repeated identity is a data defect; there is no
    # tie-break, because an index defined by the gate's emission order is unknowable in advance.
    seen = {}
    for n, t in enumerate(idents):
        if t in seen:
            raise CanonError(
                f"duplicate identity {t!r} at rows {seen[t]} and {n} (F10 - freeze must stop, "
                f"no index invented)")
        seen[t] = n

    # Check 2: derived sort key is unique. Only reachable once check 1 passes, so a hit here is
    # a genuine separator collision between two DISTINCT identities, not a duplicate.
    kseen = {}
    for n, k in enumerate(keys):
        if k in kseen:
            raise CanonError(
                f"sort-key collision: distinct identities {idents[kseen[k]]!r} and {idents[n]!r} "
                f"both render as {k!r} (F10 - freeze must stop; no index invented)")
        kseen[k] = n

    rows_out.sort(key=lambda r: sort_key(r[0]))

    agg = {}
    for k in spec["aggregates"]:
        v = raw[k]
        if k in ("total", "correct", "n", "acc"):
            agg[k] = num(v, k)
        elif k == "mode":
            if not isinstance(v, str):
                raise CanonError(f"mode: must be a string, got {type(v).__name__} (F10)")
            agg[k] = v
        elif k == "collapse":
            if not isinstance(v, bool):
                raise CanonError(f"collapse: must be a boolean, got {type(v).__name__} (F10)")
            agg[k] = v
        else:  # by_src / by_study / sets
            if not isinstance(v, dict):
                raise CanonError(f"{k}: not an object (F10)")
            sub = {}
            for name, inner in v.items():
                if not isinstance(name, str):
                    raise CanonError(f"{k}: non-string key {name!r} (F10)")
                if not isinstance(inner, dict):
                    raise CanonError(f"{k}[{name!r}]: not an object (F10)")
                sub[name] = {ik: num(iv, f"{k}[{name!r}].{ik}") for ik, iv in inner.items()}
            agg[k] = sub

    return {"schema": spec["schema"], "rows": rows_out, "agg": agg}


def digest(payload):
    import hashlib
    blob = json.dumps(payload, sort_keys=True, ensure_ascii=False,
                      separators=(",", ":"), allow_nan=False)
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
        with open(raw_path) as fh:
            raw = json.load(fh)
        payload = canonicalise(gate, raw)
        sha, blob = digest(payload)
    except CanonError as e:
        print(f"CANON_FAIL {e}", file=sys.stderr)
        return 2
    except ValueError as e:
        print(f"CANON_FAIL raw is not valid JSON or contains NaN/Infinity: {e}", file=sys.stderr)
        return 2
    if out_path:
        with open(out_path, "w") as fh:
            fh.write(blob)
    if verbose:
        print(f"gate={gate} schema={payload['schema']} rows={len(payload['rows'])} bytes={len(blob)}")
    print(sha)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))