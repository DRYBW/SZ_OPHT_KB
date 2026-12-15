#!/usr/bin/env python3
"""Executable form of PREREG_WAVE15A_v3.6.md §6.1.2 — the single normative decision procedure.

This module does not observe anything and does not run a gate. It takes a *registered evidence
state* (a set of atomic fact names, all of which were established by the observation record) and
returns the deterministic outcome the document prescribes: the failure set, the reported primary,
the reason codes, the per-run verdict and the labels.

Why it exists
-------------
v3.5's §6.1.2 was a table of *combinations*. A table of combinations cannot be shown to cover all
combinations, and two of its rows could both match one evidence state: the positive `VALID_RUN` row
and any failure row. The reviewer's falsification was exactly that. The fix is not more rows; it is
a fact table plus a composition procedure, so that:

  * every registered Stage I predicate appears as exactly one atomic fact;
  * VALID_RUN is the *result* of an empty failure set, never a positive match;
  * independent facts stack, and a fixed total order picks the reported primary;
  * combinations that cannot co-occur are refused rather than silently given an answer.

The last point is the one that makes this testable instead of merely well-worded: a state that
claims "launch was refused" AND "P1 record missing" is not an unusual state, it is an incoherent
one, and this module raises rather than inventing a verdict for it.
"""

# --- atomic facts -------------------------------------------------------------------------------
# name -> (F code, dedicated reason code or None, labels recorded, strongest claim allowed)
#
# "labels" are evidence labels that must be recorded but are not counted as a separate failure:
# a satisfied predicate is never dropped, but a label whose counting is taken over by a more
# specific fact about the same object is marked not-counted (entry-module precedence).
FACTS = {
    # -- F12 / F08: conditions themselves ------------------------------------------------
    "GOVERNING_DOC_CHANGED": (
        "F12", None, [],
        "the conditions themselves changed; no scoring claim is admissible"),
    "FROZEN_INPUT_CHANGED": (
        "F08", None, [],
        "a registered scoring input, execution configuration or environment condition within the "
        "scope of §4.3 differs from its registered value, or an applicable pre/post input-integrity "
        "comparison fails. An object is NOT independently classified under F08 merely because its "
        "identity is stored in FROZEN_INPUTS.json: gate originals and copies keep their dedicated "
        "predicates (facts 6 and 32)"),
    # Fact 2b: same registered fact number 2, because it is the same finding — the run did not
    # execute the registered configuration. Bytes may be identical; the arm's comparison control is
    # still lost, which is why this cannot be left to F02.
    "GATE_EXECUTION_PATH_MISMATCH": (
        "F08", None, [],
        "the actual gate execution path does not resolve to the registered gate path for that arm. "
        "A verified mismatch is F08 even when the two files have identical bytes; missing or "
        "unverifiable execution-path evidence is F11 under fact 20 or 33, not this fact"),
    "ENV_PRECONDITION_REFUSED": (
        "F08", None, [],
        "a registered environment or configuration precondition failed and the launch was refused; "
        "the measured process was never started, so downstream evidence is not applicable. A refusal "
        "caused by F12 or F02 does not fire this fact (step 0)"),

    # -- F01 / F02: disk objects ---------------------------------------------------------
    "S1_MEMBER_ADDED": (
        "F01", None, [],
        "a protected source inventory integrity failure was observed"),
    "S1_MEMBER_DELETED_RENAMED_OR_CHANGED": (
        "F01", None, [],
        "a protected source inventory integrity failure was observed"),
    "GATE_ORIGINAL_OR_CORE_CHANGED": (
        "F01", None, [],
        "a registered gate original or protected core changed on disk; gate originals are not S1 "
        "members, so this is the fact that makes the registered F01 trigger reachable"),
    "COPY_DIFFERS_FROM_ARM_IDENTITY": (
        "F02", None, [],
        "the copy differs from the copy identity registered for that arm: A1 requires byte identity "
        "with the original, A2 and B require exactly the registered annex A transformation. A1 that "
        "applies the annex A line fails, and so does A2 that omits it"),

    # -- F03: the entry module (specificity winner over F04 for the same object) ---------
    "ENTRY_WRONG_SIDE": (
        "F03", None, ["OTHER_SIDE_OBSERVED"],
        "the entry was not the intended object"),
    "ENTRY_OUTSIDE_BOTH_SCOPES": (
        "F03", None, ["NAME_SHADOWING"],
        "the entry resolved to a verified location outside both protected scopes"),
    "ENTRY_MISMATCH_OTHER": (
        "F03", None, [],
        "the entry was not the intended object"),

    # -- F04: non-entry identity --------------------------------------------------------
    "NONENTRY_WRONG_SIDE": (
        "F04", "OTHER_SIDE_OBSERVED", ["OTHER_SIDE_OBSERVED"],
        "that module came from the other side"),
    "NONENTRY_OUTSIDE_BOTH_SCOPES_S3": (
        "F04", "NAME_SHADOWING", ["NAME_SHADOWING"],
        "a name in S3 resolved outside both protected scopes"),
    "IDENTITY_REPLACED": (
        "F04", "IDENTITY_REPLACED", ["IDENTITY_REPLACED"],
        "a protected module's identity differed between P1 and P2"),
    "SAME_SIDE_SET_CHANGED": (
        "F04", "SAME_SIDE_SET_CHANGED", ["SAME_SIDE_SET_CHANGED"],
        "a same-side protected module appeared or disappeared between P1 and P2"),

    # -- F05: identity not established --------------------------------------------------
    "IDENTITY_UNVERIFIABLE": (
        "F05", None, [],
        "identity could not be determined; no statement about location is made"),
    "INSIDE_S2_NO_FROZEN_IDENTITY": (
        "F05", None, [],
        "the observed path was recorded, but no frozen source identity corresponds to it"),
    "EXPECTED_MODULE_ABSENT_FROM_COMPLETE_RECORD": (
        "F05", None, [],
        "the expected entry module does not appear in a complete observation record"),
    "PREFLIGHT_CONTAMINATED": (
        "F05", None, [],
        "the process was already contaminated before the gate ran"),

    # -- F11: evidence availability -----------------------------------------------------
    "P1_RECORD_MISSING": (
        "F11", "OBSERVATION_MISSING", ["EVIDENCE_MISSING"],
        "no verifiable P1 observation record was available"),
    "P2_RECORD_MISSING": (
        "F11", "OBSERVATION_MISSING", ["EVIDENCE_MISSING"],
        "no verifiable P2 observation record was available"),
    "GATE_PATH_PASSED_MISSING": (
        "F11", "OBSERVATION_MISSING", ["EVIDENCE_MISSING"],
        "the executed-file argument was not recorded before the call"),
    "EXIT_RECORD_MISSING": (
        "F11", "TERMINATION_UNKNOWN", [],
        "a measured-process launch was established and no required process-exit record is available"),
    # Fact 21b: launch intent registered but the child was never created. This is NOT
    # TERMINATION_UNKNOWN: there is independent evidence that no child existed, so no claim about a
    # child's termination is admissible.
    "LAUNCH_FAILED_ESTABLISHED": (
        "F11", "F11", [],
        "a launch attempt was registered and the child process was established NOT to have been "
        "created; the launch record or execution infrastructure is the defect, and no "
        "termination-unknown claim is made"),
    "MANIFEST_MISSING_OR_UNVERIFIABLE": (
        "F11", None, [],
        "no verifiable manifest exists for this run"),
    "RECORD_PRESENT_BUT_UNUSABLE": (
        "F11", None, [],
        "a record exists but cannot be verified; it is not treated as evidence"),
    "OUTPUT_OVERWRITTEN_OR_CHAIN_BROKEN": (
        "F11", None, [],
        "the evidence chain for this run is broken"),
    # Tool construction defects are F11, never F10 (C35-6 / R11a 4.4.D). A payload finding and a
    # fault in the code that builds the payload are different findings and must not be merged: one
    # says the run produced something inadmissible, the other says the harness could not render it.
    "UNREGISTERED_FIELD_FROM_CONSTRUCTION": (
        "F11", "F11", [],
        "the construction produced a field the specification does not register; a tool defect, "
        "not a payload finding"),
    "NO_RENDERING_RULE": (
        "F11", "F11", [],
        "a field passed the raw checks but no registered rendering rule exists for it; a tool "
        "defect, not a payload finding"),
    # Fact 33: the registered fallback that keeps INVALID_RUN => F(E) != empty. Its domain is
    # bounded on purpose: a field marked not applicable never enters it, and any field covered by a
    # more specific fact is reported under that fact instead.
    "REQUIRED_FIELD_MISSING_UNCOVERED": (
        "F11", None, [],
        "an applicable evidence field required by the preregistration is absent or unverifiable and "
        "no more specific fact covers it; the field is identified explicitly in the record"),
    # Fact 33b — the state that blocked v3.7's freeze: every raw field is present, but an applicable
    # and evaluable Stage I check (e.g. I4, the observed-vs-frozen identity multiset comparison) was
    # never executed, or its completion cannot be verified. Without this fact such a state had an
    # empty failure set and could even pass as VALID_RUN. Bounded the same way as 33a: a check that
    # could not run because its prerequisite evidence is missing is already covered by the fact for
    # that missing evidence (e.g. an unparseable raw output is fact 25b, and this fact is not added).
    "CHECK_NOT_COMPLETED": (
        "F11", None, [],
        "a required and evaluable Stage I check was not completed or its completion cannot be "
        "verified, and no more specific fact accounts for that defect; the affected check is "
        "identified explicitly"),

    # -- F10: payload and scoring -------------------------------------------------------
    "OUTPUT_ABSENT": (
        "F10", "CANONICALISATION_REJECTED", [],
        "no output was produced, so no canonical payload exists and no completeness claim is made "
        "either way"),
    "OUTPUT_UNPARSEABLE": (
        "F10", "CANONICALISATION_REJECTED", [],
        "an output was produced and does not parse; no item set was obtained, so no item-set claim "
        "is available"),
    "RAW_SCHEMA_OR_DOMAIN_REJECTED": (
        "F10", "CANONICALISATION_REJECTED", [],
        "the value is not admissible; this is not an item-set finding"),
    "ITEM_SET_MISMATCH_OBSERVED": (
        "F10", "ITEM_SET_MISMATCH", [],
        "items were missing or extra relative to the frozen expected set"),
    "SCORING_EXCEPTION_EVIDENCED": (
        "F10", "SCORING_EXCEPTION", [],
        "infrastructure failure evidenced in the scoring call; not tampering"),
    "ABNORMAL_TERMINATION_OBSERVED": (
        "F10", "TERMINATION_ABNORMAL", [],
        "the process terminated abnormally after the recorded evidence"),
}

# A satisfied predicate is never dropped. When a more specific fact about the same object fires,
# the general fact is recorded with counted_as_f04 = false rather than as a second failure: this is
# the entry-module precedence rule, and it is the only subsumption in the table.
SUBSUMED_BY = {
    "NONENTRY_WRONG_SIDE": ("ENTRY_WRONG_SIDE", "ENTRY_MISMATCH_OTHER"),
    "NONENTRY_OUTSIDE_BOTH_SCOPES_S3": ("ENTRY_OUTSIDE_BOTH_SCOPES", "ENTRY_MISMATCH_OTHER"),
    "IDENTITY_UNVERIFIABLE": ("ENTRY_WRONG_SIDE", "ENTRY_OUTSIDE_BOTH_SCOPES"),
}

# Registered fact number for each fact name (§6.1.2 step 1). Used for exactly one purpose: when
# several established facts carry the SAME primary F number, the primary REASON is taken from the
# lowest-numbered of them (C36-3). The order is registered here rather than derived per case, so it
# cannot drift with the order an implementation happens to visit facts in.
FACT_IDS = {
    "GOVERNING_DOC_CHANGED": 1,
    "FROZEN_INPUT_CHANGED": 2,
    # Fact 2b shares priority group 2: same finding (a configuration deviation), same reason code.
    "GATE_EXECUTION_PATH_MISMATCH": 2,
    "ENV_PRECONDITION_REFUSED": 3,
    "S1_MEMBER_ADDED": 4,
    "S1_MEMBER_DELETED_RENAMED_OR_CHANGED": 5,
    "COPY_DIFFERS_FROM_ARM_IDENTITY": 6,
    "ENTRY_WRONG_SIDE": 7,
    "ENTRY_OUTSIDE_BOTH_SCOPES": 8,
    "ENTRY_MISMATCH_OTHER": 9,
    "NONENTRY_WRONG_SIDE": 10,
    "NONENTRY_OUTSIDE_BOTH_SCOPES_S3": 11,
    "IDENTITY_REPLACED": 12,
    "SAME_SIDE_SET_CHANGED": 13,
    "IDENTITY_UNVERIFIABLE": 14,
    "INSIDE_S2_NO_FROZEN_IDENTITY": 15,
    "EXPECTED_MODULE_ABSENT_FROM_COMPLETE_RECORD": 16,
    "PREFLIGHT_CONTAMINATED": 17,
    "P1_RECORD_MISSING": 18,
    "P2_RECORD_MISSING": 19,
    "GATE_PATH_PASSED_MISSING": 20,
    "EXIT_RECORD_MISSING": 21,
    # Fact 21b shares group 21. The two are mutually exclusive (a launch cannot both be established
    # and established-not-to-have-happened), which is registered in INCOHERENT below.
    "LAUNCH_FAILED_ESTABLISHED": 21,
    "MANIFEST_MISSING_OR_UNVERIFIABLE": 22,
    "RECORD_PRESENT_BUT_UNUSABLE": 23,
    "OUTPUT_OVERWRITTEN_OR_CHAIN_BROKEN": 24,
    "OUTPUT_ABSENT": 25,
    "RAW_SCHEMA_OR_DOMAIN_REJECTED": 26,
    "ITEM_SET_MISMATCH_OBSERVED": 27,
    "SCORING_EXCEPTION_EVIDENCED": 28,
    "ABNORMAL_TERMINATION_OBSERVED": 29,
    "UNREGISTERED_FIELD_FROM_CONSTRUCTION": 30,
    "NO_RENDERING_RULE": 31,
    "GATE_ORIGINAL_OR_CORE_CHANGED": 32,
    "REQUIRED_FIELD_MISSING_UNCOVERED": 33,
    # Fact 33b shares group 33: same reason code (F11), same permitted claim shape.
    "CHECK_NOT_COMPLETED": 33,
    # Fact 25b: the same registered fact number as OUTPUT_ABSENT, because the two evidence states
    # share one reason code and one claim. The tie is immaterial by construction — both resolve to
    # CANONICALISATION_REJECTED — and stating it this way keeps the reason order from depending on
    # which of the two output states a run happened to produce.
    "OUTPUT_UNPARSEABLE": 25,
}

# Fixed total order used ONLY to choose which failure is reported as primary. It changes reporting
# order, not the facts, not the failure set and not the verdict. Registered rationale: evidence
# availability precedes content judgement (you cannot rule on a payload you did not obtain), and
# the integrity of the objects themselves precedes conclusions drawn from their identity.
TOTAL_ORDER = ["F12", "F08", "F01", "F02", "F03", "F04", "F05", "F11", "F10"]

# Combinations that cannot co-occur. A state claiming both is incoherent, and this module refuses
# it rather than answering: an answer would be a fabricated observation.
INCOHERENT = [
    # A refused launch produces no run evidence; the evidence is not-applicable, not absent.
    ("ENV_PRECONDITION_REFUSED", "P1_RECORD_MISSING"),
    ("ENV_PRECONDITION_REFUSED", "P2_RECORD_MISSING"),
    ("ENV_PRECONDITION_REFUSED", "EXIT_RECORD_MISSING"),
    ("ENV_PRECONDITION_REFUSED", "OUTPUT_ABSENT"),
    ("ENV_PRECONDITION_REFUSED", "OUTPUT_UNPARSEABLE"),
    ("ENV_PRECONDITION_REFUSED", "RAW_SCHEMA_OR_DOMAIN_REJECTED"),
    ("ENV_PRECONDITION_REFUSED", "ITEM_SET_MISMATCH_OBSERVED"),
    ("ENV_PRECONDITION_REFUSED", "SCORING_EXCEPTION_EVIDENCED"),
    ("ENV_PRECONDITION_REFUSED", "ABNORMAL_TERMINATION_OBSERVED"),
    # No item set was obtained, so the item-set comparison cannot have been performed.
    ("OUTPUT_ABSENT", "ITEM_SET_MISMATCH_OBSERVED"),
    ("OUTPUT_UNPARSEABLE", "ITEM_SET_MISMATCH_OBSERVED"),
    # An output cannot both not exist and exist-but-not-parse (facts 25 and 34).
    ("OUTPUT_ABSENT", "OUTPUT_UNPARSEABLE"),
    # "Identity unobtainable" and "identity verified to be elsewhere" are different observations.
    ("IDENTITY_UNVERIFIABLE", "ENTRY_WRONG_SIDE"),
    ("IDENTITY_UNVERIFIABLE", "ENTRY_OUTSIDE_BOTH_SCOPES"),
    ("IDENTITY_UNVERIFIABLE", "INSIDE_S2_NO_FROZEN_IDENTITY"),
    # A record cannot be both absent and present-but-unusable.
    ("P1_RECORD_MISSING", "RECORD_PRESENT_BUT_UNUSABLE"),
    # Fact 21a requires an established launch; 21b requires the child established not to exist.
    ("EXIT_RECORD_MISSING", "LAUNCH_FAILED_ESTABLISHED"),
    # T37-09: fact 15 needs the location inside an S2 scope, fact 11 needs it outside both. For one
    # and the same observation they cannot both hold, so the pair is refused rather than answered.
    ("INSIDE_S2_NO_FROZEN_IDENTITY", "NONENTRY_OUTSIDE_BOTH_SCOPES_S3"),
]

# Required evidence whose availability gates the VALID_RUN result. VALID_RUN is not a row: it is
# what remains when the failure set is empty AND these were actually verified.
REQUIRED_EVIDENCE = ("P1", "P2", "exit_record", "manifest", "gate_path_passed", "payload")


class IncoherentState(Exception):
    pass


def decide(present, verified=REQUIRED_EVIDENCE):
    """Return the registered outcome for an evidence state.

    present  : iterable of atomic fact names established by the record
    verified : names of required evidence that were actually obtained and verified
    """
    present = list(present)
    unknown = [f for f in present if f not in FACTS]
    if unknown:
        raise IncoherentState(f"unregistered fact(s) {unknown}: not part of §6.1.2")

    pset = set(present)
    for a, b in INCOHERENT:
        if a in pset and b in pset:
            raise IncoherentState(
                f"{a} and {b} cannot both hold; refusing to invent a verdict for an "
                f"incoherent evidence state")

    # 1. local attribution and de-duplication (entry precedence, same object only)
    counted, labels, not_counted = [], {}, []
    for name in present:
        f, reason, labs, _claim = FACTS[name]
        for lab in labs:
            labels.setdefault(lab, True)
        subs = SUBSUMED_BY.get(name)
        if subs and any(s in pset for s in subs):
            not_counted.append(name)
            for lab in labs:
                labels[lab] = False        # recorded, but not counted as a failure
            continue
        counted.append(name)

    # 2. union of all independent triggers, nothing suppressed
    failures = sorted({FACTS[n][0] for n in counted}, key=TOTAL_ORDER.index)
    reasons = sorted({FACTS[n][1] for n in counted if FACTS[n][1]})

    # 3. fixed total order picks the reported primary F; within that F number a second registered
    #    order (lowest fact ID) picks the reported reason. Neither order can change the failure
    #    set, the verdict, or which reasons are recorded.
    primary = failures[0] if failures else None
    primary_reason = None
    primary_fact = None
    if primary:
        contributing = [n for n in counted if FACTS[n][0] == primary]
        primary_fact = min(contributing, key=lambda n: FACT_IDS[n])
        primary_reason = FACTS[primary_fact][1] or primary

    # 4. VALID_RUN is the result of an empty failure set with all required evidence verified
    missing_required = [e for e in REQUIRED_EVIDENCE if e not in set(verified)]
    if failures:
        verdict = "INVALID_RUN"
    elif missing_required:
        # Fact 33: incomplete applicable evidence is F11, not a bare verdict. Without this the
        # implication INVALID_RUN => F(E) != empty would fail, and there would be no primary at all.
        verdict = "INVALID_RUN"
        failures = ["F11"]
        primary = "F11"
        primary_fact = "REQUIRED_FIELD_MISSING_UNCOVERED"
        primary_reason = "F11"
    else:
        verdict = "VALID_RUN"

    claims = [FACTS[n][3] for n in counted]
    return {
        "facts": sorted(counted),
        "not_counted": sorted(not_counted),
        "labels": {k: v for k, v in sorted(labels.items())},
        "failures": failures,
        "primary": primary,
        "primary_fact": primary_fact,
        "primary_reason": primary_reason,
        "reasons": reasons,
        "verdict": verdict,
        "strongest_claims": claims,
    }


def _fmt(r):
    return (f"{r['verdict']} primary={r['primary']}({r['primary_reason']}) "
            f"set={r['failures']} reasons={r['reasons']} labels={r['labels']}")


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    facts = sys.argv[1].split(",")
    try:
        print(_fmt(decide(facts)))
    except IncoherentState as e:
        print(f"INCOHERENT {e}", file=sys.stderr)
        sys.exit(2)