#!/usr/bin/env python3
"""Synthetic verification of §6.1.2 as executable rules — no gate, no scoring, no run.

Two jobs:
  A. the eight registered evidence states the reviewer asked to be checked one by one;
  B. the properties that a table of combinations could not have: totality, single-valued
     primary, VALID_RUN as a result rather than a row, F02 reachability, and refusal of
     incoherent states.

Everything here is preparation-stage: it reads no gate, calls no scoring, and writes nothing
outside its own temporary directory.
"""
import itertools
import sys

sys.path.insert(0, "dist/observer")
import decide as D

fails = []


def ck(name, cond, detail: object = "") -> None:
    if not cond:
        print("FAIL " + name + "  | " + str(detail))
        fails.append(name)
    else:
        print("PASS " + name)


print("=== A. the eight registered evidence states ===")

# 1. output entirely legal, entry module on the wrong side -> F03, INVALID_RUN
r = D.decide(["ENTRY_WRONG_SIDE"])
ck("S1 legal output + wrong-side entry -> F03 INVALID_RUN",
   r["verdict"] == "INVALID_RUN" and r["failures"] == ["F03"] and r["primary"] == "F03", D._fmt(r))
ck("S1 records OTHER_SIDE_OBSERVED as a label, not a counted failure",
   r["labels"].get("OTHER_SIDE_OBSERVED") is True and "F04" not in r["failures"], D._fmt(r))

# 2. P2 missing AND a raw type error -> F10 + F11, ONE primary
r = D.decide(["P2_RECORD_MISSING", "RAW_SCHEMA_OR_DOMAIN_REJECTED"])
ck("S2 P2 missing + raw type error -> {F10,F11}",
   sorted(r["failures"]) == ["F10", "F11"], D._fmt(r))
ck("S2 primary is single-valued (F11, evidence availability precedes content)",
   r["primary"] == "F11", D._fmt(r))
ck("S2 both reason codes kept",
   r["reasons"] == ["CANONICALISATION_REJECTED", "OBSERVATION_MISSING"], D._fmt(r))

# 3. both points missing, but a legal output exists -> F11 only, no invented F10
r = D.decide(["P1_RECORD_MISSING", "P2_RECORD_MISSING"])
ck("S3 both points missing + legal output -> F11 only",
   r["failures"] == ["F11"] and r["verdict"] == "INVALID_RUN", D._fmt(r))
ck("S3 claims are restricted to record availability, not to reaching the point",
   all("was reached" not in c for c in r["strongest_claims"]), r["strongest_claims"])

# 4. both points and output complete, abnormal termination proven -> F10
r = D.decide(["ABNORMAL_TERMINATION_OBSERVED"])
ck("S4 complete records + proven abnormal termination -> F10",
   r["failures"] == ["F10"] and r["verdict"] == "INVALID_RUN", D._fmt(r))
ck("S4 does not add F11 when every required record was verified", "F11" not in r["failures"], D._fmt(r))

# 5. launch refused on an empty environment variable -> F08, downstream not applicable
r = D.decide(["LAUNCH_REFUSED_PREFLIGHT"])
ck("S5 refused launch -> F08 only, INVALID_RUN",
   r["failures"] == ["F08"] and r["verdict"] == "INVALID_RUN", D._fmt(r))
ck("S5 does not manufacture F10/F11 for evidence that had no production opportunity",
   set(r["failures"]) == {"F08"}, D._fmt(r))
try:
    D.decide(["LAUNCH_REFUSED_PREFLIGHT", "P1_RECORD_MISSING"])
    ok, msg = False, "no refusal"
except D.IncoherentState as e:
    ok, msg = "cannot both hold" in str(e), str(e)
ck("S5b refused launch + missing P1 is INCOHERENT, not a verdict", ok, msg)

# 6. scoring exception, output unparseable -> SCORING_EXCEPTION + CANONICALISATION_REJECTED
r = D.decide(["SCORING_EXCEPTION_EVIDENCED", "OUTPUT_ABSENT_OR_UNPARSEABLE"])
ck("S6 both reason codes recorded", r["reasons"] == ["CANONICALISATION_REJECTED", "SCORING_EXCEPTION"],
   D._fmt(r))
ck("S6 ITEM_SET_MISMATCH is absent (no item set was compared)",
   "ITEM_SET_MISMATCH" not in r["reasons"], D._fmt(r))
try:
    D.decide(["SCORING_EXCEPTION_EVIDENCED", "OUTPUT_ABSENT_OR_UNPARSEABLE",
              "ITEM_SET_MISMATCH_OBSERVED"])
    ok, msg = False, "no refusal"
except D.IncoherentState as e:
    ok, msg = "cannot both hold" in str(e), str(e)
ck("S6b unparseable output + ITEM_SET_MISMATCH is refused", ok, msg)

# 7. entry path verified outside both scopes with no S1 counterpart -> F03 + NAME_SHADOWING
r = D.decide(["ENTRY_OUTSIDE_BOTH_SCOPES"])
ck("S7 verified outside-both entry -> F03", r["failures"] == ["F03"], D._fmt(r))
ck("S7 carries NAME_SHADOWING as a counted label", r["labels"].get("NAME_SHADOWING") is True, D._fmt(r))
ck("S7 does not claim OTHER_SIDE_OBSERVED (it resolved outside, not to the other side)",
   "OTHER_SIDE_OBSERVED" not in r["labels"], D._fmt(r))
ck("S7 is not reported as F05: a verified location is not an unobtainable identity",
   "F05" not in r["failures"], D._fmt(r))

# 8. copy violates the registered diff, other evidence normal -> F02, INVALID_RUN
r = D.decide(["COPY_DIFF_ANNEX_A"])
ck("S8 copy violates annex A -> F02 INVALID_RUN",
   r["failures"] == ["F02"] and r["verdict"] == "INVALID_RUN", D._fmt(r))

print("=== B. properties a table of combinations could not establish ===")

# B1 every Stage I code is reachable, F02 included
reach = set()
for name in D.FACTS:
    try:
        reach.add(D.decide([name])["failures"][0])
    except D.IncoherentState:
        pass
for code in ["F01", "F02", "F03", "F04", "F05", "F08", "F10", "F11", "F12"]:
    ck(f"B1 {code} is reachable from at least one registered fact", code in reach, sorted(reach))

# B2 VALID_RUN requires an empty failure set — no single fact can yield it
ck("B2 no registered fact yields VALID_RUN",
   all(D.decide([n])["verdict"] != "VALID_RUN" for n in D.FACTS))
ck("B2b empty fact set with all required evidence verified -> VALID_RUN",
   D.decide([])["verdict"] == "VALID_RUN", D._fmt(D.decide([])))
ck("B2c empty fact set WITHOUT all required evidence -> not VALID_RUN",
   D.decide([], verified=("P1", "P2"))["verdict"] == "INVALID_RUN")

# B3 the total order is total over every code that can be primary, and consistent
codes = {v[0] for v in D.FACTS.values()}
ck("B3 total order covers every code that can fire", codes <= set(D.TOTAL_ORDER),
   sorted(codes - set(D.TOTAL_ORDER)))
ck("B3b no duplicate in the total order", len(D.TOTAL_ORDER) == len(set(D.TOTAL_ORDER)))

# B4 exhaustive over a representative 10-fact power set: exactly one primary every time,
#    and the primary is the minimum of the failure set under the registered order.
rep = ["ENTRY_WRONG_SIDE", "NONENTRY_WRONG_SIDE", "P1_RECORD_MISSING", "P2_RECORD_MISSING",
       "OUTPUT_ABSENT_OR_UNPARSEABLE", "RAW_SCHEMA_OR_DOMAIN_REJECTED", "S1_MEMBER_ADDED",
       "COPY_DIFF_ANNEX_A", "EXIT_RECORD_MISSING", "SCORING_EXCEPTION_EVIDENCED"]
bad, n_ok = [], 0
for k in range(len(rep) + 1):
    for combo in itertools.combinations(rep, k):
        try:
            r = D.decide(list(combo))
        except D.IncoherentState:
            continue
        n_ok += 1
        if r["verdict"] == "VALID_RUN":
            # correct by construction: VALID_RUN is the empty failure set and has no primary
            if r["primary"] is not None:
                bad.append((combo, "VALID_RUN with a primary"))
            continue
        if r["primary"] is None:
            bad.append((combo, "no primary"))
            continue
        if r["primary"] != min(r["failures"], key=D.TOTAL_ORDER.index):
            bad.append((combo, "primary not the order minimum"))
ck(f"B4 all {n_ok} coherent subsets of a 10-fact set give exactly one, order-consistent primary",
   not bad, bad[:3])

# B5 the two examples the document already committed to keep their primary
r = D.decide(["P1_RECORD_MISSING", "P2_RECORD_MISSING", "OUTPUT_ABSENT_OR_UNPARSEABLE"])
ck("B5 missing both points + no output keeps F11 as primary", r["primary"] == "F11", D._fmt(r))
r = D.decide(["S1_MEMBER_DELETED_RENAMED_OR_CHANGED", "ENTRY_MISMATCH_OTHER"])
ck("B5b entry hash change keeps F01 as primary", r["primary"] == "F01", D._fmt(r))

# B6 primary reason is never empty: dedicated code if registered, else the F number
bad = []
for name in D.FACTS:
    try:
        r = D.decide([name])
    except D.IncoherentState:
        continue
    if r["verdict"] == "VALID_RUN":
        continue          # no primary by definition; asserted in B4
    if not r["primary_reason"]:
        bad.append((name, "empty primary reason"))
ck("B6 every reachable state has a non-empty primary reason", not bad, bad[:3])

# B7 subsumption records the general fact without counting it as a second failure
r = D.decide(["ENTRY_WRONG_SIDE", "NONENTRY_WRONG_SIDE"])
ck("B7 entry precedence: F03 only, non-entry fact kept but not counted",
   r["failures"] == ["F03"] and r["not_counted"] == ["NONENTRY_WRONG_SIDE"], D._fmt(r))
ck("B7b the dropped fact's label survives as not-counted",
   r["labels"].get("OTHER_SIDE_OBSERVED") is False, D._fmt(r))

# B8 incoherence is refused, never answered
refused = 0
for a, b in D.INCOHERENT:
    try:
        D.decide([a, b])
    except D.IncoherentState:
        refused += 1
ck(f"B8 all {len(D.INCOHERENT)} registered incoherent pairs are refused", refused == len(D.INCOHERENT),
   refused)
try:
    D.decide(["NOT_A_REGISTERED_FACT"])
    ok = False
except D.IncoherentState:
    ok = True
ck("B8b an unregistered fact is refused rather than ignored", ok)

print("---")
if fails:
    print(f"{len(fails)} FAILED: {fails}")
    sys.exit(1)
print("ALL DECISION-TABLE SYNTHETIC TESTS PASSED")

print("=== D. raw rejection (F10) and tool-construction defect (F11) are not merged ===")
r = D.decide(["UNREGISTERED_FIELD_FROM_CONSTRUCTION"])
ck("D1 a construction defect that emits an unregistered field is F11, not F10",
   r["failures"] == ["F11"] and "F10" not in r["failures"], D._fmt(r))
r = D.decide(["NO_RENDERING_RULE"])
ck("D2 raw passed but no rendering rule exists -> F11, not F10",
   r["failures"] == ["F11"], D._fmt(r))
r = D.decide(["RAW_SCHEMA_OR_DOMAIN_REJECTED", "UNREGISTERED_FIELD_FROM_CONSTRUCTION"])
ck("D3 raw rejection and a construction defect coexist as {F10,F11} with one primary",
   set(r["failures"]) == {"F10", "F11"} and r["primary"] == "F11", D._fmt(r))
ck("D4 the two facts are distinguishable in the record, not collapsed",
   "CANONICALISATION_REJECTED" in r["reasons"] and "F11" in r["reasons"], D._fmt(r))
ck("D5 every F11 fact reaches F11 and none of them reaches F10",
   all(D.decide([n])["failures"] == ["F11"]
       for n in D.FACTS if D.FACTS[n][0] == "F11"))

print("=== C. the same checks applied to the v3.5 arrangement, which must fail ===")
# v3.5 §6.1.2 was a table of COMBINATIONS. This is that table, transcribed as row predicates, so
# that the defect it carried can be demonstrated instead of argued. Only the two rows that matter
# for the falsification are reproduced, plus a note that no row produced F02.
def v35_rows(state):
    """Return (primary, verdict) for every v3.5 row that matches."""
    hits = []
    if (state.get("p1") and state.get("p2") and state.get("output_parses")
            and state.get("values_legal") and state.get("item_set_ok")):
        hits.append(("—", "VALID_RUN"))                      # v3.5 row 1, a positive match
    if state.get("entry_wrong_side"):
        hits.append(("F03", "INVALID_RUN"))                  # v3.5 row 10
    return hits


st = dict(p1=True, p2=True, output_parses=True, values_legal=True, item_set_ok=True,
          entry_wrong_side=True)
hits = v35_rows(st)
ck("C1 v3.5's table gives TWO verdicts for one evidence state (the reviewer's falsification)",
   len({v for _, v in hits}) > 1, hits)
ck("C2 the new procedure gives exactly one for the same state",
   len({D.decide(["ENTRY_WRONG_SIDE"])["verdict"]}) == 1, D._fmt(D.decide(["ENTRY_WRONG_SIDE"])))

v35_codes = {"—", "F11", "F10", "F04", "F03", "F05", "F01", "F08", "F12"}
ck("C3 v3.5's table cannot produce F02, a registered Stage I hard failure", "F02" not in v35_codes)
ck("C4 the new procedure produces F02", D.decide(["COPY_DIFF_ANNEX_A"])["failures"] == ["F02"])

# C5: v3.5 had no registered rule for independent coexistence, so a second primary had to be
# invented by whoever read it; the new procedure does not need one.
ck("C5 v3.5's table has no coexistence rule: a state with two independent failures is not a row",
   v35_rows(dict(p1=True, p2=False, output_parses=True, item_set_ok=True, values_legal=False)) == [],
   v35_rows(dict(p1=True, p2=False, output_parses=True, item_set_ok=True, values_legal=False)))
ck("C5b the new procedure answers that state with one primary and both failures",
   set(D.decide(["P2_RECORD_MISSING", "RAW_SCHEMA_OR_DOMAIN_REJECTED"])["failures"]) == {"F10", "F11"},
   D._fmt(D.decide(["P2_RECORD_MISSING", "RAW_SCHEMA_OR_DOMAIN_REJECTED"])))

print("---")
if fails:
    print(f"{len(fails)} FAILED: {fails}")
    sys.exit(1)
print("ALL DECISION-TABLE SYNTHETIC TESTS PASSED (including the v3.5 comparison)")
