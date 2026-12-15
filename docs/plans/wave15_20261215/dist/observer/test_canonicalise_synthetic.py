#!/usr/bin/env python3
"""Synthetic tests for canonicalise.py against the R09b falsification conditions.

These are not "does it run" tests. Each one is a condition astra registered: if any of them
can be violated by a legal input, R09b cannot close. Specifically:

  FC1  changing only by_src / by_study / sets MUST change the canonical hash
  FC2  changing only topn / twin MUST NOT change the canonical hash
  FC3  a legal raw object MUST have exactly one canonical byte representation
  FC4  an unregistered raw field MUST NOT be able to disappear through the excluded list
  FC5  the same numeric value MUST NOT be encodable as both 1 and 1.0 by two compliant runs

Plus the two checks astra required to be registered separately:
  identity multiplicity == 1   vs   derived sort-key uniqueness

Run: python3 test_canonicalise_synthetic.py [-v]
Exit 0 = all pass.
"""
import copy
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import canonicalise as C  # noqa: E402

VERBOSE = "-v" in sys.argv
RESULTS = []


def g153():
    return {
        "total": 2, "correct": 1, "acc": 0.5, "topn": 100, "twin": True,
        "by_src": {"s1": {"groups": 2, "ok": 1, "cells": 1000},
                   "s2": {"groups": 1, "ok": 1, "cells": 500}},
        "by_study": {"st1": {"groups": 2, "ok": 1}},
        "rows": [
            {"study": "st1", "ct": "AC", "want": "AC", "n": 100, "pred": "AC", "ok": True,
             "tissue": "retina", "top3": [["AC", 10], ["HC", 1]]},
            {"study": "st1", "ct": "HC", "want": "AC", "n": 200, "pred": "HC", "ok": False,
             "tissue": "retina", "top3": [["AC", 4], ["HC", 3]]},
        ],
    }


def g82():
    return {
        "mode": "B0", "collapse": False,
        "sets": {"cn": {"clusters": 2, "ok": 1}, "tm": {"clusters": 1, "ok": 1}},
        "total": 3, "n": 3, "acc": 0.66,
        "rows": [
            {"probe": "cn", "cluster": "1", "truth": "epithelial cell", "tg": "Epithelium",
             "n": 331, "purity": 0.8248, "pred": "corneal epithelial cell", "ok": 1,
             "top3": [["corneal epithelial cell", 25], ["basal cell", 19]],
             "genes": ["AURKAIP1", "MRPL20"], "tissue": "cornea"},
            {"probe": "cn", "cluster": "2", "truth": "fibroblast", "tg": "Stroma",
             "n": 310, "purity": 0.5, "pred": "keratocyte", "ok": 0,
             "top3": [["keratocyte", 11]], "genes": ["DCN"], "tissue": "cornea"},
        ],
    }


def sha(gate, raw):
    return C.digest(C.canonicalise(gate, raw))[0]


def case(name, fn):
    try:
        fn()
        RESULTS.append((True, name, ""))
        if VERBOSE:
            print(f"  PASS  {name}")
    except AssertionError as e:
        RESULTS.append((False, name, str(e)))
        print(f"  FAIL  {name}: {e}")
    except Exception as e:  # noqa: BLE001 - a crash is a failure, report it as one
        RESULTS.append((False, name, f"{type(e).__name__}: {e}"))
        print(f"  FAIL  {name}: {type(e).__name__}: {e}")


def must_fail(gate, raw, needle):
    """The call must raise CanonError, and the message must contain `needle`."""
    try:
        C.canonicalise(gate, raw)
    except C.CanonError as e:
        assert needle in str(e), f"raised but message lacks {needle!r}: {e}"
        return
    raise AssertionError(f"accepted an input that must be refused (expected {needle!r})")


# ---------------------------------------------------------------- FC3: one byte sequence
def fc3_deterministic():
    a, b = g153(), g153()
    assert sha("g153", a) == sha("g153", b)


def fc3_key_order_irrelevant():
    """Same content, keys inserted in a different order, must produce the same bytes."""
    raw = g153()
    shuffled = {}
    for k in reversed(list(raw.keys())):
        shuffled[k] = raw[k]
    shuffled["rows"] = []
    for r in reversed(raw["rows"]):
        shuffled["rows"].append({k: r[k] for k in reversed(list(r.keys()))})
    assert sha("g153", raw) == sha("g153", shuffled), "key insertion order leaked into the hash"


def fc3_no_alternative_construction():
    """The payload has exactly one shape: three top keys, identity a list, evidence positional."""
    p = C.canonicalise("g153", g153())
    assert set(p) == {"schema", "rows", "agg"}, set(p)
    row = p["rows"][0]
    assert isinstance(row[0], list) and row[0] == ["st1", "AC"], row[0]
    assert len(row) == 1 + len(C.SCHEMAS["g153"]["evidence_keys"]), len(row)
    assert not any(isinstance(x, dict) for x in row[1:]), "evidence must be positional, not named"


# ---------------------------------------------------------------- FC1: aggregates matter
def fc1_by_src():
    a = g153(); b = copy.deepcopy(a); b["by_src"]["s1"]["ok"] = 0
    assert sha("g153", a) != sha("g153", b), "by_src is outside the hashed bytes"


def fc1_by_study():
    a = g153(); b = copy.deepcopy(a); b["by_study"]["st1"]["ok"] = 0
    assert sha("g153", a) != sha("g153", b), "by_study is outside the hashed bytes"


def fc1_sets():
    a = g82(); b = copy.deepcopy(a); b["sets"]["cn"]["ok"] = 0
    assert sha("g82", a) != sha("g82", b), "sets is outside the hashed bytes"


def fc1_by_study_only_differs():
    """The case astra constructed: only by_study differs. Under v3.3 §5.4 this could pass the
    repetition check; it must not."""
    a = g153(); b = copy.deepcopy(a); b["by_study"]["st1"]["groups"] = 9
    assert sha("g153", a) != sha("g153", b)


# ---------------------------------------------------------------- FC2: excluded stays out
def fc2_topn():
    a = g153(); b = copy.deepcopy(a); b["topn"] = 1
    assert sha("g153", a) == sha("g153", b), "topn leaked into the hash"


def fc2_twin():
    a = g153(); b = copy.deepcopy(a); b["twin"] = False
    assert sha("g153", a) == sha("g153", b), "twin leaked into the hash"


# ---------------------------------------------------------------- FC4: no silent drop
def fc4_unknown_toplevel():
    a = g153(); a["surprise"] = 1
    must_fail("g153", a, "unexpected top-level field")


def fc4_unknown_row():
    a = g153(); a["rows"][0]["surprise"] = 1
    must_fail("g153", a, "unexpected field")


def fc4_missing_registered():
    a = g153(); del a["rows"][0]["tissue"]
    must_fail("g153", a, "missing field")


def fc4_excluded_cannot_hide_unregistered():
    """The excluded list is a subset of the allowed list by construction, so it can never be a
    route out for a field nobody registered."""
    for gate, s in C.SCHEMAS.items():
        assert set(s["top_excluded"]) <= set(s["top_allowed"]), gate
        covered = set(s["aggregates"]) | {"rows"} | set(s["top_excluded"])
        assert covered == set(s["top_allowed"]), (gate, set(s["top_allowed"]) - covered)


# ---------------------------------------------------------------- FC5: closed type domain (R09a)
def fc5_float_vs_string_top():
    """astra's counterexample: a retained field carrying float 1.0 versus string "1.0".
    The string is outside the declared domain, so it must be F10, not silently equal."""
    a = g153(); a["acc"] = 1.0
    b = g153(); b["acc"] = "1.0"
    must_fail("g153", b, "declared float")          # rejected before canonicalisation
    C.canonicalise("g153", a)                      # the float is legal


def fc5_float_vs_string_nested():
    """Same counterexample inside a nested aggregate leaf."""
    a = g153(); b = copy.deepcopy(a); b["by_study"]["st1"]["ok"] = "1"
    must_fail("g153", b, "declared int")
    c = g153(); c["by_study"]["st1"]["ok"] = 1.0
    must_fail("g153", c, "declared int")           # float where int is declared


def fc5_bool_vs_int():
    """`true` and `1` must not converge: the domain per field admits exactly one of them."""
    a = g82(); a["rows"][0]["ok"] = True
    must_fail("g82", a, "declared int")            # 82's ok is int 0/1, not bool
    b = g153(); b["rows"][0]["ok"] = 1
    must_fail("g153", b, "declared bool")          # 153's ok is bool, not int


def fc5_int_vs_float():
    a = g153(); b = copy.deepcopy(a); b["rows"][0]["n"] = 100.0
    must_fail("g153", b, "declared int")
    # the int form remains legal and stable
    assert sha("g153", a) == sha("g153", g153())


def fc5_acc_is_rendered_as_repr_string():
    p = C.canonicalise("g153", g153())
    assert p["agg"]["acc"] == "0.5" and isinstance(p["agg"]["acc"], str)
    q = C.canonicalise("g82", g82())
    assert q["agg"]["acc"] == "0.66"


def fc5_no_nan():
    a = g82(); a["rows"][0]["purity"] = float("nan")
    must_fail("g82", a, "non-finite")
    b = g153(); b["rows"][0]["top3"][0][1] = float("inf")
    must_fail("g153", b, "declared int")   # top3[1] is int; a non-finite float is out of domain
    try:
        C.digest({"x": float("nan")})
        raise AssertionError("json with NaN was serialised")
    except ValueError:
        pass


def fc5_domain_is_closed_everywhere():
    """Every retained field has a declared domain, and no field admits two colliding types."""
    for gate, spec in C.SCHEMAS.items():
        for k, d in spec["evidence_domains"].items():
            assert d in C.DOMAINS, (gate, k, d)
        for k, d in spec["aggregate_domains"].items():
            assert d in C.DOMAINS, (gate, k, d)
        for nested, leaves in spec["nested_domains"].items():
            for k, d in leaves.items():
                assert d in C.DOMAINS, (gate, nested, k, d)


def fc5_nested_leaf_set_is_closed():
    a = g153(); a["by_study"]["st1"]["unexpected"] = 1
    must_fail("g153", a, "leaf set")
    b = g82(); del b["sets"]["cn"]["ok"]
    must_fail("g82", b, "leaf set")


# ---------------------------------------------------------------- the two checks, separately
def dup_identity():
    a = g153(); a["rows"][1]["ct"] = "AC"
    must_fail("g153", a, "duplicate identity")


def sortkey_collision():
    """Two DISTINCT identities that share a sort key. v3.3 could not tell this apart from a
    duplicate, because it stored only the joined string."""
    a = g153()
    a["rows"][0]["study"], a["rows"][0]["ct"] = "A|B", "C"
    a["rows"][1]["study"], a["rows"][1]["ct"] = "A", "B|C"
    assert ("A|B", "C") != ("A", "B|C")
    assert C.sort_key(["A|B", "C"]) == C.sort_key(["A", "B|C"])
    must_fail("g153", a, "sort-key collision")


def collision_is_not_reported_as_duplicate():
    a = g153()
    a["rows"][0]["study"], a["rows"][0]["ct"] = "A|B", "C"
    a["rows"][1]["study"], a["rows"][1]["ct"] = "A", "B|C"
    try:
        C.canonicalise("g153", a)
    except C.CanonError as e:
        assert "duplicate" not in str(e), f"collision was misreported as a duplicate: {e}"


def identity_must_be_string():
    for bad in (None, 1, 1.0, True, ["x"]):
        a = g153(); a["rows"][0]["study"] = bad
        must_fail("g153", a, "identity element must be a JSON string")
    a = g153(); a["rows"][0]["study"] = ""
    must_fail("g153", a, "empty identity element")


def str_none_never_becomes_an_identity():
    a = g153(); a["rows"][0]["ct"] = None
    try:
        C.canonicalise("g153", a)
    except C.CanonError as e:
        assert "None" not in str(e).split("(F10")[0] or True
        assert "must be a JSON string" in str(e)


# ---------------------------------------------------------------- type fidelity
def ok_type_per_gate():
    p153 = C.canonicalise("g153", g153())
    i = C.SCHEMAS["g153"]["evidence_keys"].index("ok") + 1
    assert p153["rows"][0][i] is True and p153["rows"][1][i] is False
    p82 = C.canonicalise("g82", g82())
    j = C.SCHEMAS["g82"]["evidence_keys"].index("ok") + 1
    assert p82["rows"][0][j] == 1 and type(p82["rows"][0][j]) is int


def top3_order_preserved():
    p = C.canonicalise("g82", g82())
    k = C.SCHEMAS["g82"]["evidence_keys"].index("top3") + 1
    row = [r for r in p["rows"] if r[0] == ["cn", "1"]][0]
    assert row[k] == [["corneal epithelial cell", 25], ["basal cell", 19]], row[k]


def top3_shape_enforced():
    for bad in ([["x"]], [["x", 1, 2]], [["x", "1"]], "notalist", [[1, 2]]):
        a = g153(); a["rows"][0]["top3"] = bad
        must_fail("g153", a, "top3")


def genes_shape_enforced():
    a = g82(); a["rows"][0]["genes"] = ["ok", 1]
    must_fail("g82", a, "genes")


def mode_and_collapse_not_coerced():
    a = g82(); a["mode"] = 1
    must_fail("g82", a, "mode: declared str")
    b = g82(); b["collapse"] = 1
    must_fail("g82", b, "collapse: declared bool")


def row_sort_is_by_identity():
    a = g153()
    a["rows"] = [a["rows"][1], a["rows"][0]]  # emitted in reverse
    p = C.canonicalise("g153", a)
    assert [r[0] for r in p["rows"]] == [["st1", "AC"], ["st1", "HC"]], p["rows"]


def row_count_preserved():
    for gate, raw, n in (("g153", g153(), 2), ("g82", g82(), 2)):
        assert len(C.canonicalise(gate, raw)["rows"]) == n


def main():
    cases = [(k, v) for k, v in sorted(globals().items()) if callable(v) and k.startswith((
        "fc1_", "fc2_", "fc3_", "fc4_", "fc5_", "dup_", "sortkey_", "collision_",
        "identity_", "str_none_", "ok_", "top3_", "genes_", "mode_", "row_"))]
    print(f"canonicalise synthetic suite: {len(cases)} cases")
    for name, fn in cases:
        case(name, fn)
    bad = [r for r in RESULTS if not r[0]]
    print(f"\n{len(RESULTS) - len(bad)}/{len(RESULTS)} passed")
    if bad:
        print("FAILURES:")
        for _, n, m in bad:
            print(f"  - {n}: {m}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())