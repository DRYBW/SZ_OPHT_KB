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
r = D.decide(["ENV_PRECONDITION_REFUSED"])
ck("S5 refused launch -> F08 only, INVALID_RUN",
   r["failures"] == ["F08"] and r["verdict"] == "INVALID_RUN", D._fmt(r))
ck("S5 does not manufacture F10/F11 for evidence that had no production opportunity",
   set(r["failures"]) == {"F08"}, D._fmt(r))
try:
    D.decide(["ENV_PRECONDITION_REFUSED", "P1_RECORD_MISSING"])
    ok, msg = False, "no refusal"
except D.IncoherentState as e:
    ok, msg = "cannot both hold" in str(e), str(e)
ck("S5b refused launch + missing P1 is INCOHERENT, not a verdict", ok, msg)

# 6. scoring exception, output unparseable -> SCORING_EXCEPTION + CANONICALISATION_REJECTED
r = D.decide(["SCORING_EXCEPTION_EVIDENCED", "OUTPUT_UNPARSEABLE"])
ck("S6 both reason codes recorded", r["reasons"] == ["CANONICALISATION_REJECTED", "SCORING_EXCEPTION"],
   D._fmt(r))
ck("S6 ITEM_SET_MISMATCH is absent (no item set was compared)",
   "ITEM_SET_MISMATCH" not in r["reasons"], D._fmt(r))
try:
    D.decide(["SCORING_EXCEPTION_EVIDENCED", "OUTPUT_UNPARSEABLE",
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
r = D.decide(["COPY_DIFFERS_FROM_ARM_IDENTITY"])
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
ck("B2b empty fact set with all required evidence verified AND the gate invocation established -> VALID_RUN",
   D.decide([], gate_invocation_established=True)["verdict"] == "VALID_RUN",
   D._fmt(D.decide([], gate_invocation_established=True)))
ck("B2c empty fact set WITHOUT all required evidence -> not VALID_RUN",
   D.decide([], verified=("P1", "P2"), gate_invocation_established=True)["verdict"] == "INVALID_RUN")
# T38-07 / C38-3: the gate invocation is a necessary lifecycle condition. Baseline complete, normal
# exit, every applicable check done — and the gate was never called. This must not be VALID_RUN, and
# the fact that says so is 33b naming GATE_INVOCATION, not a bare verdict and not 33a.
_r = D.decide([], gate_invocation_established=False)
ck("B2d baseline complete + normal exit + gate never called -> 33b naming GATE_INVOCATION, not VALID_RUN",
   _r["verdict"] == "INVALID_RUN" and _r["failures"] == ["F11"]
   and _r["primary_fact"] == "CHECK_NOT_COMPLETED" and _r["named_check"] == "GATE_INVOCATION",
   D._fmt(_r))
ck("B2e an UNDECLARED gate invocation is fail-closed: no VALID_RUN without a positive statement",
   D.decide([])["verdict"] == "INVALID_RUN", D._fmt(D.decide([])))
ck("B2f a refusal ground keeps its own code and is not turned into GATE_INVOCATION",
   D.decide(["PREFLIGHT_CONTAMINATED"], gate_invocation_established=False)["failures"] == ["F05"],
   D._fmt(D.decide(["PREFLIGHT_CONTAMINATED"], gate_invocation_established=False)))

# B3 the total order is total over every code that can be primary, and consistent
codes = {v[0] for v in D.FACTS.values()}
ck("B3 total order covers every code that can fire", codes <= set(D.TOTAL_ORDER),
   sorted(codes - set(D.TOTAL_ORDER)))
ck("B3b no duplicate in the total order", len(D.TOTAL_ORDER) == len(set(D.TOTAL_ORDER)))

# B4 exhaustive over a representative 10-fact power set: exactly one primary every time,
#    and the primary is the minimum of the failure set under the registered order.
rep = ["ENTRY_WRONG_SIDE", "NONENTRY_WRONG_SIDE", "P1_RECORD_MISSING", "P2_RECORD_MISSING",
       "OUTPUT_UNPARSEABLE", "RAW_SCHEMA_OR_DOMAIN_REJECTED", "S1_MEMBER_ADDED",
       "COPY_DIFFERS_FROM_ARM_IDENTITY", "EXIT_RECORD_MISSING", "SCORING_EXCEPTION_EVIDENCED"]
bad, n_ok = [], 0
for k in range(len(rep) + 1):
    for combo in itertools.combinations(rep, k):
        try:
            r = D.decide(list(combo), gate_invocation_established=True)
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
r = D.decide(["P1_RECORD_MISSING", "P2_RECORD_MISSING", "OUTPUT_UNPARSEABLE"])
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
ck("C4 the new procedure produces F02", D.decide(["COPY_DIFFERS_FROM_ARM_IDENTITY"])["failures"] == ["F02"])

# C5: v3.5 had no registered rule for independent coexistence, so a second primary had to be
# invented by whoever read it; the new procedure does not need one.
ck("C5 v3.5's table has no coexistence rule: a state with two independent failures is not a row",
   v35_rows(dict(p1=True, p2=False, output_parses=True, item_set_ok=True, values_legal=False)) == [],
   v35_rows(dict(p1=True, p2=False, output_parses=True, item_set_ok=True, values_legal=False)))
ck("C5b the new procedure answers that state with one primary and both failures",
   set(D.decide(["P2_RECORD_MISSING", "RAW_SCHEMA_OR_DOMAIN_REJECTED"])["failures"]) == {"F10", "F11"},
   D._fmt(D.decide(["P2_RECORD_MISSING", "RAW_SCHEMA_OR_DOMAIN_REJECTED"])))

print("=== E. the reviewer's T36 states (v3.6 review §11.1) ===")
# Every state below is pure evidence: no gate, no scoring, no knowledge base.
T36 = [
    ("T36-01", ["ENTRY_WRONG_SIDE"], ["F03"], "F03", "F03"),
    ("T36-02", ["NONENTRY_WRONG_SIDE", "INSIDE_S2_NO_FROZEN_IDENTITY"], ["F04", "F05"], "F04",
     "OTHER_SIDE_OBSERVED"),
    ("T36-03", ["GATE_ORIGINAL_OR_CORE_CHANGED"], ["F01"], "F01", "F01"),
    ("T36-04", ["COPY_DIFFERS_FROM_ARM_IDENTITY"], ["F02"], "F02", "F02"),
    ("T36-05", ["COPY_DIFFERS_FROM_ARM_IDENTITY"], ["F02"], "F02", "F02"),
    ("T36-06", ["REQUIRED_FIELD_MISSING_UNCOVERED"], ["F11"], "F11", "F11"),
    ("T36-07", ["GOVERNING_DOC_CHANGED"], ["F12"], "F12", "F12"),
    ("T36-08", ["COPY_DIFFERS_FROM_ARM_IDENTITY"], ["F02"], "F02", "F02"),
    ("T36-09", ["PREFLIGHT_CONTAMINATED"], ["F05"], "F05", "F05"),
    ("T36-10", ["SCORING_EXCEPTION_EVIDENCED", "OUTPUT_UNPARSEABLE"], ["F10"], "F10",
     "CANONICALISATION_REJECTED"),
    ("T36-11", ["P1_RECORD_MISSING", "EXIT_RECORD_MISSING"], ["F11"], "F11", "OBSERVATION_MISSING"),
    ("T36-12", ["NONENTRY_WRONG_SIDE", "NONENTRY_OUTSIDE_BOTH_SCOPES_S3"], ["F04"], "F04",
     "OTHER_SIDE_OBSERVED"),
    ("T36-13", ["NO_RENDERING_RULE"], ["F11"], "F11", "F11"),
]
for ident, facts, fset, prim, preason in T36:
    r = D.decide(facts)
    ck(f"{ident} failure set is {fset}, primary {prim}, reason {preason}",
       r["failures"] == fset and r["primary"] == prim and r["primary_reason"] == preason,
       D._fmt(r))

r = D.decide([], gate_invocation_established=True)
ck("T36-14 an empty failure set with verified evidence is VALID_RUN with NO primary",
   r["verdict"] == "VALID_RUN" and r["primary"] is None and r["primary_reason"] is None,
   D._fmt(r))
ck("T36-14b the same empty set without the required evidence is F11, not a bare verdict",
   D.decide([], verified=(), gate_invocation_established=True)["failures"] == ["F11"])

# T36-07 / T36-08: refusing to launch must not add F08. This is the v3.6 defect, asserted as a
# property: no refusal ground other than the environment precondition may reach F08.
ck("T36-07b an F12 refusal does not add F08",
   "F08" not in D.decide(["GOVERNING_DOC_CHANGED"])["failures"])
ck("T36-08b an F02 refusal does not add F08",
   "F08" not in D.decide(["COPY_DIFFERS_FROM_ARM_IDENTITY"])["failures"])
ck("T36-09b an observer-baseline refusal is F05, not F08",
   D.decide(["PREFLIGHT_CONTAMINATED"])["failures"] == ["F05"])

# T36-16 / T36-17 are Stage II comparisons: they are decided by §9.3, not by this module, so what
# is asserted here is the class boundary they feed. Their payload equality rule is tested with the
# canonicaliser/canonical identity, not with the failure table.
print("=== F. properties the reviewer required of the report, not just of the set ===")
# F1: exactly one primary reason, over all 1023 non-empty coherent subsets of a representative set.
rep = ["P1_RECORD_MISSING", "EXIT_RECORD_MISSING", "OUTPUT_UNPARSEABLE",
       "SCORING_EXCEPTION_EVIDENCED", "RAW_SCHEMA_OR_DOMAIN_REJECTED", "ENTRY_WRONG_SIDE",
       "NONENTRY_WRONG_SIDE", "REQUIRED_FIELD_MISSING_UNCOVERED", "NO_RENDERING_RULE",
       "GATE_ORIGINAL_OR_CORE_CHANGED"]
bad_single, bad_reason, n_nonempty = [], [], 0
for mask in range(1, 1 << len(rep)):
    sel = [rep[i] for i in range(len(rep)) if mask >> i & 1]
    try:
        r = D.decide(sel)
    except D.IncoherentState:
        continue
    n_nonempty += 1
    if r["primary"] is None or len({r["primary_reason"]}) != 1:
        bad_single.append((sel, r["primary"], r["primary_reason"]))
    contributing = [n for n in r["facts"] if D.FACTS[n][0] == r["primary"]]
    want = D.FACTS[min(contributing, key=lambda n: D.FACT_IDS[n])][1] or r["primary"]
    if r["primary_reason"] != want:
        bad_reason.append((sel, r["primary_reason"], want))
ck(f"F1 over all {n_nonempty} non-empty coherent subsets each has exactly one primary and one reason",
   not bad_single, bad_single[:3])
ck("F1b that reason is always the one from the lowest-numbered contributing fact",
   not bad_reason, bad_reason[:3])

# F2: input order must not move anything the report says.
import itertools
bad_perm = []
for sel in (["P1_RECORD_MISSING", "EXIT_RECORD_MISSING"],
            ["SCORING_EXCEPTION_EVIDENCED", "OUTPUT_UNPARSEABLE"],
            ["NONENTRY_WRONG_SIDE", "NONENTRY_OUTSIDE_BOTH_SCOPES_S3"],
            ["P1_RECORD_MISSING", "REQUIRED_FIELD_MISSING_UNCOVERED"]):
    base = D.decide(sel)
    for perm in itertools.permutations(sel):
        r = D.decide(list(perm))
        if (r["failures"], r["primary"], r["primary_reason"], r["reasons"], r["verdict"]) != \
           (base["failures"], base["primary"], base["primary_reason"], base["reasons"],
                base["verdict"]):
            bad_perm.append((sel, perm))
ck("F2 failure set, primary, primary reason, all reasons and verdict are order-invariant",
   not bad_perm, bad_perm[:3])

# F3: the same-F reason ambiguity that v3.6 left open is now a failing assertion.
def v36_primary_reason(facts):
    """v3.6: 'when the primary fact has a dedicated reason code, that code is the primary reason'.
    With several such facts any of them is admissible, so the state has more than one legal answer."""
    r = D.decide(facts)
    return [D.FACTS[n][1] for n in r["facts"]
            if D.FACTS[n][0] == r["primary"] and D.FACTS[n][1]]

amb = v36_primary_reason(["SCORING_EXCEPTION_EVIDENCED", "OUTPUT_UNPARSEABLE"])
ck("F3 v3.6's rule admitted two primary reasons for one state (the reviewer's counterexample)",
   len(amb) > 1, amb)
ck("F3b v3.7 returns exactly one, and keeps the other in all_reasons",
   len({D.decide(['SCORING_EXCEPTION_EVIDENCED', 'OUTPUT_UNPARSEABLE'])['primary_reason']}) == 1
   and "SCORING_EXCEPTION" in D.decide(
       ["SCORING_EXCEPTION_EVIDENCED", "OUTPUT_UNPARSEABLE"])["reasons"],
   D.decide(["SCORING_EXCEPTION_EVIDENCED", "OUTPUT_UNPARSEABLE"]))

print("=== G. the reviewer's T37 states (v3.7 review §9.1) ===")
# T37-01 / T37-02: an independently established F05 must survive an F03 on the same object.
r = D.decide(["ENTRY_WRONG_SIDE", "INSIDE_S2_NO_FROZEN_IDENTITY"])
ck("T37-01 entry on the wrong side, verified, no frozen identity -> {F03,F05}, primary F03",
   r["failures"] == ["F03", "F05"] and r["primary"] == "F03", D._fmt(r))
r = D.decide(["ENTRY_MISMATCH_OTHER", "INSIDE_S2_NO_FROZEN_IDENTITY"])
ck("T37-02 entry proven to be the wrong file inside its own S2, no frozen identity -> "
   "{F03,F05}, primary F03",
   r["failures"] == ["F03", "F05"] and r["primary"] == "F03", D._fmt(r))

# T37-03 / T37-03b: the freeze blocker. All fields present, a required check never ran.
r = D.decide(["CHECK_NOT_COMPLETED"])
ck("T37-03 a required evaluable check never ran -> {F11}, and it is named",
   r["failures"] == ["F11"] and r["primary"] == "F11"
   and r["primary_fact"] == "CHECK_NOT_COMPLETED", D._fmt(r))
r = D.decide(["OUTPUT_UNPARSEABLE"])
ck("T37-03b an unparseable raw makes I4 unevaluable -> {F10} only, no extra F11",
   r["failures"] == ["F10"] and "F11" not in r["failures"], D._fmt(r))
ck("T37-03c a state with every field present but a skipped check cannot be VALID_RUN",
   D.decide(["CHECK_NOT_COMPLETED"])["verdict"] == "INVALID_RUN")

# T37-04 / T37-04b: a gate original is not a generic "frozen input".
r = D.decide(["GATE_ORIGINAL_OR_CORE_CHANGED"])
ck("T37-04 a gate original changing alone -> {F01} with no blanket F08",
   r["failures"] == ["F01"] and "F08" not in r["failures"], D._fmt(r))
r = D.decide(["GATE_ORIGINAL_OR_CORE_CHANGED", "FROZEN_INPUT_CHANGED"])
ck("T37-04b gate original changed AND an independent config mismatch -> {F01,F08}, primary F08",
   set(r["failures"]) == {"F01", "F08"} and r["primary"] == "F08", D._fmt(r))

# T37-05: bytes correct, path wrong.
r = D.decide(["GATE_EXECUTION_PATH_MISMATCH"])
ck("T37-05 A1 executes A0's path with identical bytes -> INVALID_RUN on F08, not F02",
   r["verdict"] == "INVALID_RUN" and r["failures"] == ["F08"] and "F02" not in r["failures"],
   D._fmt(r))

# T38-06b, facts layer. The version WITHOUT an established termination — T38-06a — has an empty fact
# set by construction (that is the whole finding), so it can only be asserted at the evidence layer.
r = D.decide(["CHECK_NOT_COMPLETED", "ABNORMAL_TERMINATION_OBSERVED"])
ck("T38-06b (facts layer) 33b plus an abnormal termination -> {F10,F11}, primary F11",
   set(r["failures"]) == {"F10", "F11"} and r["primary"] == "F11", D._fmt(r))
ck("T38-06b (facts layer) that state must not claim a scoring exception",
   "SCORING_EXCEPTION" not in r["reasons"], r["reasons"])

# T37-07: launch intent registered, child never created.
r = D.decide(["LAUNCH_FAILED_ESTABLISHED"])
ck("T37-07 a confirmed launch failure is F11 and makes no TERMINATION_UNKNOWN claim",
   r["failures"] == ["F11"] and "TERMINATION_UNKNOWN" not in r["reasons"], D._fmt(r))
ck("T37-07b an established launch with no exit record still is TERMINATION_UNKNOWN",
   "TERMINATION_UNKNOWN" in D.decide(["EXIT_RECORD_MISSING"])["reasons"])

# T37-08: F12 plus a real, independent F08 — and the primary this document had misreported.
r = D.decide(["GOVERNING_DOC_CHANGED", "FROZEN_INPUT_CHANGED"])
ck("T37-08 {F12,F08} reports primary F12 (F12 precedes F08 in the registered order)",
   set(r["failures"]) == {"F12", "F08"} and r["primary"] == "F12", D._fmt(r))

# T37-09: facts 15 and 11 describe contradictory locations for one observation.
try:
    D.decide(["INSIDE_S2_NO_FROZEN_IDENTITY", "NONENTRY_OUTSIDE_BOTH_SCOPES_S3"])
    refused = False
except D.IncoherentState:
    refused = True
ck("T37-09 inside-S2 and outside-both-scopes for the same observation is refused, not answered",
   refused)

# =============================================================================================
# T38 (v3.9 / C38-1..C38-4). The reviewer required the two layers to be tested apart, so they are:
#   layer A — evidence -> facts      (infer_facts; what proves the v3.7 gap is closed)
#   layer B — facts -> failure set -> primary -> verdict
# =============================================================================================
print("=== T38 layer A: evidence -> facts ===")

# T38-01 / C38-1: coherence is per observation. Two *different* modules may establish fact 11 and
# fact 15 in one run, and that must be decided rather than refused.
_ev = {
    "obs": {"NONENTRY_OUTSIDE_BOTH_SCOPES_S3": "eyekb_states",
            "INSIDE_S2_NO_FROZEN_IDENTITY": "other_protected_module"},
    "launch": "confirmed", "exit_record": "present", "gate_invocation": "established",
    "baseline": "present", "records": {"P1": "present", "P2": "present"},
    "raw": "present", "checks": {"I4": "PASS"},
}
_f = D.infer_facts(_ev) | {"NONENTRY_OUTSIDE_BOTH_SCOPES_S3", "INSIDE_S2_NO_FROZEN_IDENTITY"}
_r = D.decide(_f, obs=_ev["obs"], gate_invocation_established=True)
ck("T38-01 two different modules establishing facts 11 and 15 -> {F04,F05} primary F04, DECIDED",
   set(_r["failures"]) == {"F04", "F05"} and _r["primary"] == "F04"
   and _r["primary_reason"] == "NAME_SHADOWING" and _r["verdict"] == "INVALID_RUN",
   D._fmt(_r))

# T38-01b: the same observation cannot be both inside an S2 scope and outside both scopes.
for _label, _obs in (("with no observation identifiers", None),
                     ("with an identical identifier", {"ENTRY_OUTSIDE_BOTH_SCOPES": "m",
                                                       "INSIDE_S2_NO_FROZEN_IDENTITY": "m"})):
    try:
        D.decide(["ENTRY_OUTSIDE_BOTH_SCOPES", "INSIDE_S2_NO_FROZEN_IDENTITY"], obs=_obs)
        _refused = False
    except D.IncoherentState:
        _refused = True
    ck(f"T38-01b facts 8 and 15 on one observation are refused ({_label})", _refused)

# T38-02: a freeze-stage sort-key collision stops the freeze. It creates no per-run fact at all —
# in particular it is neither fact 12 (identity replaced) nor fact 13 (same-side set changed).
ck("T38-02 a sort-key collision produces no per-run fact (facts 12/13 are unrelated findings)",
   D.infer_facts({"sort_key_collision": True, "freeze_stopped": True}) == set()
   and "SORT_KEY_COLLISION" not in D.FACTS,
   sorted(D.infer_facts({"sort_key_collision": True, "freeze_stopped": True})))

# T38-03: an illegal identity element is fact 26, and I4 is NOT_APPLICABLE — never 33b, even if the
# record claims the check was not evaluated. This is §6.1.2 boundary 1 applied mechanically.
_ev = {"raw": "present", "identity_elements": "illegal", "checks": {"I4": "NOT_EVALUATED"}}
_f = D.infer_facts(_ev)
_r = D.decide_from_evidence(_ev)
ck("T38-03 illegal identity element -> fact 26 only, no 33b, {F10}",
   _f == {"RAW_SCHEMA_OR_DOMAIN_REJECTED"} and _r["failures"] == ["F10"]
   and _r["primary_reason"] == "CANONICALISATION_REJECTED", D._fmt(_r))

# T38-04: every input hash present and equal, and the comparison itself never performed. The fields
# being present is not evidence that the comparison ran.
_ev = {"launch": "confirmed", "exit_record": "present", "gate_invocation": "established",
       "baseline": "present", "records": {"P1": "present", "P2": "present"},
       "raw": "present", "checks": {"I4": "PASS", "INPUT_INTEGRITY_COMPARISON": "NOT_EVALUATED"}}
_f = D.infer_facts(_ev)
_r = D.decide_from_evidence(_ev)
ck("T38-04 all hashes present and equal but the comparison never ran -> 33b -> {F11}",
   _f == {"CHECK_NOT_COMPLETED"} and _r["failures"] == ["F11"]
   and _r["verdict"] == "INVALID_RUN", D._fmt(_r))

# T38-04b: the check started and was interrupted — same completion state, no dedicated failure fact.
ck("T38-04b a check started and interrupted with prerequisites complete -> 33b -> {F11}",
   D.infer_facts({"checks": {"GATE_PATH_CONFORMANCE": "NOT_EVALUATED"}}) == {"CHECK_NOT_COMPLETED"})

# T38-05 / T38-05b: a NON-identity field is illegal while identities are complete. I4 stays
# applicable, so its completion state decides between {F10} and {F10,F11}.
_ev5 = {"raw": "schema_rejected", "identity_elements": "complete", "checks": {"I4": "NOT_EVALUATED"}}
_r5 = D.decide_from_evidence(_ev5)
ck("T38-05 non-identity field illegal, identities complete, I4 not run -> {F10,F11} primary F11",
   set(_r5["failures"]) == {"F10", "F11"} and _r5["primary"] == "F11", D._fmt(_r5))
_ev5b = {"raw": "schema_rejected", "identity_elements": "complete", "checks": {"I4": "FAIL"}}
_r5b = D.decide_from_evidence(_ev5b)
ck("T38-05b same, and I4 ran and disagreed -> {F10} with ITEM_SET_MISMATCH retained, no 33b",
   _r5b["failures"] == ["F10"] and "ITEM_SET_MISMATCH" in _r5b["reasons"]
   and "CHECK_NOT_COMPLETED" not in _r5b["facts"], D._fmt(_r5b))

# T38-06a / T38-06b: baseline due but absent. Absence alone is F11; F10 requires abnormal termination
# to be established independently.
_r6a = D.decide_from_evidence({"launch": "confirmed", "exit_record": "present",
                               "termination": "normal", "baseline": "absent"})
ck("T38-06a baseline due but absent with a normal exit -> {F11} only, no termination claim",
   _r6a["failures"] == ["F11"] and "TERMINATION_ABNORMAL" not in _r6a["reasons"], D._fmt(_r6a))
_r6b = D.decide_from_evidence({"launch": "confirmed", "exit_record": "present",
                               "termination": "abnormal", "baseline": "absent"})
ck("T38-06b the same plus an established abnormal termination -> {F10,F11} primary F11",
   set(_r6b["failures"]) == {"F10", "F11"} and _r6b["primary"] == "F11", D._fmt(_r6b))

# T38-07 / C38-3: baseline complete, normal exit, gate never called, no refusal ground. The failure
# set used to be empty here and VALID_RUN was reachable for a run that never called the gate.
_ev7 = {"launch": "confirmed", "exit_record": "present", "termination": "normal",
        "baseline": "present", "records": {"P1": "present", "P2": "present"},
        "raw": "present", "checks": {"I4": "PASS"}, "gate_invocation": "not_invoked"}
_r7 = D.decide_from_evidence(_ev7)
ck("T38-07 baseline complete + normal exit + gate never called -> 33b -> {F11}, never VALID_RUN",
   _r7["verdict"] == "INVALID_RUN" and _r7["failures"] == ["F11"]
   and "CHECK_NOT_COMPLETED" in _r7["facts"], D._fmt(_r7))

# T38-08: the gate WAS called and the baseline record is missing. The pair must still be decidable —
# every stage row now records availability rather than asserting presence.
_r8 = D.decide_from_evidence({"launch": "confirmed", "exit_record": "present",
                              "baseline": "absent", "gate_invocation": "established",
                              "records": {"P1": "present", "P2": "present"},
                              "raw": "present", "checks": {"I4": "PASS"}})
ck("T38-08 gate invoked but baseline record absent -> F11, other valid evidence kept, no contamination claim",
   _r8["failures"] == ["F11"] and "PREFLIGHT_CONTAMINATED" not in _r8["facts"], D._fmt(_r8))

# T38-09: a frozen execution tool's verified identity differs from its §11 registration.
_r9 = D.decide_from_evidence({"launch": "confirmed", "exit_record": "present",
                              "gate_invocation": "established", "baseline": "present",
                              "records": {"P1": "present", "P2": "present"},
                              "raw": "present", "checks": {"I4": "PASS"},
                              "tool_identity": "mismatch"})
ck("T38-09 verified tool-identity mismatch -> F08 (not F11), even with identical canonical bytes",
   _r9["failures"] == ["F08"] and _r9["primary"] == "F08", D._fmt(_r9))

print("=== T38 layer B: facts -> verdict, and the VALID_RUN conjunction ===")

# T38-10: only arm B is internally inconsistent. F06/F07 are batch conditions, never per-run facts,
# so no per-run rule can be forced to fire for it.
ck("T38-10 F06/F07 are not per-run facts, so a B-only inconsistency forces neither",
   not ({"F06", "F07"} & {v[0] for v in D.FACTS.values()}))

# The boxed property: VALID_RUN implies the launch was confirmed and the gate invocation established.
# Exercised over every coherent subset of the representative fact set, at both gate states.
_bad = []
_rep2 = ["ENTRY_WRONG_SIDE", "P1_RECORD_MISSING", "OUTPUT_UNPARSEABLE", "EXIT_RECORD_MISSING",
         "RAW_SCHEMA_OR_DOMAIN_REJECTED", "CHECK_NOT_COMPLETED", "PREFLIGHT_CONTAMINATED",
         "TOOL_IDENTITY_MISMATCH"]
for _k in range(len(_rep2) + 1):
    for _combo in itertools.combinations(_rep2, _k):
        for _gate in (True, False, None):
            try:
                _r = D.decide(list(_combo), gate_invocation_established=_gate)
            except D.IncoherentState:
                continue
            if _r["verdict"] == "VALID_RUN" and _gate is not True:
                _bad.append((_combo, _gate))
ck("T38-VALID VALID_RUN => gate_invocation_established, over every coherent subset", not _bad,
   _bad[:3])

# And the same for the evidence layer: no evidence state yields VALID_RUN unless the gate ran.
_bad = []
for _gate in ("established", "not_invoked", None):
    for _raw in ("present", "absent", "unparseable", "schema_rejected"):
        _ev = {"launch": "confirmed", "exit_record": "present", "termination": "normal",
               "baseline": "present", "records": {"P1": "present", "P2": "present"},
               "raw": _raw, "checks": {"I4": "PASS"}, "gate_invocation": _gate}
        try:
            _r = D.decide_from_evidence(_ev)
        except D.IncoherentState:
            continue
        if _r["verdict"] == "VALID_RUN" and _gate != "established":
            _bad.append((_gate, _raw))
ck("T38-VALIDb no evidence state reaches VALID_RUN without an established gate invocation",
   not _bad, _bad)

# A skipped check can never be 'proved' by handing the fact in: the fact must be *derived*.
ck("T38-LAYER the evidence layer derives 33b from a NOT_EVALUATED check without being handed 33b",
   "CHECK_NOT_COMPLETED" in D.infer_facts({"checks": {"I4": "NOT_EVALUATED"}}))

print("=== T39: the six C39 conditions as executable evidence states ===")

_base = {"launch": "confirmed", "exit_record": "present", "termination": "normal",
         "baseline": "present", "records": {"P1": "present", "P2": "present"},
         "raw": "present", "checks": {"I4": "PASS"}, "gate_invocation": "established"}


def _ev(**kw):
    e = {k: (dict(v) if isinstance(v, dict) else v) for k, v in _base.items()}
    e.update({k: (dict(v) if isinstance(v, dict) else v) for k, v in kw.items()})
    return e


# T39-01 (C39-1): the field is present but its value cannot be verified. That is a defect in the
# field, not a comparison that was skipped, so it is 33a and NOT 33b — and it must not be turned into
# fact 20 (which requires the field to be absent) or into F08 (which requires a verified mismatch).
_r = D.decide_from_evidence(_ev(gate_path_passed="unverifiable", path_conformance="not_applicable"))
ck("T39-01 unverifiable path evidence -> facts {33a} only",
   _r["facts"] == ["REQUIRED_FIELD_MISSING_UNCOVERED"], D._fmt(_r) + " " + str(_r["facts"]))
ck("T39-01 F11 only: no fact 20, no 33b, no F08",
   _r["failures"] == ["F11"] and _r["primary"] == "F11", D._fmt(_r))
ck("T39-01 the comparison is NOT_APPLICABLE, so no check is named as skipped",
   _r["incomplete_checks"] == [] and _r["named_check"] is None, _r["incomplete_checks"])

# T39-01b (C39-1): same arm, but the field is complete and verifiable and the conformance comparison
# itself never executed. Now it IS a skipped check, and the finding must name it.
_r = D.decide_from_evidence(_ev(gate_path_passed="present", path_conformance="not_evaluated"))
ck("T39-01b skipped path comparison -> fact 33b",
   _r["facts"] == ["CHECK_NOT_COMPLETED"], _r["facts"])
ck("T39-01b the finding names the check that was skipped",
   _r["named_check"] == "PATH_CONFORMANCE" and _r["incomplete_checks"] == ["PATH_CONFORMANCE"],
   _r["incomplete_checks"])
ck("T39-01b F11, and the field problem is NOT also reported",
   _r["failures"] == ["F11"] and "REQUIRED_FIELD_MISSING_UNCOVERED" not in _r["facts"], D._fmt(_r))

# T39-02 (C39-2): the registered decoder refuses the object because a non-identity member repeats.
# Parse-time rejection means no usable object exists, so I4 has no opportunity to run: fact 26 only.
_r = D.decide_from_evidence(_ev(raw="decoder_rejected"))
ck("T39-02 decoder rejection of a repeated member -> fact 26, F10",
   _r["facts"] == ["RAW_SCHEMA_OR_DOMAIN_REJECTED"] and _r["failures"] == ["F10"]
   and _r["primary_reason"] == "CANONICALISATION_REJECTED", D._fmt(_r))
ck("T39-02 the same rejection adds neither 25b nor 33b",
   "OUTPUT_UNPARSEABLE" not in _r["facts"] and _r["incomplete_checks"] == [], _r["incomplete_checks"])

# T39-02b (C39-2): the repeated member is an identity element. Still fact 26, and specifically no
# fact 27 — no identity set was ever formed, so nothing could be compared.
_r = D.decide_from_evidence(_ev(identity_elements="illegal"))
ck("T39-02b repeated identity member -> fact 26 only, no fact 27",
   _r["facts"] == ["RAW_SCHEMA_OR_DOMAIN_REJECTED"]
   and "ITEM_SET_MISMATCH_OBSERVED" not in _r["facts"], _r["facts"])
ck("T39-02b no 33b: I4 is NOT_APPLICABLE rather than skipped",
   _r["incomplete_checks"] == [], _r["incomplete_checks"])

# T39-03 (C39-3): every pre-call field is correct, the process exited normally, and step 4 simply
# never happened. Presence of the pre-call fields must not establish the invocation.
_r = D.decide_from_evidence(_ev(gate_path_passed="present", path_conformance="pass",
                                gate_invocation="not_invoked"))
ck("T39-03 pre-call fields complete but the call never happened -> fact 33b",
   _r["facts"] == ["CHECK_NOT_COMPLETED"], _r["facts"])
ck("T39-03 the finding names GATE_INVOCATION as the check that did not happen",
   _r["named_check"] == "GATE_INVOCATION", _r["named_check"])
ck("T39-03 F11, never VALID_RUN",
   _r["verdict"] == "INVALID_RUN" and _r["failures"] == ["F11"] and _r["primary"] == "F11",
   D._fmt(_r))

# T39-03c (C39-3): "the record does not establish the call" and "the call did not happen" are
# different statements that share F11. The reported name has to keep them apart.
_r = D.decide_from_evidence(_ev(gate_path_passed="present", path_conformance="pass",
                                gate_invocation="unverifiable"))
ck("T39-03c unverifiable invocation -> 33b named GATE_INVOCATION_VERIFICATION",
   _r["named_check"] == "GATE_INVOCATION_VERIFICATION" and _r["facts"] == ["CHECK_NOT_COMPLETED"],
   _r["named_check"])
ck("T39-03c it is NOT reported as a non-invocation",
   _r["named_check"] != "GATE_INVOCATION", _r["named_check"])

# T39-03b (C39-3): the call was made and raised inside the call. That establishes the invocation, so
# the run must be judged on its own P1/raw/termination facts and must not be filed as an unexplained
# non-invocation.
_r = D.decide_from_evidence(_ev(termination="abnormal", records={"P1": "absent", "P2": "present"},
                                handlers={"P1": "registered", "P2": "registered"},
                                raw="absent", checks={}))
ck("T39-03b in-call exception + P1 absent -> {F10,F11}, primary F11",
   sorted(_r["failures"]) == ["F10", "F11"] and _r["primary"] == "F11", D._fmt(_r))
ck("T39-03b the primary finding is the missing observation, not the invocation",
   _r["primary_fact"] == "P1_RECORD_MISSING"
   and _r["primary_reason"] == "OBSERVATION_MISSING", _r["primary_fact"])
ck("T39-03b nothing is attributed to the invocation once it is established",
   _r["named_check"] is None and _r["incomplete_checks"] == []
   and _r["gate_invocation_established"] is True, _r["incomplete_checks"])

# T39-04 (C39-4): applicability of P2 is (stage, handler registration). Here the handler was already
# registered, so the point existed and its record is genuinely missing: facts 19 AND 33b, unioned.
_r = D.decide_from_evidence(_ev(gate_invocation="not_invoked", path_conformance="pass",
                                records={"P1": "present", "P2": "absent"},
                                handlers={"P2": "registered"}))
ck("T39-04 registered P2 handler + absent record -> facts {19,33b}",
   _r["facts"] == ["CHECK_NOT_COMPLETED", "P2_RECORD_MISSING"], _r["facts"])
ck("T39-04 both findings are reported, and the observation one is primary",
   _r["failures"] == ["F11"] and _r["primary_reason"] == "OBSERVATION_MISSING"
   and _r["incomplete_checks"] == ["GATE_INVOCATION"], D._fmt(_r) + str(_r["incomplete_checks"]))

# T39-04b (C39-4): the handler had not been registered yet, so P2 never existed for this phase. An
# absent record for a point that did not exist is not applicable, and fact 19 must not fire.
_r = D.decide_from_evidence(_ev(gate_invocation="not_invoked", path_conformance="pass",
                                records={"P1": "present", "P2": "absent"},
                                handlers={"P2": "not_registered"}),
                            verified=tuple(e for e in D.REQUIRED_EVIDENCE if e != "P2"))
ck("T39-04b unregistered P2 handler -> fact 33b only, fact 19 does not fire",
   _r["facts"] == ["CHECK_NOT_COMPLETED"] and "P2_RECORD_MISSING" not in _r["facts"], _r["facts"])
ck("T39-04b the invocation is still the named skipped check",
   _r["named_check"] == "GATE_INVOCATION" and _r["failures"] == ["F11"], D._fmt(_r))

# The naming metadata must be inert: it may not change the failure set, the verdict, or the primary.
_bad = []
for _combo in (["CHECK_NOT_COMPLETED"], ["CHECK_NOT_COMPLETED", "P1_RECORD_MISSING"],
               ["CHECK_NOT_COMPLETED", "ABNORMAL_TERMINATION_OBSERVED"]):
    for _gate in (True, False):
        _a = D.decide(_combo, gate_invocation_established=_gate)
        _b = D.decide(_combo, gate_invocation_established=_gate, incomplete=["I4", "BASELINE"])
        if (_a["failures"], _a["verdict"], _a["primary"]) != \
           (_b["failures"], _b["verdict"], _b["primary"]):
            _bad.append((_combo, _gate))
ck("T39-NAME check names never change the failure set, the verdict or the primary", not _bad, _bad)

# T39-05 (C39-6) is a freeze-time consistency check, not a per-run state: a mismatch between the
# registered tool manifest and the execution tools on disk. Measured today for `tools.decide`, the
# registered entry does not match the tool's actual sha256, so this check FAILS against v3.10 as it
# stands. It is asserted here only in its run-time form: a verified mismatch is F08 under fact 2a.
_r = D.decide_from_evidence(_ev(tool_identity="mismatch"))
ck("T39-05 a verified tool-identity mismatch is F08 under fact 2a",
   _r["failures"] == ["F08"] and _r["primary"] == "F08", D._fmt(_r))

print("=== T310: the two C310 applicability conditions ===")

# T310-01 (C310-1): the run reached the observer, every pre-call field and the path conformance are
# verified, the process exited 0 — and the record cannot establish whether the call happened. Step 0
# had no row for this, so an implementation could file it as a pre-gate phase and thereby assert, as
# an internal fact, that the call did not occur.
_r = D.decide_from_evidence(_ev(gate_path_passed="present", path_conformance="pass",
                                gate_invocation="unverifiable",
                                records={"P1": "absent", "P2": "present"},
                                handlers={"P1": "registered", "P2": "registered"},
                                raw="absent"))
ck("T310-01 unverifiable invocation + P1/raw absent -> facts {33b} only",
   _r["facts"] == ["CHECK_NOT_COMPLETED"], _r["facts"])
ck("T310-01 the finding names the invocation verification, not a non-invocation",
   _r["named_check"] == "GATE_INVOCATION_VERIFICATION"
   and "GATE_INVOCATION" not in _r["incomplete_checks"], _r["incomplete_checks"])
ck("T310-01 P1 absence and raw absence do NOT independently establish facts 18 or 25a",
   "P1_RECORD_MISSING" not in _r["facts"] and "OUTPUT_ABSENT" not in _r["facts"], _r["facts"])
ck("T310-01 {F11}, primary F11, INVALID_RUN",
   _r["failures"] == ["F11"] and _r["primary"] == "F11"
   and _r["primary_reason"] == "F11" and _r["verdict"] == "INVALID_RUN", D._fmt(_r))

# T310-01b (C310-1): same state, and P2 — whose applicability rests on its own registered
# prerequisite — was registered and its record absent. That independent finding must survive.
_r = D.decide_from_evidence(_ev(gate_path_passed="present", path_conformance="pass",
                                gate_invocation="unverifiable",
                                records={"P1": "absent", "P2": "absent"},
                                handlers={"P1": "registered", "P2": "registered"},
                                raw="absent"))
ck("T310-01b an independently established P2 requirement is not cancelled",
   _r["facts"] == ["CHECK_NOT_COMPLETED", "P2_RECORD_MISSING"], _r["facts"])
ck("T310-01b primary fact is 19, reason OBSERVATION_MISSING",
   _r["primary_fact"] == "P2_RECORD_MISSING"
   and _r["primary_reason"] == "OBSERVATION_MISSING", _r["primary_fact"])
ck("T310-01b the invocation verification is still named as the skipped check",
   _r["incomplete_checks"] == ["GATE_INVOCATION_VERIFICATION"], _r["incomplete_checks"])

# T310-02 (C310-2): the call is established not to have happened, but the P2 handler-registration
# evidence is present and unverifiable. Neither registration nor non-registration may be inferred.
_r = D.decide_from_evidence(_ev(gate_invocation="not_invoked", path_conformance="pass",
                                records={"P1": "present", "P2": "absent"},
                                handlers={"P1": "registered", "P2": "unverifiable"}))
ck("T310-02 unverifiable P2 registration -> facts {33a, 33b}",
   _r["facts"] == ["CHECK_NOT_COMPLETED", "REQUIRED_FIELD_MISSING_UNCOVERED"], _r["facts"])
ck("T310-02 P2 absence does NOT establish fact 19",
   "P2_RECORD_MISSING" not in _r["facts"], _r["facts"])
ck("T310-02 primary fact is 33a, and the defective field is named with its quality",
   _r["primary_fact"] == "REQUIRED_FIELD_MISSING_UNCOVERED"
   and _r["uncovered_fields"] == {"P2_HANDLER_REGISTRATION": "unverifiable"},
   (_r["primary_fact"], _r["uncovered_fields"]))
ck("T310-02 {F11}, INVALID_RUN",
   _r["failures"] == ["F11"] and _r["verdict"] == "INVALID_RUN", D._fmt(_r))

# T310-02b (C310-2): the registration evidence is required but absent. Same facts; the two evidence
# qualities stay distinct in the report.
_r = D.decide_from_evidence(_ev(gate_invocation="not_invoked", path_conformance="pass",
                                records={"P1": "present", "P2": "absent"},
                                handlers={"P1": "registered", "P2": "absent"}))
ck("T310-02b absent registration evidence -> facts {33a, 33b}",
   _r["facts"] == ["CHECK_NOT_COMPLETED", "REQUIRED_FIELD_MISSING_UNCOVERED"], _r["facts"])
ck("T310-02b the report keeps the two evidence qualities apart",
   _r["uncovered_fields"] == {"P2_HANDLER_REGISTRATION": "absent"}, _r["uncovered_fields"])
ck("T310-02b not-recorded-at-all behaves like absent, not like registered",
   D.decide_from_evidence(_ev(gate_invocation="not_invoked", path_conformance="pass",
                              records={"P1": "present", "P2": "absent"},
                              handlers={"P1": "registered"}))["uncovered_fields"]
   == {"P2_HANDLER_REGISTRATION": "absent"}, "silence was read as registered")

# The registered sub-order has to be what decides the 33a/33b tie, not the order facts arrive in.
_bad = []
for _order in (["CHECK_NOT_COMPLETED", "REQUIRED_FIELD_MISSING_UNCOVERED"],
               ["REQUIRED_FIELD_MISSING_UNCOVERED", "CHECK_NOT_COMPLETED"]):
    _r = D.decide(_order, gate_invocation_established=False)
    if _r["primary_fact"] != "REQUIRED_FIELD_MISSING_UNCOVERED":
        _bad.append((_order, _r["primary_fact"]))
ck("T310-SUBORDER the 33a/33b tie is decided by the registered sub-order, not by input order",
   not _bad, _bad)

print("=== T311: the scope of the P2 registration-evidence rule (C311-1) ===")

# T311-01 (C311-1): the invocation is verified, the P2 record is absent, and the registration
# evidence cannot be verified. §6.1.2 Step 0 has already established the P2 requirement from the
# stage, so the registration field may not withdraw it. Before the fix this state reported {33a}
# with primary reason F11 instead of {19} with OBSERVATION_MISSING — two conforming readings of the
# same evidence, which is why astra blocked the freeze.
_r = D.decide_from_evidence(_ev(records={"P1": "present", "P2": "absent"},
                                handlers={"P1": "registered", "P2": "unverifiable"}))
ck("T311-01 verified invocation + absent P2 + unverifiable registration -> facts {19}",
   _r["facts"] == ["P2_RECORD_MISSING"], _r["facts"])
ck("T311-01 primary fact 19, reason OBSERVATION_MISSING, and no 33a field report",
   _r["primary_fact"] == "P2_RECORD_MISSING"
   and _r["primary_reason"] == "OBSERVATION_MISSING"
   and _r["uncovered_fields"] == {}, (_r["primary_fact"], _r["uncovered_fields"]))
ck("T311-01 {F11}, INVALID_RUN",
   _r["failures"] == ["F11"] and _r["verdict"] == "INVALID_RUN", D._fmt(_r))

# T311-01b (C311-1): the registration evidence is present and says the handler was never registered,
# while the verified invocation proves the gate ran. A verified non-registration cannot waive an
# obligation the stage established; without the scope rule this state produced no fact at all and
# came within reach of VALID_RUN.
_r = D.decide_from_evidence(_ev(records={"P1": "present", "P2": "absent"},
                                handlers={"P1": "registered", "P2": "not_registered"}))
ck("T311-01b verified non-registration does not waive fact 19",
   _r["facts"] == ["P2_RECORD_MISSING"], _r["facts"])
ck("T311-01b the run is INVALID, never VALID_RUN",
   _r["verdict"] == "INVALID_RUN" and _r["failures"] == ["F11"], D._fmt(_r))
ck("T311-01b primary fact 19 with the observation reason",
   _r["primary_fact"] == "P2_RECORD_MISSING"
   and _r["primary_reason"] == "OBSERVATION_MISSING", _r["primary_fact"])

# T311-01c (C311-1): the registration evidence was never recorded at all. Silence is still not read
# as a licence to drop the requirement, and it is not read as `registered` either: the fact comes
# from the stage, not from the missing field.
_r = D.decide_from_evidence(_ev(records={"P1": "present", "P2": "absent"},
                                handlers={"P1": "registered"}))
ck("T311-01c absent registration evidence -> facts {19}, same primary",
   _r["facts"] == ["P2_RECORD_MISSING"]
   and _r["primary_fact"] == "P2_RECORD_MISSING"
   and _r["primary_reason"] == "OBSERVATION_MISSING", (_r["facts"], _r["primary_fact"]))
ck("T311-01c no registration-field fact is created for the same point",
   "REQUIRED_FIELD_MISSING_UNCOVERED" not in _r["facts"], _r["facts"])

# T311-01d (C311-1, E312-2): the same scope rule has to hold for P1, because the table's fact-18
# cross-control was removed. The registered registration field is P2's, so the case varies *that*
# field: a verified invocation plus a missing P1 record is fact 18 whatever the P2 registration
# evidence says. (The decision procedure takes a generic `handlers[point]` map; for P1 that key is
# an internal parameter of the synthetic harness with no registered counterpart, which is why the
# assertion below also pins its inertness rather than treating it as a registered field.)
_bad = []
for _reg in ("registered", "not_registered", "unverifiable", None):
    _h = {} if _reg is None else {"P2": _reg}
    _r = D.decide_from_evidence(_ev(records={"P1": "absent", "P2": "present"}, handlers=_h))
    if _r["facts"] != ["P1_RECORD_MISSING"] or _r["primary_fact"] != "P1_RECORD_MISSING":
        _bad.append((_reg, _r["facts"], _r["primary_fact"]))
ck("T311-01d P1 absence under a verified invocation is fact 18 whatever P2 registration says",
   not _bad, _bad)
ck("T311-01d the internal P1 handler key is inert and is not a registered field",
   all(D.decide_from_evidence(_ev(records={"P1": "absent", "P2": "present"},
                                  handlers={"P1": v}))["facts"] == ["P1_RECORD_MISSING"]
       for v in ("registered", "not_registered", "unverifiable", "absent")),
   "P1 handler-registration value changed the fact set")

# The scope rule must not reach the states it was not meant to change: with a verified
# non-invocation the stage does not establish the requirement, so registration evidence still
# decides applicability (T310-02 / T310-02b keep their {33a, 33b}).
ck("T311-SCOPE verified non-invocation still consults the registration evidence",
   D.decide_from_evidence(_ev(gate_invocation="not_invoked", records={"P1": "present", "P2": "absent"},
                              handlers={"P1": "registered", "P2": "unverifiable"}))["facts"]
   == ["CHECK_NOT_COMPLETED", "REQUIRED_FIELD_MISSING_UNCOVERED"],
   D.decide_from_evidence(_ev(gate_invocation="not_invoked",
                              records={"P1": "present", "P2": "absent"},
                              handlers={"P1": "registered", "P2": "unverifiable"}))["facts"])

print("---")
if fails:
    print(f"{len(fails)} FAILED: {fails}")
    sys.exit(1)
print("ALL DECISION-TABLE SYNTHETIC TESTS PASSED (v3.5-v3.12: T36/T37, T38, T39, T310 and T311 comparisons)")
