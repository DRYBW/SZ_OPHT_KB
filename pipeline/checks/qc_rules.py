#!/usr/bin/env python3
"""Judgement-layer and assertion-layer rules for marker-based cluster annotation.

Why this exists
---------------
On GSE165784 the knowledge layer put the largest cluster (C00, 1,803 cells, 17.9%) in
``Microglia`` while that cluster had almost no microglial signal (P2RY12 0.9%,
TMEM119 1.2%, SALL1 0.0%) and 92.8% of its cells came from a single donor.  Four rounds
of external adjudication found that the *analysis code* had no mechanical guards, so
three classes of error survived review twice:

  * a cell-exclusion reason that was not a technical reason (``sample_confounded``) was
    used to take 1,803 cells out of the agreement denominator                 -> A1
  * a sub-cluster table summed to 1,675 while the per-sample column said 1,674, and a
    down-sampling step reported a detection rate that ROSE (60.04% -> 60.75%),
    which is impossible under count dilution                                -> A2
  * a "myeloid compartment" of 2,804 cells was defined as
    ``2,930 - C06 - C04 - C12``: the compartment was derived from the very cluster
    labels it was then used to audit (circular)                           -> A3
  * a top-1 candidate accepted on 2 shared markers / 16.7% panel coverage  -> R1
  * an ancestor/descendant pair scored as agreement instead of a granularity gap -> R2
  * ``Proliferating`` (a cell-cycle state) competed as a cell type          -> R5
  * a gene dead in one library (CD68 in RRD-ERM1, 9 UMIs in 2,930 cells) was read as
    biology, and a gene absent from one library's feature space (IGKC) was read as
    "no B cells"                                                          -> R6
  * a cluster that is one donor was reported as a cross-sample cell type    -> R7

What this module guarantees
---------------------------
Every rule is a pure function over explicit inputs, returns a verdict object, and
raises :class:`RuleFailure` (a subclass of ``AssertionError``) with a stable machine
code when the gate fires.  Each rule ships a must-fire *and* a must-not-fire case in
``test_qc_rules.py``: a rule with only the must-fire case would fire on every dataset
the day it went live.

Nothing here types a marker gene to a Cell-Ontology term by hand.  CL terms come from
``kb/markers/markers_cl_alignment_v2_unified.json`` at run time; marker panels come
from the knowledge-base libraries named in each candidate's own provenance record.
What *is* declared here is which knowledge-base *categories* belong to which lineage
(``LINEAGE_PANELS``) -- a grouping of category names, not a gene-to-CL dictionary.
Its provenance is the round-3 execution record, which reported the same eleven
lineages for this dataset.

Usage
-----
    python pipeline/checks/qc_rules.py --selftest          # run both-direction tests
    python pipeline/checks/qc_rules.py --list              # rule inventory
"""
from __future__ import annotations

import json
import math
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

REPO = Path(__file__).resolve().parents[2]
KB_ALIGN = REPO / "kb/markers/markers_cl_alignment_v2_unified.json"
KB_MARKERS = REPO / "kb/markers"

# --------------------------------------------------------------------------------------
# A1  Denominator integrity
# --------------------------------------------------------------------------------------
# Only technical reasons may remove a cell from the denominator.  The whole point of the
# incident was that "we cannot decide this cluster" was smuggled in as an exclusion:
# that routes an annotation failure into the denominator and inflates every remaining
# percentage.  A verdict we cannot make is reported as `undecidable` *inside* the
# denominator, never as an exclusion from it.
ALLOWED_EXCLUSION_CODES = ("doublet", "low_quality", "empty")
FORBIDDEN_EXCLUSION_CODES = (
    "sample_confounded", "donor_bound", "donor_limited", "undecidable",
    "ambiguous", "unassigned", "not_evaluated", "excluded", "unknown",
)


class RuleFailure(AssertionError):
    """A gate fired.  ``code`` is stable and safe to assert on in tests."""

    def __init__(self, code: str, message: str, detail: Mapping[str, Any] | None = None):
        self.code = code
        self.detail = dict(detail or {})
        super().__init__(f"[{code}] {message}")


@dataclass
class DenominatorReport:
    total_cells: int
    excluded_cells: int
    retained_cells: int
    by_code: dict[str, int]
    accepted: bool

    def as_dict(self) -> dict[str, Any]:
        return {"total_cells": self.total_cells, "excluded_cells": self.excluded_cells,
                "retained_cells": self.retained_cells, "by_code": dict(self.by_code),
                "accepted": self.accepted}


def check_denominator_integrity(total_cells: int,
                                exclusions: Iterable[Mapping[str, Any]]) -> DenominatorReport:
    """A1 -- every cell leaving the denominator must cite a technical reason code.

    ``exclusions`` items: ``{"code": str, "n_cells": int, "where": str (optional)}``.
    Raises ``A1_NON_ALLOWLIST_EXCLUSION`` if any code is not in the allow-list, and
    ``A1_EXCLUSION_EXCEEDS_TOTAL`` if the excluded cells cannot be accounted for.
    """
    by_code: dict[str, int] = {}
    offenders: list[dict[str, Any]] = []
    for ex in exclusions:
        code = str(ex.get("code", "")).strip()
        n = int(ex.get("n_cells", 0) or 0)
        by_code[code] = by_code.get(code, 0) + n
        if code not in ALLOWED_EXCLUSION_CODES:
            offenders.append({"code": code, "n_cells": n, "where": ex.get("where", "")})
    if offenders:
        raise RuleFailure(
            "A1_NON_ALLOWLIST_EXCLUSION",
            f"{len(offenders)} exclusion(s) cite a non-technical reason; an undecidable "
            f"verdict stays inside the denominator",
            {"offenders": offenders,
             "allowed": list(ALLOWED_EXCLUSION_CODES),
             "forbidden": list(FORBIDDEN_EXCLUSION_CODES)})
    excluded = sum(by_code.values())
    if excluded > int(total_cells):
        raise RuleFailure("A1_EXCLUSION_EXCEEDS_TOTAL",
                          f"excluded {excluded} > total {total_cells}",
                          {"total_cells": total_cells, "excluded": excluded})
    return DenominatorReport(total_cells=int(total_cells), excluded_cells=excluded,
                             retained_cells=int(total_cells) - excluded,
                             by_code=by_code, accepted=True)


# --------------------------------------------------------------------------------------
# A2  Numerical invariants
# --------------------------------------------------------------------------------------
@dataclass
class InvariantReport:
    checks: dict[str, bool] = field(default_factory=dict)
    detail: dict[str, Any] = field(default_factory=dict)

    @property
    def accepted(self) -> bool:
        return all(self.checks.values())

    def as_dict(self) -> dict[str, Any]:
        return {"checks": dict(self.checks), "detail": self.detail,
                "accepted": self.accepted}


def check_subcluster_closure(parent_n: int, children: Mapping[str, int],
                             tol: int = 0) -> InvariantReport:
    """A2.1 -- the children of a cluster must sum to the parent's cell count."""
    total = sum(int(v) for v in children.values())
    ok = abs(total - int(parent_n)) <= tol
    rep = InvariantReport(checks={"subcluster_closure": ok},
                          detail={"parent_n": int(parent_n), "children": dict(children),
                                  "children_sum": total, "delta": total - int(parent_n)})
    if not ok:
        raise RuleFailure("A2_SUBCLUSTER_SUM_MISMATCH",
                          f"children sum to {total}, parent has {parent_n}",
                          rep.detail)
    return rep


def check_sample_attribution(claimed: Mapping[str, Mapping[str, Any]],
                             observed: Mapping[str, Mapping[str, int]]) -> InvariantReport:
    """A2.2 -- a per-sample claim must be recomputed, never asserted in prose.

    ``claimed``: ``{unit: {"n": int, "all_from": sample_name | None}}``
    ``observed``: ``{unit: {sample: n_cells}}`` (recomputed from the per-cell table)

    Catches the round-1 sentence "1,675 cells, all from RRD-ERM1" against the real
    table (1,674 from RRD-ERM1 + 1 from PDR-ERM-51): the total is off by one and the
    "all from" claim is false.
    """
    problems: list[dict[str, Any]] = []
    rep = InvariantReport()
    for unit, claim in claimed.items():
        obs = {str(k): int(v) for k, v in (observed.get(unit) or {}).items()}
        obs_total = sum(obs.values())
        want_n = claim.get("n")
        if want_n is not None and int(want_n) != obs_total:
            problems.append({"unit": unit, "kind": "total_mismatch",
                             "claimed": int(want_n), "observed": obs_total})
        all_from = claim.get("all_from")
        if all_from:
            others = {k: v for k, v in obs.items() if k != str(all_from) and v}
            if others or obs.get(str(all_from), 0) != obs_total:
                problems.append({"unit": unit, "kind": "all_from_false",
                                 "claimed_all_from": str(all_from),
                                 "observed_by_sample": obs})
    rep.checks["sample_attribution"] = not problems
    rep.detail = {"problems": problems}
    if problems:
        raise RuleFailure("A2_SAMPLE_ATTRIBUTION_MISMATCH",
                          f"{len(problems)} per-sample claim(s) disagree with the cell table",
                          rep.detail)
    return rep


def assert_detection_monotone(before: Mapping[str, float], after: Mapping[str, float],
                              tol: float = 1e-12) -> InvariantReport:
    """A2.3 -- binomial down-sampling can only lower a detection rate.

    ``P(detected after) = 1-(1-p)^k <= 1`` for every ``p<=1``, so any gene whose rate
    rises is not a dilution result at all.  This assertion is what caught the
    ``60.04% -> 60.75%`` table: the step had sampled *cells*, not counts.
    """
    viol: list[dict[str, Any]] = []
    max_delta = -math.inf
    for g, b in before.items():
        a = after.get(g)
        if a is None:
            continue
        delta = float(a) - float(b)
        max_delta = max(max_delta, delta)
        if delta > tol:
            viol.append({"gene": g, "before": float(b), "after": float(a),
                         "delta": delta})
    rep = InvariantReport(checks={"detection_monotone": not viol},
                          detail={"n_genes": len(list(before)), "max_delta": max_delta,
                                  "n_violations": len(viol),
                                  "violations": viol[:10]})
    if viol:
        raise RuleFailure("A2_NON_MONOTONE_DETECTION",
                          f"{len(viol)} gene(s) gained detection after down-sampling "
                          f"(max delta {max_delta:+.4f}); this is not count dilution",
                          rep.detail)
    return rep


def check_contingency_margins(table: Mapping[str, Any], tol: int = 0) -> InvariantReport:
    """A2.4 -- a 2x2 co-detection table's margins must close.

    ``table``: ``n11, n10, n01, n00`` plus optional declared ``row1, row2, col1, col2,
    total``.  Margins are recomputed from the cells and compared with any declared
    values; a table whose own margins do not close is not evidence.
    """
    n11, n10 = int(table.get("n11", 0)), int(table.get("n10", 0))
    n01, n00 = int(table.get("n01", 0)), int(table.get("n00", 0))
    negative = {k: v for k, v in (("n11", n11), ("n10", n10), ("n01", n01),
                                  ("n00", n00)) if v < 0}
    if negative:
        raise RuleFailure("A2_CONTINGENCY_MARGIN_MISMATCH",
                          "negative cell count(s) in a co-detection table",
                          {"negative": negative})
    calc = {"row1": n11 + n10, "row2": n01 + n00, "col1": n11 + n01,
            "col2": n10 + n00, "total": n11 + n10 + n01 + n00}
    declared = {k: int(table[k]) for k in calc if k in table}
    bad = {k: (declared[k], calc[k]) for k in declared if abs(declared[k] - calc[k]) > tol}
    if declared.get("total", calc["total"]) != calc["total"]:
        bad.setdefault("total", (declared.get("total"), calc["total"]))
    rep = InvariantReport(checks={"contingency_margins": not bad},
                          detail={"recomputed": calc, "declared": declared,
                                  "mismatches": {k: {"declared": v[0], "computed": v[1]}
                                                 for k, v in bad.items()}})
    if bad:
        raise RuleFailure("A2_CONTINGENCY_MARGIN_MISMATCH",
                          f"{len(bad)} margin(s) do not close", rep.detail)
    return rep


# --------------------------------------------------------------------------------------
# A3  Audit unit must be marker-defined
# --------------------------------------------------------------------------------------
# Which knowledge-base *categories* form a lineage.  This is a grouping of category
# names (never of genes), so the gene->CL binding still has exactly one source
# (the alignment table).  Provenance: round-3 execution record lists the same eleven
# lineages for GSE165784 (myeloid 8,547 / fibroblast / pericyte_smc / T / endothelial /
# B_plasma / Schwann / NK / melanocyte / RPE / neural).
LINEAGE_PANELS: dict[str, list[tuple[str, str]]] = {
    "myeloid": [("markers_membrane_v1.json", c) for c in (
        "Mono_Classical", "Mono_Nonclassical", "Mac_Tissue", "Mac_DAM_LAM", "Microglia",
        "APC_MHCII_high", "cDC1", "cDC2", "pDC", "Granulocyte")] + [
        ("markers_v4.1_clean.json", "Micro")],
    "fibroblast": [("markers_membrane_v1.json", "Fibroblast"),
                   ("markers_membrane_v1.json", "Myofibroblast")],
    "pericyte_smc": [("markers_membrane_v1.json", "Pericyte"),
                     ("markers_membrane_v1.json", "SMC")],
    "endothelial": [("markers_membrane_v1.json", "Endo"),
                    ("markers_membrane_v1.json", "Endo_Patho")],
    "T": [("markers_membrane_v1.json", "T")],
    "NK": [("markers_membrane_v1.json", "NK")],
    "B_plasma": [("markers_membrane_v1.json", "B"),
                 ("markers_membrane_v1.json", "Plasma")],
    "Schwann": [("markers_k9_ocs_increment.json", "Schwann")],
    "melanocyte": [("markers_k9_ocs_increment.json", "Melanocyte")],
    "RPE": [("markers_v4.1_clean.json", "RPE")],
    "neural_retina": [("markers_v4.1_clean.json", c) for c in (
        "Rod", "Cone", "BC", "AC", "HC", "RGC", "MG", "Astro")],
}
LINEAGE_MIN_SCORE = 0.15   # round-3 declared threshold: max panel detection fraction


def load_kb_panels(kb_markers: Path = KB_MARKERS) -> dict[tuple[str, str], list[str]]:
    """Read marker panels straight from the knowledge-base libraries."""
    out: dict[tuple[str, str], list[str]] = {}
    needed = sorted({f for pairs in LINEAGE_PANELS.values() for f, _ in pairs})
    for fname in needed:
        path = Path(kb_markers) / fname
        with open(path, encoding="utf-8") as f:
            doc = json.load(f)
        for cat, genes in (doc.get("markers") or {}).items():
            out[(fname, cat)] = list(genes)
    return out


def lineage_panel_genes(panels: Mapping[tuple[str, str], Sequence[str]]
                        ) -> dict[str, dict[str, list[str]]]:
    """``{lineage: {category: genes}}`` with missing categories dropped."""
    out: dict[str, dict[str, list[str]]] = {}
    for lin, pairs in LINEAGE_PANELS.items():
        got = {cat: list(panels[(f, cat)]) for f, cat in pairs if (f, cat) in panels}
        if got:
            out[lin] = got
    return out


def score_lineages(detected: Mapping[str, set[str]],
                   gene_to_lineage_categories: Mapping[str, Mapping[str, Sequence[str]]],
                   threshold: float = LINEAGE_MIN_SCORE
                   ) -> dict[str, tuple[str, float]]:
    """A3 scoring core: per cell, the best-matching lineage by panel detection fraction.

    ``detected``: ``{cell: {gene, ...}}`` of genes with count > 0.
    A lineage's score is the **maximum** detection fraction over its categories (a
    monocyte need not express macrophage genes), and a cell is assigned only when that
    maximum reaches ``threshold``; otherwise ``unassigned``.
    """
    out: dict[str, tuple[str, float]] = {}
    for cell, genes in detected.items():
        best_lin, best_score = "unassigned", 0.0
        for lin, cats in gene_to_lineage_categories.items():
            score = 0.0
            for _cat, panel in cats.items():
                if not panel:
                    continue
                score = max(score, sum(1 for g in panel if g in genes) / len(panel))
            if score > best_score:
                best_lin, best_score = lin, score
        out[cell] = (best_lin if best_score >= threshold else "unassigned", best_score)
    return out


def assert_marker_defined(decl: Mapping[str, Any]) -> dict[str, Any]:
    """A3 gate -- an audit unit may not be built out of the labels it audits.

    ``decl`` keys:
      ``method``          ``"marker_panel"`` is the only accepted construction;
                          ``"cluster_complement"`` / ``"cluster_residual"`` /
                          ``"manual_cluster_list"`` are circular and rejected.
      ``minus_clusters``  present only for complement definitions (the tell).
      ``claimed_n``       declared size of the compartment.
      ``assignment``      ``{cell: lineage}`` (marker-panel result).
      ``clusters``        ``{cell: cluster}`` -- used to test label-derivation.
      ``feature_matrix``  optional bool: were per-cell panel scores actually computed.

    Rejections (stable codes):
      ``A3_CIRCULAR_DEFINITION``     compartment stated as a set difference of clusters
      ``A3_CLAIMED_N_MISMATCH``      declared size != assignment size
      ``A3_ASSIGNMENT_IS_CLUSTER_LABEL``  assignment is a function of the cluster label
    """
    method = str(decl.get("method", "")).strip()
    if method in ("cluster_complement", "cluster_residual", "manual_cluster_list",
                  "label_derived", "") or decl.get("minus_clusters"):
        raise RuleFailure("A3_CIRCULAR_DEFINITION",
                          "the audit unit is defined from cluster labels "
                          "(e.g. '2,930 - C06 - C04 - C12'); a compartment that is a "
                          "set difference of clusters cannot audit those clusters",
                          {"method": method, "minus_clusters": decl.get("minus_clusters"),
                           "claimed_n": decl.get("claimed_n")})
    assignment: Mapping[str, str] = decl.get("assignment") or {}
    claimed_n = decl.get("claimed_n")
    if claimed_n is not None and int(claimed_n) != len(assignment):
        raise RuleFailure("A3_CLAIMED_N_MISMATCH",
                          f"declared compartment size {claimed_n} != assigned cells "
                          f"{len(assignment)}",
                          {"claimed_n": int(claimed_n), "assigned": len(assignment)})
    clusters: Mapping[str, str] = decl.get("clusters") or {}
    if clusters and assignment:
        per_cluster: dict[str, set[str]] = {}
        for cell, lin in assignment.items():
            cl = clusters.get(cell)
            if cl is None:
                continue
            per_cluster.setdefault(str(cl), set()).add(str(lin))
        if per_cluster and all(len(v) == 1 for v in per_cluster.values()):
            raise RuleFailure(
                "A3_ASSIGNMENT_IS_CLUSTER_LABEL",
                "lineage assignment is constant within every cluster: it is the cluster "
                "label re-encoded, not a marker-defined compartment",
                {"n_clusters": len(per_cluster),
                 "map": {k: sorted(v) for k, v in sorted(per_cluster.items())}})
    return {"method": method, "n_assigned": len(assignment), "accepted": True}


def three_way_table(assignment: Mapping[str, str], clusters: Mapping[str, str],
                    samples: Mapping[str, str]) -> list[dict[str, Any]]:
    """A3 output -- ``cluster x sample x marker-defined lineage`` counts (long form)."""
    counts: dict[tuple[str, str, str], int] = {}
    for cell, lin in assignment.items():
        cl = str(clusters.get(cell, "NA"))
        sp = str(samples.get(cell, "NA"))
        key = (cl, sp, str(lin))
        counts[key] = counts.get(key, 0) + 1
    rows = [{"cluster": k[0], "n_cells": 0, "sample": k[1], "lineage": k[2], "count": v}
            for k, v in counts.items()]
    rows.sort(key=lambda r: (int(r["cluster"]) if r["cluster"].isdigit() else 999,
                             r["sample"], r["lineage"]))
    return rows


# --------------------------------------------------------------------------------------
# R1  Minimum evidence for accepting a top-1 name
# --------------------------------------------------------------------------------------
@dataclass
class R1Result:
    accept: bool
    n_shared: int
    panel_size: int
    coverage: float
    margin: int | None
    reasons: list[str]

    def as_dict(self) -> dict[str, Any]:
        return {"accept": self.accept, "n_shared": self.n_shared,
                "panel_size": self.panel_size, "coverage": round(self.coverage, 4),
                "margin_over_top2": self.margin, "reasons": list(self.reasons)}


def r1_min_evidence(n_shared: int, panel_size: int, n_shared_top2: int | None = None,
                    min_shared: int = 3, min_coverage: float = 0.20,
                    require_margin: bool = True) -> R1Result:
    """R1 -- three conditions, all required, none tuned per cluster.

    1. ``n_shared >= 3`` shared marker genes;
    2. coverage ``n_shared / |panel of that cell type| >= 0.20``;
    3. a strict margin over the top-2 candidate (two candidates tied on the same
       number of shared genes is a ranking artefact, not a name).

    C00 as submitted: ``n_shared=2``, Microglia panel 12 genes -> 16.7% -> rejected on
    both counts before any biology is discussed.
    """
    reasons: list[str] = []
    panel_size = int(panel_size or 0)
    coverage = (float(n_shared) / panel_size) if panel_size else 0.0
    if int(n_shared) < min_shared:
        reasons.append(f"n_shared={n_shared} < {min_shared}")
    if coverage < min_coverage:
        reasons.append(f"panel coverage {coverage:.1%} < {min_coverage:.0%}")
    margin = None
    if require_margin and n_shared_top2 is not None:
        margin = int(n_shared) - int(n_shared_top2)
        if margin <= 0:
            reasons.append(f"no margin over top-2 (margin={margin})")
    return R1Result(accept=not reasons, n_shared=int(n_shared), panel_size=panel_size,
                    coverage=coverage, margin=margin, reasons=reasons)


def kb_panel_size(entry: Mapping[str, Any], kb_markers: Path = KB_MARKERS) -> int:
    """Size of the marker panel behind a candidate, read from its own library record."""
    lib = entry.get("library")
    name = entry.get("cell_type")
    if not lib or not name:
        return 0
    try:
        with open(lib, encoding="utf-8") as f:
            doc = json.load(f)
        return len((doc.get("markers") or {}).get(name) or [])
    except Exception:                                        # noqa: BLE001
        return 0


@dataclass
class Identity:
    """The knowledge layer's identity claim for one cluster, R1-tested.

    ``source`` is one of
      ``named_ranking``        top-1 of the cell-type ranking, R1 accepted
      ``state_program_parent`` R1-accepted state program, identity from its alignment row
      ``unsupported_top1``     top-1 kept only so R2 can downgrade it (R1 rejected)
      ``phenotype_no_cl``      top-1 passes R1 but carries no CL term (state axis, R5)
      ``abstain``              nothing on the cell-type axis can carry an identity
    """
    label: str
    cl_id: str
    cl_label: str
    source: str
    r1: R1Result | None = None
    state: str = ""
    state_genes: str = ""
    notes: str = ""

    def as_dict(self) -> dict[str, Any]:
        return {"label": self.label, "cl_id": self.cl_id, "cl_label": self.cl_label,
                "source": self.source, "state": self.state,
                "state_genes": self.state_genes, "notes": self.notes,
                "r1": self.r1.as_dict() if self.r1 else None}


def resolve_identity(record: Mapping[str, Any], align: Mapping[str, Mapping[str, Any]],
                     *, min_shared: int = 3, min_coverage: float = 0.20) -> Identity:
    """R1 applied to the knowledge layer's candidate, with the state axis respected.

    Order (each step documented because the order *is* the rule):
      1. ranking top-1 that passes R1 and carries a CL term      -> identity
      2. otherwise an R1-passing state program whose alignment row carries a CL term
         (``Mac_DAM_LAM -> macrophage``); the state stays a qualifier (R5)
      3. otherwise the ranking top-1 even though R1 rejected it  -> ``unsupported_top1``
         so R2 can downgrade it to the reference tree's ancestor label instead of the
         name silently surviving on two shared markers
      4. otherwise abstain
    """
    kb = record.get("kb_marker") or {}
    ranking = list(kb.get("celltype_ranking") or [])
    states = [e for e in (kb.get("state_annotations") or []) if e.get("cell_type")]
    top1 = ranking[0] if ranking else None
    top2 = ranking[1] if len(ranking) > 1 else None

    def _r1(entry, second):
        return r1_min_evidence(int(entry.get("n_shared") or 0), kb_panel_size(entry),
                               int(second.get("n_shared") or 0) if second else None,
                               min_shared=min_shared, min_coverage=min_coverage)

    if top1:
        r1 = _r1(top1, top2)
        row = align.get(top1["cell_type"]) or {}
        if r1.accept and row.get("cl_id"):
            return Identity(label=str(top1["cell_type"]), cl_id=str(row["cl_id"]),
                            cl_label=str(row.get("cl_label") or ""),
                            source="named_ranking", r1=r1)
    if states:
        states.sort(key=lambda e: -int(e.get("n_shared") or 0))
        best = states[0]
        r1 = _r1(best, states[1] if len(states) > 1 else None)
        row = align.get(best["cell_type"]) or {}
        if r1.accept and row.get("cl_id"):
            return Identity(label=str(row.get("cl_label") or best["cell_type"]),
                            cl_id=str(row["cl_id"]),
                            cl_label=str(row.get("cl_label") or ""),
                            source="state_program_parent", r1=r1,
                            state=str(best["cell_type"]),
                            state_genes=",".join(best.get("shared_genes") or []))
    if top1:
        r1 = _r1(top1, top2)
        row = align.get(top1["cell_type"]) or {}
        source = "unsupported_top1" if not r1.accept else "phenotype_no_cl"
        notes = ("; ".join(r1.reasons) if not r1.accept else
                 f"{top1['cell_type']} passes R1 but the alignment table gives it no CL "
                 f"term: it belongs on the state/phenotype axis (R5)")
        return Identity(label=str(top1["cell_type"]), cl_id=str(row.get("cl_id") or ""),
                        cl_label=str(row.get("cl_label") or ""),
                        source=source, r1=r1, notes=notes)
    return Identity(label="", cl_id="", cl_label="", source="abstain",
                    notes="no cell-type candidate in the knowledge layer")


# --------------------------------------------------------------------------------------
# R2  Ancestor != agreement
# --------------------------------------------------------------------------------------
def parse_obo(path: Path) -> tuple[dict[str, str], dict[str, set[str]]]:
    """Minimal CL OBO reader: ``{id: name}`` and ``{id: {parent ids}}``."""
    import re
    terms: dict[str, str] = {}
    parents: dict[str, set[str]] = {}
    cur: dict[str, Any] = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if line == "[Term]":
                cur = {}
            elif line.startswith("id: CL:") and cur.get("_cls") != "alt":
                cur["id"] = line[4:].strip()
            elif line.startswith("name: ") and cur.get("id"):
                terms[cur["id"]] = line[6:].strip()
            elif line.startswith("is_a: ") and cur.get("id"):
                raw = re.sub(r"\{.*?\}", "", line[6:].split("!")[0]).strip()
                if raw.startswith("CL:"):
                    parents.setdefault(cur["id"], set()).add(raw)
            elif line == "":
                cur = {}
    return terms, parents


def ancestors(cid: str, parents: Mapping[str, set[str]]) -> set[str]:
    seen: set[str] = set()
    stack = [cid]
    while stack:
        c = stack.pop()
        for p in parents.get(c, ()):
            if p not in seen:
                seen.add(p)
                stack.append(p)
    return seen


def r2_specificity(kb_cl: str, tree_cl: str, parents: Mapping[str, set[str]],
                   kb_r1_accept: bool, tree_leaf_share: float,
                   arb_min_share: float = 0.80) -> dict[str, Any]:
    """R2 -- a more specific label must earn its granularity or be downgraded.

    ``microglial cell (CL:0000129)`` sits *below* ``macrophage (CL:0000235)`` through
    CNS macrophage, so microglia-vs-macrophage is over-specification, not a parallel
    lineage conflict.  The rule:

    * same term                                -> ``exact``            (numerator)
    * KB more specific than the tree label     -> keep only if the KB candidate itself
      passes R1; otherwise downgrade to the tree's ancestor label and record
      ``under_specified`` (NOT in the numerator)
    * tree more specific than the KB label      -> keep only if the tree is stable at
      that leaf (``share >= 0.80``); otherwise downgrade to the KB ancestor label and
      record ``under_specified``
    * unrelated                                -> ``None`` (R/D/M logic decides)

    ``over_specification_*`` is a separate axis: the KB label is more specific *and*
    contradicts the verified tissue, which is an error, not a granularity gap.
    """
    if not kb_cl or not tree_cl:
        return {"verdict": None, "rule": "one side has no CL term"}
    if kb_cl == tree_cl:
        return {"verdict": "exact", "rule": "same CL term", "label_cl": kb_cl}
    kb_anc = ancestors(kb_cl, parents)
    tree_anc = ancestors(tree_cl, parents)
    if kb_cl in tree_anc:                     # KB is the ancestor (coarser)
        if float(tree_leaf_share) >= arb_min_share:
            return {"verdict": "exact", "label_cl": tree_cl,
                    "rule": (f"tree leaf is more specific and stable "
                             f"(share {float(tree_leaf_share):.2f} >= {arb_min_share:.2f})")}
        return {"verdict": "under_specified", "label_cl": kb_cl,
                "rule": (f"tree leaf more specific but unstable "
                         f"(share {float(tree_leaf_share):.2f} < {arb_min_share:.2f}); "
                         f"downgraded to the coarser KB term")}
    if tree_cl in kb_anc:                     # KB is the descendant (more specific)
        if kb_r1_accept:
            return {"verdict": "exact", "label_cl": kb_cl,
                    "rule": "KB term is more specific and itself passes R1"}
        return {"verdict": "under_specified", "label_cl": tree_cl,
                "rule": ("KB term is more specific but fails R1; downgraded to the "
                         "tree's ancestor label")}
    return {"verdict": None, "rule": "no ancestor/descendant relation"}


# --------------------------------------------------------------------------------------
# Adjudication: R1 + R2 + R5 composed into one verdict per cluster
# --------------------------------------------------------------------------------------
@dataclass
class Adjudication:
    """One cluster's verdict, with the label that the rules actually leave standing."""
    verdict: str          # exact | under_specified | relative | different_lineage
                          # | abstain | out_of_domain
    label: str
    label_cl: str
    reason: str
    identity: Identity
    kb_error_class: str = ""
    tissue_state: str = ""

    def as_dict(self) -> dict[str, Any]:
        return {"verdict": self.verdict, "label": self.label, "label_cl": self.label_cl,
                "reason": self.reason, "kb_error_class": self.kb_error_class,
                "tissue_state": self.tissue_state,
                "identity": self.identity.as_dict()}

    @property
    def in_numerator(self) -> bool:
        return self.verdict == "exact"


def _distance(a: str, b: str, parents: Mapping[str, set[str]], cap: int = 25):
    """Shortest upward path length from ``a`` to ``b`` (``None`` if unreachable)."""
    if a == b:
        return 0
    frontier, seen, d = [a], {a}, 0
    while frontier and d < cap:
        d += 1
        nxt = []
        for c in frontier:
            for p in parents.get(c, ()):
                if p == b:
                    return d
                if p not in seen:
                    seen.add(p)
                    nxt.append(p)
        frontier = nxt
    return None


def adjudicate_cluster(record: Mapping[str, Any], tree_cl: str, tree_leaf_share: float,
                       parents: Mapping[str, set[str]],
                       align: Mapping[str, Mapping[str, Any]], *,
                       arb_min_share: float = 0.60, r2_min_share: float = 0.80,
                       relative_max_distance: int = 4,
                       tissue_state: str = "inferred",
                       tissue_terms: Sequence[str] = ()) -> Adjudication:
    """Compose R1 (evidence), R2 (granularity), R5 (axes) into one verdict.

    ``arb_min_share`` (0.60) is the long-standing "may the reference tree arbitrate"
    bar: below it the tree's modal leaf is the nearest landing spot, not a verdict.
    ``r2_min_share`` (0.80) is the round-3 stable-node bar for keeping a *more specific*
    tree label.

    ``kb_error_class`` separates the concordance verdict from the error axis.  A KB label
    that is more specific than the reference and does not earn it is `under_specified`
    for granularity purposes, but it is also an over-specification *error* whose class
    depends on how well the tissue is verified -- reported, never inferred.
    """
    ident = resolve_identity(record, align)
    label = ident.label
    state_note = f" [state: {ident.state}]" if ident.state else ""
    if not ident.cl_id:
        why = (ident.notes or
               "the knowledge layer's only candidates are states/phenotypes, which R5 "
               "keeps off the cell-type axis")
        err = "unsupported_name" if ident.source == "unsupported_top1" else ""
        return Adjudication("abstain", "", "", why + state_note, ident,
                            kb_error_class=err)
    kb_cl, r1_ok = ident.cl_id, bool(ident.r1 and ident.r1.accept)
    r2 = r2_specificity(kb_cl, tree_cl, parents, r1_ok, tree_leaf_share,
                        arb_min_share=r2_min_share)
    if r2["verdict"] == "exact":
        return Adjudication("exact", ident.label, r2["label_cl"], r2["rule"] + state_note,
                            ident)
    if r2["verdict"] == "under_specified":
        # which side was more specific decides the error class: the KB term is the more
        # specific one exactly when the tree term is one of its ancestors
        kb_more_specific = tree_cl in ancestors(kb_cl, parents)
        err = ""
        if kb_more_specific:
            err = ("over_specification_tissue_incompatible" if tissue_state == "verified"
                   else "over_specification_unsupported")
            if tissue_state != "verified":
                err += "+tissue_unverified"
        return Adjudication("under_specified", "", r2["label_cl"],
                            r2["rule"] + state_note, ident, kb_error_class=err,
                            tissue_state=tissue_state)
    # no ancestor/descendant relation: the name needs R1 support of its own
    if not r1_ok:
        return Adjudication("abstain", "", "",
                            f"KB top-1 {ident.label} rejected by R1 "
                            f"({'; '.join(ident.r1.reasons)})" + state_note, ident,
                            kb_error_class="unsupported_name")
    best = None
    for c in ancestors(kb_cl, parents) | {kb_cl}:
        dc = _distance(tree_cl, c, parents)
        if dc is None:
            continue
        total = _distance(kb_cl, c, parents) + dc
        if best is None or total < best[0]:
            best = (total, c)
    if best is None:
        if tree_leaf_share >= arb_min_share:
            return Adjudication("different_lineage", ident.label, "",
                                "no shared CL ancestor at all" + state_note, ident)
        return Adjudication("out_of_domain", ident.label, "",
                            (f"reference tree out of domain: modal leaf holds "
                             f"{100*tree_leaf_share:.1f}% of cells and shares no CL "
                             f"ancestor with the KB term") + state_note, ident)
    total, common = best
    if total <= relative_max_distance:
        return Adjudication("relative", ident.label, "",
                            f"nearest shared ancestor CL distance {total}"
                            + state_note, ident)
    if tree_leaf_share >= arb_min_share:
        return Adjudication("different_lineage", ident.label, "",
                            f"nearest shared ancestor CL distance {total}"
                            + state_note, ident)
    return Adjudication("out_of_domain", ident.label, "",
                        (f"reference tree out of domain: modal leaf holds "
                         f"{100*tree_leaf_share:.1f}% of cells; nearest shared ancestor "
                         f"CL distance {total}") + state_note, ident)


# --------------------------------------------------------------------------------------
# R5  Split the label vocabulary into two axes
# --------------------------------------------------------------------------------------
STATE_HINTS = ("state", "phenotype", "cell-cycle", "cell cycle", "program")


@dataclass
class LabelAxes:
    cell_type: str
    state: str
    ok: bool
    reason: str

    def as_dict(self) -> dict[str, Any]:
        return {"cell_type": self.cell_type, "state": self.state, "ok": self.ok,
                "reason": self.reason}


def label_axes(name: str, align: Mapping[str, Mapping[str, Any]]) -> LabelAxes:
    """R5 -- every label lives on exactly one of ``cell_type(CL) x state``.

    A state may not occupy the cell-type axis: ``Proliferating`` as a cell type is a
    category error, because a proliferating cell still *is* something.  A state that
    the alignment table binds to a cell type (``Mac_DAM_LAM -> CL:0000235``) supplies
    identity through that row and is kept as a qualifier.

    Three input shapes are accepted because the comparison table produces all three:
    a knowledge-base category name (``Mac_DAM_LAM``), a Cell-Ontology label already on
    the type axis (``macrophage``), and a compound string
    (``macrophage (Mac_DAM_LAM state)``).
    """
    name = (name or "").strip()
    if not name:
        return LabelAxes("", "", True, "empty label (abstention)")
    if name.endswith("state)") and " (" in name:
        base, qual = name[:-1].split(" (", 1)
        return LabelAxes(base.strip(), qual.replace(" state", "").strip(), True,
                         "compound label split into a cell-type axis and a state axis")
    rec = align.get(name) or {}
    status = str(rec.get("status") or "")
    reason = str(rec.get("reason") or "")
    qualifier = str(rec.get("qualifier") or "")
    if status == "mapped" and rec.get("cl_label"):
        note = f"cell-type axis: {rec.get('cl_id')} {rec['cl_label']}"
        state = name if qualifier else ""
        if qualifier:
            note += f"; state qualifier kept: {qualifier}"
        return LabelAxes(str(rec["cl_label"]), state, True, note)
    # A CL label is itself a valid entry on the cell-type axis even though the table is
    # keyed by knowledge-base category names.
    low = name.lower()
    for cat, r in align.items():
        if str(r.get("cl_label") or "").lower() == low:
            return LabelAxes(str(r["cl_label"]), "", True,
                             f"cell-type axis: {r.get('cl_id')} {r['cl_label']} "
                             f"(entry {cat})")
    is_state = any(h in reason.lower() for h in STATE_HINTS)
    if is_state or status == "no_match":
        return LabelAxes("", name, True,
                         f"state axis: {reason or 'no CL term in the alignment table'}")
    return LabelAxes("", name, True, "unplaced label")


def check_label_vocabulary(align: Mapping[str, Mapping[str, Any]],
                           cell_type_axis: Sequence[str]) -> dict[str, Any]:
    """R5 gate -- nothing on the cell-type axis may be a state.

    ``cell_type_axis`` is the list of labels a run actually used as a cell type.
    """
    offenders = []
    for name in cell_type_axis:
        ax = label_axes(str(name), align)
        if not ax.cell_type and ax.state:
            offenders.append({"label": name, "note": ax.reason})
    if offenders:
        raise RuleFailure("R5_STATE_ON_CELLTYPE_AXIS",
                          f"{len(offenders)} state label(s) used as a cell type",
                          {"offenders": offenders})
    return {"n_cell_type_labels": len(list(cell_type_axis)), "accepted": True}


# --------------------------------------------------------------------------------------
# R6  Gene x library decidability
# --------------------------------------------------------------------------------------
@dataclass
class R6Decision:
    gene: str
    library: str
    verdict: str          # usable | mask_capture_deficiency | mask_zero_count_ambiguous
                          # | excluded_sex_linked_control
                          # | undecidable_no_matched_context | undecidable_low_risk_cells
    reason: str
    risk_cells: int = 0
    observed_pct: float = 0.0
    expected_pct: float = 0.0
    lower95_pct: float = 0.0
    max_count: int = 0
    n_ge2: int = 0

    @property
    def masked(self) -> bool:
        return self.verdict.startswith("mask_")

    def as_dict(self) -> dict[str, Any]:
        return {"gene": self.gene, "library": self.library, "verdict": self.verdict,
                "masked": self.masked, "reason": self.reason,
                "risk_cells": self.risk_cells,
                "observed_pct": round(self.observed_pct, 4),
                "expected_pct": round(self.expected_pct, 4),
                "lower95_pct": round(self.lower95_pct, 4),
                "max_count": self.max_count, "n_ge2": self.n_ge2}


# Sex-linked genes are a *technical control*, not a marker dictionary: the round-1
# audit proved sex is perfectly collinear with library in this dataset (2 male /
# 4 female libraries), and XIST's absence in a male donor's library is demography,
# not capture loss.  Verified against the Y-linked partners (RPS4Y1/DDX3Y/EIF1AY/UTY/
# KDM5D), so it needs no per-gene adjudication.
SEX_CONTROL_GENES = frozenset({"XIST", "RPS4Y1", "DDX3Y", "EIF1AY", "UTY", "KDM5D",
                               "TXLNGY", "TMSB4Y", "NLGN4Y"})


def r6_decide(gene: str, library: str, *, risk_cells: int, max_count: int, n_ge2: int,
              observed: float, expected: float, n_other_cells: int,
              alpha: float = 0.05, min_matched_cells: int = 50,
              min_risk_cells: int = 200) -> R6Decision:
    """R6 -- three conjunctive conditions before a gene is called dead in a library.

    1. the comparison happens inside a *matched* compartment with at least
       ``min_matched_cells`` cells on both sides (rare-type artefacts are not capture
       loss);
    2. the other libraries are down-sampled to the target library's depth and the
       gene's detection rate there gives a 95% predictive lower bound ``L``; a gene
       observed below ``L`` is undecidable in that library;
    3. inside the target library ``max count <= 1`` and ``P(>=2) = 0`` over
       ``min_risk_cells`` at-risk cells.

    Condition 3 alone would mask any lowly-expressed gene; condition 1 keeps IGKC out
    (RRD-ERM1 has no B/plasma compartment to match); the sex-control exclusion keeps
    XIST out (male donor).  A gene seen zero times is reported as *ambiguous* between
    "not in this library's feature space" and "captured then lost" -- without the raw
    feature table those two are indistinguishable and neither is biology.
    """
    if gene in SEX_CONTROL_GENES:
        return R6Decision(gene, library, "excluded_sex_linked_control",
                          "sex-linked control gene: absence is donor demography, "
                          "verified by the Y-linked partner panel")
    if risk_cells < min_matched_cells or n_other_cells < min_matched_cells:
        return R6Decision(gene, library, "undecidable_no_matched_context",
                          f"no matched compartment (target {risk_cells}, other "
                          f"{n_other_cells} cells; both need >= {min_matched_cells})",
                          risk_cells=risk_cells, max_count=int(max_count), n_ge2=int(n_ge2))
    se = math.sqrt(max(expected * (1.0 - expected), 0.0) / n_other_cells)
    lower = max(0.0, expected - 1.959963984540054 * se)
    d = R6Decision(gene, library, "usable", "", risk_cells=risk_cells,
                   observed_pct=100.0 * observed, expected_pct=100.0 * expected,
                   lower95_pct=100.0 * lower, max_count=int(max_count), n_ge2=int(n_ge2))
    if risk_cells < min_risk_cells:
        d.verdict = "undecidable_low_risk_cells"
        d.reason = (f"only {risk_cells} cells at risk in the matched compartment "
                    f"(< {min_risk_cells}); too few to call the gene dead")
        return d
    if int(max_count) > 1 or int(n_ge2) != 0:
        d.reason = "condition 3 fails: counts exceed the single-UMI regime"
        return d
    if observed >= lower:
        d.reason = "observed rate is compatible with depth-matched expectation"
        return d
    if observed > 0.0:
        d.verdict = "mask_capture_deficiency"
        d.reason = (f"observed {100*observed:.3f}% < depth-matched 95% lower bound "
                    f"{100*lower:.1f}% while counts are present (max {max_count})")
    else:
        d.verdict = "mask_zero_count_ambiguous"
        d.reason = (f"zero counts inside a matched compartment of {risk_cells} cells "
                    f"against a depth-matched lower bound of {100*lower:.1f}%: "
                    f"capture loss and feature-space absence are indistinguishable "
                    f"without the raw feature table; either way not usable here")
    return d


def label_stability(before: Mapping[str, Any], after: Mapping[str, Any]) -> dict[str, Any]:
    """R6 output -- what did the mask actually change?

    Reported so the rule cannot be sold as "we fixed it": if the label is identical,
    R6's contribution to *this* dataset's labels is exactly zero.
    """
    changed = [k for k in before if before.get(k) != after.get(k)]
    return {"before": dict(before), "after": dict(after),
            "changed_labels": changed, "contribution_to_labels": len(changed)}


# --------------------------------------------------------------------------------------
# R7  Cluster x sample confounding (reporting layer only)
# --------------------------------------------------------------------------------------
def hill_numbers(sample_counts: Mapping[str, int], min_donor_cells: int = 20
                 ) -> tuple[float, dict[str, int]]:
    """Hill N2 = 1 / sum(p_s^2) over donors contributing >= ``min_donor_cells``."""
    kept = {str(k): int(v) for k, v in sample_counts.items()
            if int(v) >= int(min_donor_cells)}
    total = sum(kept.values())
    if not total:
        return 0.0, kept
    h = 1.0 / sum((v / total) ** 2 for v in kept.values())
    return h, kept


def claim_scope_from_n2(n2: float) -> str:
    if n2 < 2.0:
        return "donor_bound"
    if n2 < 3.0:
        return "donor_limited"
    return "cross_sample_supported"


def bh_adjust(pvals: Sequence[float]) -> list[float]:
    """Benjamini-Hochberg q-values (monotone, capped at 1)."""
    n = len(pvals)
    if not n:
        return []
    order = sorted(range(n), key=lambda i: pvals[i])
    q = [1.0] * n
    prev = 1.0
    for rank, idx in enumerate(reversed(order), start=1):
        i = n - rank + 1
        val = pvals[idx] * n / i
        prev = min(prev, val)
        q[idx] = min(prev, 1.0)
    return q


def r7_cluster_sample(cluster: str, sample_counts: Mapping[str, int],
                      total_by_sample: Mapping[str, int], total_cells: int,
                      *, min_donor_cells: int = 20, q_threshold: float = 0.01
                      ) -> dict[str, Any]:
    """R7 -- report the claim scope of a cluster; never veto a name, never touch the
    denominator.

    For every (cluster, sample) pair the enrichment is a hypergeometric upper tail;
    q-values are BH-adjusted over all tested pairs of the board (the caller passes the
    full list through :func:`bh_adjust`).  ``claim_scope`` comes from Hill N2 over
    donors with at least ``min_donor_cells`` cells.

    Round-2 lesson: the earlier hard threshold (max single-sample share >= 0.80) missed
    C01 (share 0.76, N2 1.62) entirely.  Hill N2 has no such blind spot and costs
    nothing to report.
    """
    from scipy.stats import hypergeom

    n_cluster = int(sum(int(v) for v in sample_counts.values()))
    enriched: list[dict[str, Any]] = []
    for s, k in sorted(sample_counts.items(), key=lambda kv: -int(kv[1])):
        k = int(k)
        if not k:
            continue
        K = int(total_by_sample.get(s, 0))
        p = float(hypergeom.sf(k - 1, int(total_cells), K, n_cluster))
        enriched.append({"sample": str(s), "n": k, "p": p})
    n2, kept = hill_numbers(sample_counts, min_donor_cells)
    scope = claim_scope_from_n2(n2)
    top_share = (max((v / n_cluster) for v in sample_counts.values())
                 if n_cluster else 0.0)
    return {"cluster": str(cluster), "n_cells": n_cluster,
            "max_sample_share": round(top_share, 4),
            "donors_kept": len(kept), "hill_n2": round(n2, 3),
            "claim_scope": scope, "enriched_pairs": enriched,
            "min_p": min((e["p"] for e in enriched), default=1.0),
            "q_threshold": q_threshold,
            "veto": False, "denominator_effect": "none"}


# --------------------------------------------------------------------------------------
# Inventory / self-test entry point
# --------------------------------------------------------------------------------------
RULES = {
    "A1": "denominator integrity: exclusions must cite doublet/low_quality/empty",
    "A2.1": "sub-cluster children sum to the parent cluster",
    "A2.2": "per-sample claims are recomputed, not asserted",
    "A2.3": "down-sampled detection is monotone non-increasing (assertion in code)",
    "A2.4": "co-detection contingency margins close",
    "A3": "audit unit is marker-defined, never a set difference of cluster labels",
    "R1": "top-1 needs n_shared>=3, panel coverage>=20%, margin over top-2",
    "R2": "ancestor != agreement: over-specific labels are downgraded (under_specified)",
    "R5": "label vocabulary splits into cell_type(CL) x state; states stay off the type axis",
    "R6": "gene x library decidability (matched compartment + depth-matched lower bound)",
    "R7": "cluster x sample claim scope (hypergeometric + BH + Hill N2), reporting only",
}


def main(argv: Sequence[str] | None = None) -> int:
    import argparse
    import subprocess
    import sys
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--list", action="store_true", help="print the rule inventory")
    ap.add_argument("--selftest", action="store_true",
                    help="run both-direction tests (must-fire and must-not-fire)")
    args = ap.parse_args(argv)
    if args.list or not args.selftest:
        for code, desc in RULES.items():
            print(f"{code:5s} {desc}")
        if not args.selftest:
            return 0
    test = Path(__file__).with_name("test_qc_rules.py")
    return subprocess.call([sys.executable, str(test)])


if __name__ == "__main__":
    raise SystemExit(main())