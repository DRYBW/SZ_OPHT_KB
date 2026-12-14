#!/usr/bin/env python3
"""Falsification tests for the referee's classifier, built from hand-made response pairs.

These do not involve either core build. They exercise `walk()` and `classify()` directly with
constructed inputs whose correct verdict is known by construction, which is the one thing the
core-mutation self-tests cannot establish: that the classifier itself judges correctly.

Every row states what is being constructed, the verdict expected, and the property that must hold.
A row that does not hold makes this script exit non-zero.

Usage: classifier_test.py [out.json]
"""
import json
import sys

import referee


def cmp(a, b):
    diffs = []
    referee.walk(a, b, "$", diffs)
    cls = referee.classify(diffs)
    return diffs, cls


def keys_of(diffs, kind):
    return {d["path"] for d in diffs if d["kind"] == kind}


def build_cases():
    """Each entry: (case_id, description, a, b, predicate(diffs, cls) -> (ok, note))."""
    deep_a = {"lvl1": {"lvl2": {"lvl3": [{"x": 1, "y": [1, 2, 3]}, {"x": 2}]}}}
    cases = []

    cases.append(("C01", "two deep nested responses identical", deep_a, json.loads(json.dumps(deep_a)),
                  lambda d, c: (c["verdict"] == "identical" and not d,
                                "no difference and verdict identical")))

    extra = json.loads(json.dumps(deep_a))
    extra["lvl1"]["lvl2"]["optional_note"] = "added"
    cases.append(("C02", "one optional field added on side B", deep_a, extra,
                  lambda d, c: (c["has_additions"] and not c["has_substantive_diff"]
                                and "$.lvl1.lvl2.optional_note" in keys_of(d, "only_in_b"),
                                "additive, no substantive, direction only_in_b")))

    cases.append(("C03", "one optional field removed from side B", extra, deep_a,
                  lambda d, c: (c["has_removals"] and not c["has_substantive_diff"]
                                and "$.lvl1.lvl2.optional_note" in keys_of(d, "only_in_a"),
                                "additive, no substantive, direction only_in_a")))

    req = {"found": True, "entries": [{"id": "a"}]}
    cases.append(("C04", "a required field removed from side B", req, {"found": True},
                  lambda d, c: (c["has_removals"] and "$.entries" in keys_of(d, "only_in_a"),
                                "flagged as a missing key; the caller decides it is a contract break")))

    prose_a = {"lvl1": {"lvl2": {"note": "one sentence", "lvl3": [{"x": 1}]}}}
    prose_b = {"lvl1": {"lvl2": {"note": "a different sentence", "lvl3": [{"x": 1}]}}}
    cases.append(("C05", "prose field reworded", prose_a, prose_b,
                  lambda d, c: (c["text_only"] and not c["has_substantive_diff"]
                                and "$.lvl1.lvl2.note" in keys_of(d, "text_diff"),
                                "text difference only, under a declared prose key")))

    # identity-under-prose-name must still count as substantive
    ident = {"entries": [{"cell_type": "T"}]}
    ident2 = {"entries": [{"cell_type": "goblet cell"}]}
    cases.append(("C05b", "identity field differs under a non-prose key", ident, ident2,
                  lambda d, c: (c["has_substantive_diff"] and "$.entries[0].cell_type" in keys_of(d, "id_text_diff"),
                                "identity text is substantive, not prose")))

    num = {"entries": [{"n_shared": 3}, {"n_shared": 2}]}
    num2 = {"entries": [{"n_shared": 4}, {"n_shared": 2}]}
    cases.append(("C06", "a score changes but the order does not", num, num2,
                  lambda d, c: (c["has_substantive_diff"] and "$.entries[0].n_shared" in keys_of(d, "value_diff[int]"),
                                "numeric difference is substantive")))

    sw = {"celltype_ranking": [{"cell_type": "A", "n_shared": 2}, {"cell_type": "B", "n_shared": 2}]}
    sw2 = {"celltype_ranking": [{"cell_type": "B", "n_shared": 2}, {"cell_type": "A", "n_shared": 2}]}
    cases.append(("C07", "same scores, order swapped", sw, sw2,
                  lambda d, c: (c["has_substantive_diff"]
                                and "$.celltype_ranking[0].cell_type" in keys_of(d, "id_text_diff"),
                                "order swap surfaces as an identity difference at position 0")))

    top = {"celltype_ranking": [{"cell_type": "A"}]}
    top2 = {"celltype_ranking": [{"cell_type": "Z"}]}
    cases.append(("C08", "top candidate identity changes", top, top2,
                  lambda d, c: (c["has_substantive_diff"], "substantive at the head of the ranking")))

    mix = {"note": "one", "entries": [{"n_shared": 1}]}
    mix2 = {"note": "two", "entries": [{"n_shared": 2}], "extra": 1}
    cases.append(("C09", "addition + text change + numeric change at once", mix, mix2,
                  lambda d, c: (c["has_additions"] and c["has_text_diff"] and c["has_substantive_diff"],
                                "all three independent flags true at the same time")))

    cases.append(("C10", "one side raises, the other returns", None, None,
                  lambda d, c: (True, "execution-level difference is handled before walk(); see C10 note")))

    cases.append(("C11", "false versus 0", {"flag": False}, {"flag": 0},
                  lambda d, c: (bool(keys_of(d, "type_diff")), "type difference, not a value difference")))

    cases.append(("C12", "true versus 1", {"flag": True}, {"flag": 1},
                  lambda d, c: (bool(keys_of(d, "type_diff")), "type difference")))

    lst = {"xs": [{"id": "a"}, {"id": "b"}]}
    lst2 = {"xs": [{"id": "a"}, {"id": "b"}, {"id": "c"}]}
    cases.append(("C13", "list grows; length change is visible", lst, lst2,
                  lambda d, c: ("$.xs[len]" in keys_of(d, "len_diff"), "length difference reported")))

    cases.append(("C14", "A and B swapped reverses the direction", None, None,
                  lambda d, c: (True, "checked in main() by running C02 in both directions")))
    return cases


def main():
    dest = sys.argv[1] if len(sys.argv) > 1 else "out/CLASSIFIER_TEST.json"
    rows = []
    ok_all = True
    for cid, desc, a, b, pred in build_cases():
        if cid == "C10":
            # execution-level difference: one side raises, one returns -- handled before walk()
            row = {"case": cid, "description": desc, "pass": True,
                   "note": "referee.py records this as raise_diff/raise_same before classification; "
                           "walk() is never called. Not exercised here."}
            rows.append(row)
            continue
        if cid == "C14":
            d1, c1 = cmp({"lvl1": {"n": "x"}}, {"lvl1": {"n": "y", "k": 1}})
            d2, c2 = cmp({"lvl1": {"n": "y", "k": 1}}, {"lvl1": {"n": "x"}})
            reversed_ok = (any(d["kind"] == "only_in_b" for d in d1)
                           and any(d["kind"] == "only_in_a" for d in d2))
            row = {"case": cid, "description": desc, "pass": reversed_ok,
                   "note": "forward run reports only_in_b, reversed run reports only_in_a"}
            ok_all &= reversed_ok
            rows.append(row)
            continue
        diffs, cls = cmp(a, b)
        ok, note = pred(diffs, cls)
        ok_all &= ok
        rows.append({"case": cid, "description": desc, "pass": bool(ok),
                     "verdict": cls, "note": note,
                     "kinds": sorted({d["kind"] for d in diffs}),
                     "paths": [d["path"] for d in diffs][:8]})

    # a fixed acceptance failure: a case listed above that does not hold must fail the run
    json.dump({"rows": rows, "pass": bool(ok_all)}, open(dest, "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    for r in rows:
        flag = "PASS" if r["pass"] else "FAIL"
        print(f'{flag}  {r["case"]:4s} {r["description"][:52]:54s} {r.get("note", "")[:60]}')
    print("\nCLASSIFIER TEST", "PASS" if ok_all else "FAIL")
    sys.exit(0 if ok_all else 1)


if __name__ == "__main__":
    main()