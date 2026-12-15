#!/usr/bin/env python3
"""Canonicalise a gate's raw JSON output into the frozen scoring payload.

Implements PREREG_WAVE15A_v3_8.md §9.1, which is the ONLY normative definition of the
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
* Retained floating-point values are defined as the finite IEEE 754 binary64 value produced by
  the registered decoder, and canonicalisation compares those representations WITHOUT tolerance.
  Two distinct JSON numeric spellings that decode to the same binary64 value are therefore
  equivalent: `0.5` and `0.50000000000000001` both decode to the same float and render "0.5",
  while `0.5000000000000001` decodes to a different float and renders differently. Signed zero
  is NOT collapsed: Python repr keeps `-0.0` and `0.0` as distinct renderings, and this is the
  registered behaviour rather than an accident. Non-finite decoded values (including a literal
  such as 1e400 that overflows to inf) are F10 and never enter the payload.
* Raw JSON objects may not repeat a member name. `json`'s default decoder silently keeps the
  last occurrence, which would let a value be overwritten BEFORE the whitelist check ever sees
  it; a repeated member is therefore F10 at parse time.
* The raw numeric literals `NaN`, `Infinity` and `-Infinity` are refused at parse time. They are
  not JSON, and accepting them would create values no canonical form could represent.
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
        # Closed raw type domain per retained field (R09a Option A). A value whose JSON type is
        # not the one declared here is F10 BEFORE canonicalisation: that is what makes a float
        # and a string with the same letters unable to collide in the payload.
        "evidence_domains": {"want": "str", "n": "int", "pred": "str", "ok": "bool",
                             "top3": "list2[int]", "tissue": "str"},
        "aggregate_domains": {"total": "int", "correct": "int", "acc": "float"},
        "nested_domains": {"by_src": {"groups": "int", "ok": "int", "cells": "int"},
                           "by_study": {"groups": "int", "ok": "int"}},
    },
    "g82": {
        "schema": "g82.v2",
        "identity_keys": ["probe", "cluster"],
        "evidence_keys": ["truth", "tg", "n", "purity", "pred", "ok", "top3", "genes", "tissue"],
        "top_allowed": {"mode", "collapse", "sets", "total", "n", "acc", "rows"},
        "top_excluded": set(),
        "aggregates": ["mode", "collapse", "total", "n", "acc", "sets"],
        "evidence_domains": {"truth": "str", "tg": "str", "n": "int", "purity": "float",
                             "pred": "str", "ok": "int", "top3": "list2[int]",
                             "genes": "list[str]", "tissue": "str"},
        "aggregate_domains": {"mode": "str", "collapse": "bool", "total": "int", "n": "int",
                              "acc": "float"},
        "nested_domains": {"sets": {"clusters": "int", "ok": "int"}},
    },
}


class CanonError(Exception):
    pass


def _strict_object(pairs):
    """Object hook that refuses a repeated member name (F10).

    The default decoder keeps the last occurrence. That would let a value be replaced before the
    whitelist ever examines it, so two raw files differing only in member order or repetition
    could canonicalise identically while one of them contained a value the schema never saw.
    """
    seen = set()
    for k, _ in pairs:
        if k in seen:
            raise CanonError(
                f"duplicate object member {k!r} in raw JSON (F10 - last-wins decoding is refused)")
        seen.add(k)
    return dict(pairs)


def _reject_constant(name):
    """NaN/Infinity/-Infinity are not JSON; refusing them keeps every decoded value renderable."""
    raise CanonError(f"non-finite numeric literal {name!r} in raw JSON (F10)")


def load_raw(path):
    """The registered raw decoder. Every path that reads a gate payload goes through this."""
    with open(path) as fh:
        return json.load(fh, object_pairs_hook=_strict_object, parse_constant=_reject_constant)


def _selfcheck_schema():
    """No unregistered field can vanish through the excluded list; no domain can be missing."""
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
        if set(s["evidence_domains"]) != set(s["evidence_keys"]):
            raise AssertionError(
                f"{gate}: every evidence field needs a declared raw type domain; missing "
                f"{set(s['evidence_keys']) - set(s['evidence_domains'])}, "
                f"extra {set(s['evidence_domains']) - set(s['evidence_keys'])}")
        nested = set(s["nested_domains"])
        scalar = aggs - nested
        if set(s["aggregate_domains"]) != scalar:
            raise AssertionError(
                f"{gate}: scalar aggregate domains do not match aggregates minus nested: "
                f"missing {scalar - set(s['aggregate_domains'])}, "
                f"extra {set(s['aggregate_domains']) - scalar}")
        if not nested <= aggs:
            raise AssertionError(f"{gate}: nested domains for non-aggregate fields: {nested - aggs}")


_selfcheck_schema()


DOMAINS = ("int", "bool", "float", "str", "list2[int]", "list[str]")


def render(x, domain, field):
    """Enforce the declared raw JSON type, then render it.

    The raw type domain is CLOSED. A value whose type is not the declared one is F10 before any
    canonicalisation, which is what makes a float and a string that print the same unable to
    collide: `1.0` (float) renders "1.0" and is legal only where float is declared; `"1.0"` (str)
    is legal only where str is declared; there is no field where both are legal.
    """
    if domain not in DOMAINS:
        raise AssertionError(f"unknown domain {domain!r}")  # construction defect, not runtime
    # numpy scalars: convert once, then apply exactly the same rules
    if not isinstance(x, (bool, int, float, str)) and callable(getattr(x, "item", None)):
        x = x.item()

    if domain == "int":
        if isinstance(x, bool) or not isinstance(x, int):
            raise CanonError(f"{field}: declared int, got {type(x).__name__} {x!r} (F10)")
        return x
    if domain == "bool":
        if not isinstance(x, bool):
            raise CanonError(f"{field}: declared bool, got {type(x).__name__} {x!r} (F10)")
        return x
    if domain == "float":
        if isinstance(x, bool) or not isinstance(x, float):
            raise CanonError(f"{field}: declared float, got {type(x).__name__} {x!r} (F10)")
        if math.isnan(x) or math.isinf(x):
            raise CanonError(f"{field}: non-finite value {x!r} (F10)")
        return repr(x)
    if domain == "str":
        if not isinstance(x, str):
            raise CanonError(f"{field}: declared str, got {type(x).__name__} {x!r} (F10)")
        return x
    if domain == "list2[int]":
        if not isinstance(x, list):
            raise CanonError(f"{field}: declared list of [str, int] pairs, got {type(x).__name__} (F10)")
        out = []
        for j, e in enumerate(x):
            if not isinstance(e, list) or len(e) != 2:
                raise CanonError(f"{field}[{j}]: not a 2-element list (F10)")
            label, qty = e
            if not isinstance(label, str):
                raise CanonError(f"{field}[{j}][0]: label must be a string (F10)")
            out.append([label, render(qty, "int", f"{field}[{j}][1]")])
        return out
    if domain == "list[str]":
        if not isinstance(x, list):
            raise CanonError(f"{field}: declared list of str, got {type(x).__name__} (F10)")
        for j, e in enumerate(x):
            if not isinstance(e, str):
                raise CanonError(f"{field}[{j}]: element must be a string (F10)")
        return x
    raise AssertionError(f"unhandled domain {domain!r}")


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
        out.append(v)
    return out


def sort_key(identity):
    return "|".join(identity)


def canonicalise(gate, raw):
    spec = SCHEMAS[gate]

    extra = set(raw) - spec["top_allowed"]
    if extra:
        raise CanonError(f"unexpected top-level field(s) {sorted(extra)} (F10)")
    for k in ["rows"] + list(spec["aggregates"]) + list(spec["top_excluded"]):
        if k not in raw:
            raise CanonError(f"missing top-level field {k!r} (F10)")

    edom = spec["evidence_domains"]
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
            out.append(render(row[k], edom[k], f"{where}.{k}"))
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
    adom = spec["aggregate_domains"]
    ndom = spec["nested_domains"]
    for k in spec["aggregates"]:
        v = raw[k]
        if k in ndom:
            if not isinstance(v, dict):
                raise CanonError(f"{k}: not an object (F10)")
            leaves = ndom[k]
            sub = {}
            for name, inner in v.items():
                if not isinstance(name, str):
                    raise CanonError(f"{k}: non-string key {name!r} (F10)")
                if not isinstance(inner, dict):
                    raise CanonError(f"{k}[{name!r}]: not an object (F10)")
                if set(inner) != set(leaves):
                    raise CanonError(
                        f"{k}[{name!r}]: leaf set {sorted(inner)} != declared {sorted(leaves)} (F10)")
                sub[name] = {ik: render(inner[ik], leaves[ik], f"{k}[{name!r}].{ik}")
                             for ik in leaves}
            agg[k] = sub
        else:
            agg[k] = render(v, adom[k], k)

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
        raw = load_raw(raw_path)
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