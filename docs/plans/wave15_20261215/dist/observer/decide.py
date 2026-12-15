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
    # Fact 2a names the registered execution-tool identities explicitly (C38-2 / T38-09). A verified
    # mismatch between a frozen execution tool (observer, canonicaliser, decision procedure) and its
    # §11 registration is F08 for the same reason fact 2b is: the run executed an unregistered
    # harness. An UNVERIFIABLE tool identity is 33a and an UNPERFORMED comparison is 33b; a changed
    # freeze builder fires nothing, because it is not part of the registered execution-tool identity.
    "TOOL_IDENTITY_MISMATCH": (
        "F08", None, [],
        "a registered execution tool (observer, canonicaliser, decision procedure) was verified to "
        "differ from the identity registered for it in §11, so the run executed an unregistered "
        "harness. This holds even when the changed tool happens to produce identical canonical "
        "bytes"),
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
    # Fact 2a also names the registered execution-tool identities (C38-2). Same fact number and same
    # reason code as FROZEN_INPUT_CHANGED: the finding is identical — the run did not execute the
    # registered configuration — and no dedicated reason code exists for either.
    "TOOL_IDENTITY_MISMATCH": 2,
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

# Finer order for facts that share a number. §6.1.2 registers the sub-order 2a<2b, 21a<21b,
# 25a<25b<26 and 33a<33b, and without it the primary-fact tie-break below would fall back on the
# order the caller happened to supply facts in — which is exactly the kind of dependence the fixed
# total order exists to remove. Two facts sharing a number share a reason code in some cases and not
# in others, so the reason reported for a tie would have been arbitrary (C310-2 / T310-02 needs 33a
# to win over 33b deterministically).
SUB_ORDER = {
    "FROZEN_INPUT_CHANGED": "2a",
    "TOOL_IDENTITY_MISMATCH": "2a",
    "GATE_EXECUTION_PATH_MISMATCH": "2b",
    "ENV_PRECONDITION_REFUSED": "3",
    "EXIT_RECORD_MISSING": "21a",
    "LAUNCH_FAILED_ESTABLISHED": "21b",
    "OUTPUT_ABSENT": "25a",
    "OUTPUT_UNPARSEABLE": "25b",
    "RAW_SCHEMA_OR_DOMAIN_REJECTED": "26",
    "REQUIRED_FIELD_MISSING_UNCOVERED": "33a",
    "CHECK_NOT_COMPLETED": "33b",
}


def _fact_key(name):
    """Registered tie-break: fact number first, then the registered sub-order letter."""
    return (FACT_IDS[name], SUB_ORDER.get(name, ""))

# Fixed total order used ONLY to choose which failure is reported as primary. It changes reporting
# order, not the facts, not the failure set and not the verdict. Registered rationale: evidence
# availability precedes content judgement (you cannot rule on a payload you did not obtain), and
# the integrity of the objects themselves precedes conclusions drawn from their identity.
TOTAL_ORDER = ["F12", "F08", "F01", "F02", "F03", "F04", "F05", "F11", "F10"]

# Combinations that cannot co-occur at all. Each pair is about an object that exists exactly once
# per run — one launch attempt, one raw output, one observation record — or one member of the pair
# makes the other's evidence impossible to obtain. A state claiming both is incoherent, and this
# module refuses it rather than answering: an answer would be a fabricated observation.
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
    # An output cannot both not exist and exist-but-not-parse (facts 25a and 25b).
    ("OUTPUT_ABSENT", "OUTPUT_UNPARSEABLE"),
    # A record cannot be both absent and present-but-unusable.
    ("P1_RECORD_MISSING", "RECORD_PRESENT_BUT_UNUSABLE"),
    # Fact 21a requires an established launch; 21b requires the child established not to exist.
    ("EXIT_RECORD_MISSING", "LAUNCH_FAILED_ESTABLISHED"),
]

# Combinations that cannot co-occur **within one observation**. Coherence is a property of an
# observation, not of the run's face-value fact set (C38-1): two different modules can establish
# fact 11 and fact 15 in the same run without any contradiction, and refusing that pair outright
# would reject a coherent state — astra's T38-01, which this list must not break.
#
# decide() therefore keys these pairs by the observation identifier supplied in `obs`. Two facts are
# treated as belonging to the same observation only when both carry an explicit identifier and the
# identifiers are equal; if either identifier is absent, "different observations" cannot be shown and
# the pair is refused (fail-closed). A caller that supplies no `obs` at all therefore still gets the
# strict behaviour, and passing `obs` is the only way to claim two facts came from two modules.
INCOHERENT_PER_OBSERVATION = [
    # An unverifiable location and a verified location are different observations of one module.
    ("IDENTITY_UNVERIFIABLE", "ENTRY_WRONG_SIDE"),
    ("IDENTITY_UNVERIFIABLE", "ENTRY_OUTSIDE_BOTH_SCOPES"),
    ("IDENTITY_UNVERIFIABLE", "INSIDE_S2_NO_FROZEN_IDENTITY"),
    # Fact 15 needs the location inside an S2 scope; facts 8 and 11 need it outside both. One
    # observation cannot be both (T37-09, T38-01b).
    ("ENTRY_OUTSIDE_BOTH_SCOPES", "INSIDE_S2_NO_FROZEN_IDENTITY"),
    ("INSIDE_S2_NO_FROZEN_IDENTITY", "NONENTRY_OUTSIDE_BOTH_SCOPES_S3"),
]

# Required evidence whose availability gates the VALID_RUN result. VALID_RUN is not a row: it is
# what remains when the failure set is empty AND these were actually verified.
REQUIRED_EVIDENCE = ("P1", "P2", "exit_record", "manifest", "gate_path_passed", "payload")


class IncoherentState(Exception):
    pass


class Facts(set):
    """A fact set that also carries the *names* of the checks it found incomplete.

    The fact table is atomic on purpose — every skipped applicable check collapses to fact 33b —
    but §6.4.2 requires the finding to name which check was skipped (C39-3, T39-01b, T39-03). The
    names therefore ride along as metadata and never enter the fact set: `in` and set algebra
    behave exactly as before, so a caller cannot accidentally count a name as a fact.
    """

    def __init__(self, *a):
        super().__init__(*a)
        self.incomplete = []
        self.uncovered = {}

    def skip(self, name):
        self.add("CHECK_NOT_COMPLETED")
        if name not in self.incomplete:
            self.incomplete.append(name)
        return self

    def uncovered_field(self, name, state):
        """Fact 33a's counterpart to skip(): which required field is defective, and in what way.

        Two evidence qualities share fact 33a — the field was required and absent, or required and
        unverifiable — so the quality is kept in the report value rather than being flattened away
        (C310-2). Like skip(), this never adds a fact of its own."""
        self.add("REQUIRED_FIELD_MISSING_UNCOVERED")
        self.uncovered[name] = state
        return self


def _gate_state(v):
    """Normalise the gate-invocation argument to one of the three registered states (C39-3).

    Only a positive statement yields `established`. `False` is an explicit "it did not happen";
    `None`, `"unverifiable"` and anything unrecognised mean the record does not decide it. The
    unknown case is deliberately NOT folded into "not invoked", because that would assert something
    the record does not contain — the distinction the reviewer required.
    """
    if v is True or v == "established":
        return "established"
    if v is False or v == "not_invoked":
        return "not_invoked"
    return "unverifiable"


# ---------------------------------------------------------------------------------------------
# Evidence -> facts. This layer exists because a test that starts from a fact set cannot show that
# the fact-generation step is right: handing {CHECK_NOT_COMPLETED} to decide() and then asserting
# `primary_fact == CHECK_NOT_COMPLETED` proves only that the composer selected what it was given
# (C38-4). infer_facts() takes an *evidence state* and produces the facts it establishes, so a
# skipped check can be shown to become fact 33b without 33b being handed in.
#
# The dict is deliberately plain and boring: it mirrors the fields §6.4.2 registers completion
# evidence for. Only the states this document can decide are listed; anything absent is treated as
# "not recorded", which never manufactures a failure.
# ---------------------------------------------------------------------------------------------
def infer_facts(ev):
    """Derive the Stage I facts an evidence state establishes (§6.1.2 step 1)."""
    f = Facts()
    checks = dict(ev.get("checks") or {})
    records = dict(ev.get("records") or {})
    handlers = dict(ev.get("handlers") or {})
    gate_state = _gate_state(ev.get("gate_invocation"))

    # -- launch and termination ---------------------------------------------------------------
    launch = ev.get("launch")
    if launch == "confirmed" and ev.get("exit_record") == "absent":
        f.add("EXIT_RECORD_MISSING")                       # fact 21a
    elif launch == "failed":
        f.add("LAUNCH_FAILED_ESTABLISHED")                 # fact 21b
    # `attempt_registered` with an unverifiable outcome establishes nothing by itself; it is caught
    # by the launch-verification completion check below.

    if ev.get("termination") == "abnormal":
        f.add("ABNORMAL_TERMINATION_OBSERVED")             # fact 29
    if ev.get("scoring_exception"):
        f.add("SCORING_EXCEPTION_EVIDENCED")               # fact 28

    # -- observation records ------------------------------------------------------------------
    # C39-4 / C310-2: applicability is a property of (stage, handler registration), not of the file
    # system and not of the prescribed order. It is consulted only to interpret an ABSENT record, and
    # it has four recorded states rather than two:
    #   registered      -> the point existed, so the absent record is a real defect (facts 18/19)
    #   not_registered  -> the point never existed, NOT_APPLICABLE, no fact
    #   unverifiable    -> the registration evidence is itself defective: fact 33a, and NOT 18/19
    #   absent / not recorded at all -> same as unverifiable. Silence is not read as `registered`:
    #                     that inference is what C310-2 forbids, and fail-closed is the safe direction.
    for point, absent_name in (("P1", "P1_RECORD_MISSING"), ("P2", "P2_RECORD_MISSING")):
        state = records.get(point)
        if state != "absent":
            # Applicability is only ever consulted to decide what an ABSENT record means. A record
            # that is present (or present and unusable) shows the point existed, so the registration
            # question does not arise and is deliberately not consulted.
            if state == "unusable":
                f.add("RECORD_PRESENT_BUT_UNUSABLE")       # fact 23
            continue
        # C311-1: scope of the registration-evidence rule. Where the applicable stage has already
        # established that the observation point was required — i.e. the gate invocation is verified —
        # the absent record establishes fact 18 / 19 on its own, and the handler-registration evidence
        # cannot withdraw that obligation. Registration evidence is consulted ONLY where the stage
        # leaves the requirement open (verified non-invocation; or an invocation that could not be
        # established for P1). The same rule therefore produces {19} for T311-01/01b/01c no matter
        # what the registration field says, and a verified `not_registered` can no longer remove it.
        if gate_state == "established":
            f.add(absent_name)                             # facts 18 / 19 by the applicable stage
            continue
        # C310-1: while the invocation state is unverifiable, the applicability of a pre-call or
        # post-call requirement is itself not established, so P1 absence cannot fire fact 18 on its
        # own. P2 keeps its own registered prerequisites (§6.4.2), which is why only P1 is named.
        if point == "P1" and gate_state == "unverifiable" and launch == "confirmed":
            continue
        # E312-2: P1 has no registered handler-registration field — the registration-evidence table
        # governs P2 only (C311-1). Once the C310-1 guard above has not withheld the requirement, the
        # P1 record was due, so its absence is fact 18 and `handlers` is not consulted for P1 at all.
        if point == "P1":
            f.add(absent_name)                             # fact 18; no registration dependency
            continue
        reg = handlers.get("P2", "absent")
        if reg == "registered":
            f.add(absent_name)                             # fact 19
        elif reg == "not_registered":
            continue                                       # the point never existed: NOT_APPLICABLE
        else:
            # C310-2: registration required but the registration evidence is absent or unverifiable.
            # Fact 33a names the defective field, and fact 19 does NOT fire: an absent record may
            # not be used to infer either registration or non-registration.
            f.uncovered_field(f"{point}_HANDLER_REGISTRATION", reg)

    # -- baseline -----------------------------------------------------------------------------
    baseline = ev.get("baseline")
    if baseline == "s3_found":
        f.add("PREFLIGHT_CONTAMINATED")                    # fact 17

    # -- raw output and identity admissibility ------------------------------------------------
    raw = ev.get("raw")
    if raw == "absent":
        # C310-1: as with P1, the raw-output requirement's applicability is not established while
        # the invocation state is unverifiable — a run whose call cannot be shown either way cannot
        # be said to have been required to produce scoring output. The 33b already names the
        # invocation, so nothing is lost by declining to add 25a here.
        if not (gate_state == "unverifiable" and launch == "confirmed"):
            f.add("OUTPUT_ABSENT")                         # fact 25a
    elif raw == "unparseable":
        f.add("OUTPUT_UNPARSEABLE")                        # fact 25b
    elif raw == "schema_rejected":
        f.add("RAW_SCHEMA_OR_DOMAIN_REJECTED")             # fact 26
    elif raw == "decoder_rejected":
        # C39-2 / T39-02: the registered decoder refuses the object — a repeated member, or a
        # specifically prohibited numeric literal. That is fact 26, NOT fact 25b: the bytes were not
        # truncated, a registered admissibility rule was violated. The rejection is parse-time, so no
        # usable object exists and I4 has no opportunity to run; no secondary 25b or 33b comes from
        # the same rejection.
        f.add("RAW_SCHEMA_OR_DOMAIN_REJECTED")

    identity = ev.get("identity_elements")
    if identity == "illegal":
        f.add("RAW_SCHEMA_OR_DOMAIN_REJECTED")             # fact 26

    # -- path evidence, the four registered states (C39-1) ------------------------------------
    # An absent gate_path_passed is fact 20; a present-but-unverifiable one is 33a, not 33b, because
    # the defect is in the field rather than in a skipped comparison.
    if ev.get("gate_path_passed") == "absent":
        f.add("GATE_PATH_PASSED_MISSING")                  # fact 20
    elif ev.get("gate_path_passed") == "unverifiable":
        f.add("REQUIRED_FIELD_MISSING_UNCOVERED")          # fact 33a
    if ev.get("path_conformance") == "not_evaluated":
        f.skip("PATH_CONFORMANCE")                         # 33b, only when prerequisites usable
    elif ev.get("path_conformance") == "mismatch":
        f.add("GATE_EXECUTION_PATH_MISMATCH")              # fact 2b -> F08

    # -- registered checks and their completion states (§6.4.2) -------------------------------
    # §6.1.2 boundary 1 applied mechanically: a check whose prerequisite evidence is unusable has
    # NOT_APPLICABLE, whatever the record claims, and must never become 33b. This is the exact
    # state v3.7 could not express, so it is derived here rather than asserted downstream.
    i4_recorded = checks.pop("I4", None)
    if raw in ("absent", "unparseable", "decoder_rejected") or identity == "illegal":
        i4_effective = "NOT_APPLICABLE"
    else:
        i4_effective = i4_recorded
    if i4_effective == "FAIL":
        f.add("ITEM_SET_MISMATCH_OBSERVED")                # fact 27
    elif i4_effective == "NOT_EVALUATED":
        f.skip("I4")                                       # fact 33b

    # Every other registered check family that was due and did not complete is 33b as well,
    # including evidence-acquisition and comparison checks whose inputs can all be present and
    # equal while the comparison never ran (T38-04).
    for _name, state in checks.items():
        if state == "NOT_EVALUATED":
            f.skip(_name)

    if baseline in ("absent", "unverifiable"):
        f.skip("BASELINE")                                 # 33b naming the baseline
    if launch == "attempt_registered" and ev.get("launch_verifiable") is False:
        f.skip("LAUNCH_VERIFICATION")                      # 33b naming launch verification

    # -- gate invocation as a necessary lifecycle condition (C38-3, C39-3) --------------------
    # Three states, and only `established` can reach VALID_RUN. A gate that was due and never called
    # is a harness-completion defect under 33b — unless some registered ground already explains why it
    # was not called. `unverifiable` shares F11 with `not_invoked` but MUST NOT be reported as "the
    # gate was never invoked": the record does not say that, it says the invocation could not be
    # established (C39-3). decide() carries the difference in `named_check`.
    gate = ev.get("gate_invocation")
    refusal_explained = bool(ev.get("refusal_ground")) or "PREFLIGHT_CONTAMINATED" in f \
        or "ENV_PRECONDITION_REFUSED" in f
    if gate in ("not_invoked", "unverifiable") and launch == "confirmed" and not refusal_explained:
        f.skip("GATE_INVOCATION" if gate == "not_invoked" else "GATE_INVOCATION_VERIFICATION")

    # -- registered execution-tool identities (C38-2 / T38-09) --------------------------------
    if ev.get("tool_identity") == "mismatch":
        f.add("TOOL_IDENTITY_MISMATCH")                    # fact 2a -> F08
    return f


def decide_from_evidence(ev, verified=REQUIRED_EVIDENCE):
    """Convenience: evidence -> facts -> verdict, the whole registered pipeline in one call.

    The gate-invocation value is passed through unchanged rather than collapsed to a boolean: an
    evidence state recorded as `unverifiable` and one recorded as `not_invoked` both fail closed, but
    they support different statements and must be named differently (C39-3, T39-03c). C39-3 found
    exactly this in v3.9: `== "established"` turned "could not establish" into "did not happen".
    """
    f = infer_facts(ev)
    return decide(f, verified=verified,
                  obs=ev.get("obs"),
                  incomplete=f.incomplete,
                  uncovered=f.uncovered,
                  gate_invocation_established=ev.get("gate_invocation"))


def decide(present, verified=REQUIRED_EVIDENCE, obs=None, gate_invocation_established=None,
           incomplete=None, uncovered=None):
    """Return the registered outcome for an evidence state.

    present  : iterable of atomic fact names established by the record
    verified : names of required evidence that were actually obtained and verified
    obs      : optional mapping fact_name -> observation identifier. Only two facts that both carry
               an explicit, equal identifier are treated as one observation; that is the only way
               INCOHERENT_PER_OBSERVATION can be escaped, and it is how T38-01 is expressible.
    gate_invocation_established :
               True  -> the registered gate invocation was established
               False -> the measured process started and the gate was never called
               None  -> not declared; treated as not established (fail-closed), because an
                        undeclared invocation cannot be shown to have happened (C38-3, T38-07)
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

    # Same-observation pairs. A pair is rejected unless both facts name an observation and the two
    # names differ. This is deliberately the strict direction: the default is refusal, and the
    # escape requires positive evidence that the facts came from two different modules.
    obs = obs or {}
    for a, b in INCOHERENT_PER_OBSERVATION:
        if a in pset and b in pset:
            oa, ob = obs.get(a), obs.get(b)
            same_observation = not (oa is not None and ob is not None and oa != ob)
            if same_observation:
                raise IncoherentState(
                    f"{a} and {b} cannot both hold for the same observation"
                    f"{'' if oa is None or ob is None else f' ({oa})'}; refusing to invent a "
                    f"verdict. Facts from different observations do not conflict — supply the "
                    f"observation identifiers to distinguish them")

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
        primary_fact = min(contributing, key=_fact_key)
        primary_reason = FACTS[primary_fact][1] or primary

    # 4. VALID_RUN is the result of an empty failure set with all required evidence verified AND the
    #    registered gate invocation established (C38-3). The invocation is a necessary lifecycle
    #    condition, not a fifth stage: baseline complete + normal exit + gate never called used to
    #    yield an empty failure set, and would then have been reported VALID_RUN for a run that never
    #    ran the thing the qualification exists to measure (T38-07). An undeclared invocation is
    #    treated as not established, so the default is fail-closed.
    missing_required = [e for e in REQUIRED_EVIDENCE if e not in set(verified)]
    # C39-3 three states. `unverifiable` and "not declared" are NOT the same as "not invoked": the
    # record does not show that the gate was skipped, only that its invocation could not be
    # established. Both fail closed, and decide() reports which statement is supported.
    gate_state = _gate_state(gate_invocation_established)
    gate_established = gate_state == "established"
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
    elif not gate_established:
        # Fact 33b. Both evidence statements fail closed; they differ only in what they assert.
        verdict = "INVALID_RUN"
        failures = ["F11"]
        primary = "F11"
        primary_fact = "CHECK_NOT_COMPLETED"
        primary_reason = "F11"
        reasons = sorted(set(reasons) | {"F11"})
    else:
        verdict = "VALID_RUN"

    # C39-3 / T39-01b / T39-03: when the reported primary finding IS the skipped check, it must name
    # which check was skipped. The name never becomes a fact and never changes the failure set.
    incomplete_names = sorted(set(incomplete or []))
    named_check = None
    if primary_fact == "CHECK_NOT_COMPLETED":
        if not gate_established:
            named_check = ("GATE_INVOCATION" if gate_state == "not_invoked"
                           else "GATE_INVOCATION_VERIFICATION")
            if named_check not in incomplete_names:
                incomplete_names = sorted(incomplete_names + [named_check])
        elif incomplete_names:
            named_check = incomplete_names[0]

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
        "gate_invocation_established": gate_established,
        "named_check": named_check,
        "incomplete_checks": incomplete_names,
        "uncovered_fields": {k: uncovered[k] for k in sorted(uncovered or {})},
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