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
        "the run did not execute the registered configuration"),
    "LAUNCH_REFUSED_PREFLIGHT": (
        "F08", None, [],
        "the measured process was never started; downstream evidence is not applicable"),

    # -- F01 / F02: disk objects ---------------------------------------------------------
    "S1_MEMBER_ADDED": (
        "F01", None, [],
        "a protected source inventory integrity failure was observed"),
    "S1_MEMBER_DELETED_RENAMED_OR_CHANGED": (
        "F01", None, [],
        "a protected source inventory integrity failure was observed"),
    "COPY_DIFF_ANNEX_A": (
        "F02", None, [],
        "the copy differs from the registered annex A change"),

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
        "termination is unknown; the run is not treated as complete"),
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

    # -- F10: payload and scoring -------------------------------------------------------
    "OUTPUT_ABSENT_OR_UNPARSEABLE": (
        "F10", "CANONICALISATION_REJECTED", [],
        "no canonical payload could be constructed, so no completeness claim either way"),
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

# Fixed total order used ONLY to choose which failure is reported as primary. It changes reporting
# order, not the facts, not the failure set and not the verdict. Registered rationale: evidence
# availability precedes content judgement (you cannot rule on a payload you did not obtain), and
# the integrity of the objects themselves precedes conclusions drawn from their identity.
TOTAL_ORDER = ["F12", "F08", "F01", "F02", "F03", "F04", "F05", "F11", "F10"]

# Combinations that cannot co-occur. A state claiming both is incoherent, and this module refuses
# it rather than answering: an answer would be a fabricated observation.
INCOHERENT = [
    # A refused launch produces no run evidence; the evidence is not-applicable, not absent.
    ("LAUNCH_REFUSED_PREFLIGHT", "P1_RECORD_MISSING"),
    ("LAUNCH_REFUSED_PREFLIGHT", "P2_RECORD_MISSING"),
    ("LAUNCH_REFUSED_PREFLIGHT", "EXIT_RECORD_MISSING"),
    ("LAUNCH_REFUSED_PREFLIGHT", "OUTPUT_ABSENT_OR_UNPARSEABLE"),
    ("LAUNCH_REFUSED_PREFLIGHT", "RAW_SCHEMA_OR_DOMAIN_REJECTED"),
    ("LAUNCH_REFUSED_PREFLIGHT", "ITEM_SET_MISMATCH_OBSERVED"),
    ("LAUNCH_REFUSED_PREFLIGHT", "SCORING_EXCEPTION_EVIDENCED"),
    ("LAUNCH_REFUSED_PREFLIGHT", "ABNORMAL_TERMINATION_OBSERVED"),
    # No item set was obtained, so the item-set comparison cannot have been performed.
    ("OUTPUT_ABSENT_OR_UNPARSEABLE", "ITEM_SET_MISMATCH_OBSERVED"),
    # "Identity unobtainable" and "identity verified to be elsewhere" are different observations.
    ("IDENTITY_UNVERIFIABLE", "ENTRY_WRONG_SIDE"),
    ("IDENTITY_UNVERIFIABLE", "ENTRY_OUTSIDE_BOTH_SCOPES"),
    ("IDENTITY_UNVERIFIABLE", "INSIDE_S2_NO_FROZEN_IDENTITY"),
    # A record cannot be both absent and present-but-unusable.
    ("P1_RECORD_MISSING", "RECORD_PRESENT_BUT_UNUSABLE"),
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

    # 3. fixed total order picks the reported primary; the F number itself is the primary reason
    #    when the fact has no dedicated reason code (registered fallback, not an omission)
    primary = failures[0] if failures else None
    primary_reason = None
    if primary:
        pr = [FACTS[n][1] for n in counted if FACTS[n][0] == primary and FACTS[n][1]]
        primary_reason = pr[0] if pr else primary

    # 4. VALID_RUN is the result of an empty failure set with all required evidence verified
    missing_required = [e for e in REQUIRED_EVIDENCE if e not in set(verified)]
    if failures:
        verdict = "INVALID_RUN"
    elif missing_required:
        verdict = "INVALID_RUN"   # cannot be VALID without the required evidence records
        failures = ["F11"]
        primary = "F11"
        primary_reason = "OBSERVATION_MISSING"
    else:
        verdict = "VALID_RUN"

    claims = [FACTS[n][3] for n in counted]
    return {
        "facts": sorted(counted),
        "not_counted": sorted(not_counted),
        "labels": {k: v for k, v in sorted(labels.items())},
        "failures": failures,
        "primary": primary,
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