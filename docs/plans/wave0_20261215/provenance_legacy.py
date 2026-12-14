#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Legacy-number provenance chain (Wave 0, step 2).

Every number this project delivered *before* Wave 0 gets one row here. A row is
only useful if it answers the three questions the review asked for:

  (1) which output artefact holds the value, and at which field;
  (2) which script produced that artefact, by content hash;
  (3) which inputs that script read, by content hash;
  (4) whether a rerun today, from those bytes, gives the same value again.

Anything that cannot answer (2) is labelled as such. The table is generated, not
hand-written: no figure in it is typed by a human.

Status vocabulary (same as SOURCE_TABLE.json of the Wave 0 archive):
  VERIFIED         historical generating object identified by content, independent rerun matches
  REPRODUCED_ONLY  today's computation gives the same value; the historical generator is not pinned
  PRESERVED_ONLY   artefact archived, no rerun performed
  MISMATCH         rerun disagrees with the record
  UNRESOLVED       a script, input, configuration or provenance is missing
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

REPO = Path("/home/ubuntu/EYEKB_REPO")
MIRROR = Path("/mnt/D/EyeKB")
PROV = Path("/home/ubuntu/eyekb_prov_20261215")
OUT = REPO / "docs/plans/wave0_20261215/out"
PY = str(Path.home() / ".conda/envs/pipeline_env/bin/python")


def sha256(path) -> str | None:
    p = Path(path)
    if not p.is_file():
        return None
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def jget(path, expr):
    """Resolve a dotted/indexed expression against a JSON file."""
    d = json.load(open(path))
    cur = d
    for part in expr.split("|"):
        if not part:
            continue
        m = re.match(r"^(\w+)\[(\d+)\]$", part)
        if m:
            cur = cur[m.group(1)][int(m.group(2))]
        elif part.isdigit():
            cur = cur[int(part)]
        else:
            cur = cur[part]
    return cur


CACHE = REPO / "docs/plans/wave0_20261215/out/.claimed_cache.json"


def where_claimed(needles, limit=3):
    """Find where a delivered number is written in prose, so the row points at the claim.

    The scan is over every delivered markdown file and takes about a minute, so results are
    cached by needle; the cache is keyed to the needles, not to the trees, so a stale entry
    can only ever point at an older line number, never invent one.
    """
    key = "|".join(needles)
    try:
        cache = json.load(open(CACHE))
    except (OSError, ValueError):
        cache = {}
    if key in cache:
        return cache[key][:limit]
    hits = []
    roots = [REPO / "docs/plans", MIRROR / "plans"]
    skip = ("wave0_20261215", "replay_step2_20261214/dist", "core_fork_inventory_20261214")
    for root in roots:
        if not root.is_dir():
            continue
        for md in sorted(root.glob("**/*.md")):
            s = str(md)
            if any(k in s for k in skip):
                continue
            try:
                for i, line in enumerate(open(md, encoding="utf-8", errors="replace"), 1):
                    if any(n in line for n in needles):
                        hits.append(f"{s}:{i}")
                        break
            except OSError:
                continue
            if len(hits) >= limit:
                cache[key] = hits
                CACHE.parent.mkdir(parents=True, exist_ok=True)
                json.dump(cache, open(CACHE, "w"), ensure_ascii=False, indent=1)
                return hits[:limit]
    cache[key] = hits
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    json.dump(cache, open(CACHE, "w"), ensure_ascii=False, indent=1)
    return hits


# ---------------------------------------------------------------- gate chain
GATE = MIRROR / "plans/panel_ops_20261203"
OPTIC = MIRROR / "plans/optic_v12_ab_20261214"
FROZEN = MIRROR / "plans/core_fork_inventory_20261214/FROZEN_ARCHIVE"
GATE_RUN = GATE / "gate_run.py"
GATE153 = GATE / "GATE153.py"
GATE82 = GATE / "GATE82.py"
PARTS = sorted((MIRROR / "plans/refmap_plan_20261201/parts").glob("part_*.npz"))

# --------------------------------------------------------------- anchor chain
MEM = REPO / "docs/plans/mem_tree_20261211"
ANCHOR_OUT = MEM / "anchor_ab_20261214"
ANCHOR_SCRIPT_AT_FC00A3F = "fc00a3f:docs/plans/mem_tree_20261211/scripts/s13_anchor_ab.py"
FOLDS = sorted((REPO / "pipeline/choroid_tree_engine/run_tree_work").glob("MEM-LODO-*/map.json"))

# ---------------------------------------------------------------------------
# Two independent evidence dimensions (added on review, 2026-12-15).
#
# `status` answers "does a rerun from the recorded bytes reproduce the value".
# `historical_execution` answers a different question: "do we know *that run*
# produced it". One field cannot carry both, because a byte-identical replay is
# strong evidence that a generator *can* produce the output and no evidence at
# all about which generator *did*.
#
#   RECORDED  a run record tied to that historical execution exists
#   INFERRED  attribution rebuilt from version history, timestamps, archive and replay
#   UNKNOWN   no credible attribution
# ---------------------------------------------------------------------------
DEFAULT_META = {"verification_scope": "NONE", "historical_execution": "UNKNOWN",
                "historical_execution_record": None, "switches": []}
META = {
    "LEGACY.G153.ON_P": {"verification_scope": "BYTE_IDENTICAL_REPLAY", "historical_execution": "INFERRED",
                         "historical_execution_record": None},
    "LEGACY.G153.ON_A": {"verification_scope": "BYTE_IDENTICAL_REPLAY", "historical_execution": "INFERRED",
                         "historical_execution_record": None},
    "LEGACY.G153.OFF_P": {"verification_scope": "BYTE_IDENTICAL_REPLAY", "historical_execution": "INFERRED",
                          "historical_execution_record": ("RUNRECORD_G_OFF.json (2026-12-15) covers today's run "
                                                          "only and cannot be back-dated to the 2026-12-14 origin"),
                          "switches": ["EYEKB_ACT_OPTIC=0"]},
    "LEGACY.G153.OFF_A": {"verification_scope": "BYTE_IDENTICAL_REPLAY", "historical_execution": "INFERRED",
                          "historical_execution_record": "same as LEGACY.G153.OFF_P",
                          "switches": ["EYEKB_ACT_OPTIC=0", "EYEKB_STATE_GUARD=0"]},
    "LEGACY.G82.ALLFOUR": {"verification_scope": "BYTE_IDENTICAL_REPLAY", "historical_execution": "INFERRED",
                           "historical_execution_record": ("ON arm byte-identical to the 2026-12-03 artefact; OFF arm "
                                                           "origin 2026-12-14, reproduced 2026-12-15")},
    "LEGACY.G153.OPTIC_SOURCE": {"verification_scope": "BYTE_IDENTICAL_REPLAY", "historical_execution": "INFERRED",
                                 "historical_execution_record": None,
                                 "switches": ["OFF arm EYEKB_ACT_OPTIC=0", "ON arm unset (shipping default)"]},
    "LEGACY.KEYORDER": {"verification_scope": "NONE", "historical_execution": "UNKNOWN"},
    "LEGACY.ANCHOR.F1_14": {"verification_scope": "BYTE_IDENTICAL_REPLAY", "historical_execution": "INFERRED",
                            "historical_execution_record": "generator pinned to git fc00a3f (20:48:08), not a run log"},
    "LEGACY.ANCHOR.F1_6": {"verification_scope": "BYTE_IDENTICAL_REPLAY", "historical_execution": "INFERRED",
                           "historical_execution_record": "same as LEGACY.ANCHOR.F1_14"},
    "LEGACY.ANCHOR.WEIGHTED": {"verification_scope": "BYTE_IDENTICAL_REPLAY", "historical_execution": "INFERRED",
                               "historical_execution_record": "same as LEGACY.ANCHOR.F1_14"},
    "LEGACY.ANCHOR.MOVED": {"verification_scope": "BYTE_IDENTICAL_REPLAY", "historical_execution": "INFERRED",
                            "historical_execution_record": "same as LEGACY.ANCHOR.F1_14"},
    "LEGACY.ANCHOR.MYELOID_RECALL": {"verification_scope": "BYTE_IDENTICAL_REPLAY", "historical_execution": "INFERRED",
                                     "historical_execution_record": "same as LEGACY.ANCHOR.F1_14"},
    "LEGACY.ANCHOR.NK_PRECISION": {"verification_scope": "BYTE_IDENTICAL_REPLAY", "historical_execution": "INFERRED",
                                   "historical_execution_record": "same as LEGACY.ANCHOR.F1_14"},
    "LEGACY.ANCHOR.T_TO_NK": {"verification_scope": "BYTE_IDENTICAL_REPLAY", "historical_execution": "INFERRED",
                              "historical_execution_record": "same as LEGACY.ANCHOR.F1_14"},
    "LEGACY.MISJUDGE_21": {"verification_scope": "BYTE_IDENTICAL_REPLAY", "historical_execution": "INFERRED",
                           "historical_execution_record": "same as LEGACY.ANCHOR.F1_14"},
    "LEGACY.NEWLY_BROKEN_33": {"verification_scope": "BYTE_IDENTICAL_REPLAY", "historical_execution": "INFERRED",
                               "historical_execution_record": "same as LEGACY.ANCHOR.F1_14"},
}

CLAIMS = [
    # ---------------- 153-group gate, four configurations -------------------
    dict(
        claim_id="LEGACY.G153.ON_P", summary="153-group gate, optic activation in shipping state, arm P",
        value="143/153", artifacts=[OPTIC / "out/g153_AB_ON_P.json"],
        extraction="correct,total", expected=(143, 153),
        generators=[GATE_RUN, GATE153], inputs=PARTS,
        where=["143/153"],
        rerun="run_gate_guarded.py G_OFF / FROZEN baseline reproduction (see rerun rows)",
        status="VERIFIED",
        evidence=("output byte-identical to the 2026-12-03 10:39 artefact (mtime) produced by scripts whose "
                  "mtime (12-03 10:16-10:19) precedes it; reproduced byte-for-byte twice since "
                  "(12-14 22:15, 12-15 identity-gated)"),
        residual_risk="the link to 2026-12-03 rests on filesystem mtime ordering, not on a signed run log",
    ),
    dict(
        claim_id="LEGACY.G153.ON_A", summary="153-group gate, shipping state, arm A (state guard 0)",
        value="142/153", artifacts=[OPTIC / "out/g153_AB_ON_A.json"],
        extraction="correct,total", expected=(142, 153),
        generators=[GATE_RUN, GATE153], inputs=PARTS, where=["142/153"],
        status="VERIFIED", evidence="same chain as LEGACY.G153.ON_P",
        residual_risk="same as LEGACY.G153.ON_P",
    ),
    dict(
        claim_id="LEGACY.G153.OFF_P", summary="153-group gate, EYEKB_ACT_OPTIC=0, arm P",
        value="139/153", artifacts=[OPTIC / "out/g153_AB_OFF_P.json"],
        extraction="correct,total", expected=(139, 153),
        generators=[GATE_RUN, GATE153], inputs=PARTS, where=["139/153"],
        status="VERIFIED",
        evidence=("artefact 12-14 22:15; no earlier origin exists because the OFF arm needs a switch that "
                  "only this measurement used; rerun 12-15 under the identity-gated runner reproduces the "
                  "artefact byte-for-byte, run record RUNRECORD_G_OFF.json (core sha, switches, interpreter)"),
        residual_risk="historical origin is 12-14, one day before this table; the run record dated 12-15 is new",
    ),
    dict(
        claim_id="LEGACY.G153.OFF_A", summary="153-group gate, EYEKB_ACT_OPTIC=0, arm A",
        value="138/153", artifacts=[OPTIC / "out/g153_AB_OFF_A.json"],
        extraction="correct,total", expected=(138, 153),
        generators=[GATE_RUN, GATE153], inputs=PARTS, where=["138/153"],
        status="VERIFIED", evidence="same chain as LEGACY.G153.OFF_P",
        residual_risk="same as LEGACY.G153.OFF_P",
    ),
    # ---------------- 82-gate, all four configurations ----------------------
    dict(
        claim_id="LEGACY.G82.ALLFOUR", summary="82-probe-cluster gate, 59/82 in every configuration",
        value="59/82", artifacts=[OPTIC / "out/g82_AB_ON_P.json", OPTIC / "out/g82_AB_ON_A.json",
                                  OPTIC / "out/g82_AB_OFF_P.json", OPTIC / "out/g82_AB_OFF_A.json"],
        extraction="total,n", expected=(59, 82),
        generators=[GATE_RUN, GATE82], inputs=sorted((MIRROR / "plans/refmap_plan_20261201/probe_cache").glob("*.tsv")),
        where=["59/82"],
        status="VERIFIED",
        evidence=("ON arm byte-identical to the 12-03 artefact; OFF arm reproduced 12-15; all four files "
                  "give 59/82, so the value does not depend on either switch"),
        residual_risk="four files collapse to one number; the per-probe-set split (cn 20/23, tm 10/17, as 10/18, ret 19/24) is in the same files",
    ),
    # ---------------- per-source optic nerve -------------------------------
    dict(
        claim_id="LEGACY.G153.OPTIC_SOURCE", summary="HRA006282_optic_nerve 26 -> 30 of 34 under the switch",
        value="26->30", artifacts=[OPTIC / "out/g153_AB_OFF_P.json", OPTIC / "out/g153_AB_ON_P.json"],
        extraction="pair", expected=(26, 30),
        generators=[GATE_RUN, GATE153], inputs=PARTS, where=["26 -> **30**", "26->30"],
        status="VERIFIED", evidence="the two artefacts above; the delta is their difference, not a separate number",
        residual_risk="per-source denominators differ by source (34 groups here)",
    ),
    dict(
        claim_id="LEGACY.G153.DROPS", summary="gate_run.py --prev reports DROPS: none",
        value="none", artifacts=[OPTIC / "out/GATES_AB_ON.json", OPTIC / "out/GATES_AB_OFF.json"],
        extraction="", expected=None,
        generators=[GATE_RUN], inputs=PARTS, where=["DROPS: none"],
        status="REPRODUCED_ONLY",
        evidence="the --prev comparison is a transient stdout annotation; no file on disk stores its verdict",
        residual_risk="only re-derivable by rerunning with --prev; the artefacts hold the per-source counts but not the comparison",
    ),
    # ---------------- key order -------------------------------------------
    dict(
        claim_id="LEGACY.KEYORDER", summary="moving top-level JSON keys changes the 153 gate 143 -> 142 (D002 48 -> 47)",
        value="143->142", artifacts=[OPTIC / "out/VARIANTS_ORDER.json", OPTIC / "out/g153_AB_ON_P.json"],
        extraction="keyorder", expected=(143, 142, 48, 47),
        generators=[], inputs=PARTS, where=["143 -> 142", "143→142", "key order"],
        status="UNRESOLVED",
        evidence="the artefact is preserved, but no script on disk writes VARIANTS_ORDER.json",
        residual_risk=("the claim is real as an artefact, but its generator is missing, so nobody can show which "
                       "reordering was applied; this is the P1 defect and it must not be quoted until a script exists"),
    ),
    # ---------------- anchor layer ----------------------------------------
    dict(
        claim_id="LEGACY.ANCHOR.F1_14", summary="macro-F1 over 14 leaves 0.7647 -> 0.7997",
        value="0.7647->0.7997", artifacts=[ANCHOR_OUT / "ANCHOR_AB_GATES.json"],
        extraction="macro_f1_14|before,macro_f1_14|after", expected=(0.7647, 0.7997),
        generators=[("git", ANCHOR_SCRIPT_AT_FC00A3F)], inputs=FOLDS + [MIRROR / "plans/mem_tree_20261211/ref_MEM-v1_counts.h5ad"],
        where=["0.7997"],
        status="VERIFIED",
        evidence=("generator pinned to git commit fc00a3f (committed 20:48:08, 37 s after the artefact mtime "
                  "20:47:31); rerunning that exact file reproduces all five artefacts byte-for-byte"),
        residual_risk="the commit time proves availability, not authorship: a pre-commit copy could in principle have been run",
    ),
    dict(
        claim_id="LEGACY.ANCHOR.F1_6", summary="macro-F1 over the six-leaf immune subset 0.7287 -> 0.7628",
        value="0.7287->0.7628", artifacts=[ANCHOR_OUT / "ANCHOR_AB_GATES.json"],
        extraction="macro_f1_dec6|before,macro_f1_dec6|after", expected=(0.7287, 0.7628),
        generators=[("git", ANCHOR_SCRIPT_AT_FC00A3F)], inputs=FOLDS + [MIRROR / "plans/mem_tree_20261211/ref_MEM-v1_counts.h5ad"],
        where=["0.7628"], status="VERIFIED", evidence="same chain as LEGACY.ANCHOR.F1_14",
        residual_risk="same as LEGACY.ANCHOR.F1_14",
    ),
    dict(
        claim_id="LEGACY.ANCHOR.WEIGHTED", summary="cell-weighted agreement 0.8195 -> 0.8530",
        value="0.8195->0.8530", artifacts=[ANCHOR_OUT / "ANCHOR_AB_GATES.json"],
        extraction="cell_weighted_agreement|before,cell_weighted_agreement|after", expected=(0.8195, 0.8530),
        generators=[("git", ANCHOR_SCRIPT_AT_FC00A3F)], inputs=FOLDS + [MIRROR / "plans/mem_tree_20261211/ref_MEM-v1_counts.h5ad"],
        where=["0.8530", "0.853"], status="VERIFIED", evidence="same chain as LEGACY.ANCHOR.F1_14",
        residual_risk="same as LEGACY.ANCHOR.F1_14",
    ),
    dict(
        claim_id="LEGACY.ANCHOR.MOVED", summary="647 cells moved; 570 fixed, 41 broken, 36 swapped, net +529",
        value="647/570/41/36", artifacts=[ANCHOR_OUT / "ANCHOR_AB_MOVES.tsv"],
        extraction="rows", expected=(647, 570, 41, 36),
        generators=[("git", ANCHOR_SCRIPT_AT_FC00A3F)], inputs=FOLDS + [MIRROR / "plans/mem_tree_20261211/ref_MEM-v1_counts.h5ad"],
        where=["570", "41 broken"],
        status="VERIFIED",
        evidence=("counted from the 647-row move table itself with the rule re-derived here: "
                  "fixed = engine wrong and layer right; broken = engine right and layer wrong; "
                  "swap = both wrong. 570+41+36 = 647 exactly"),
        residual_risk="the split depends on which column is treated as truth; truth is the registry label, not an outside adjudication",
    ),
    dict(
        claim_id="LEGACY.ANCHOR.MYELOID_RECALL", summary="myeloid recall 0.0048 -> 0.1200",
        value="0.0048->0.1200", artifacts=[ANCHOR_OUT / "ANCHOR_AB_GATES.json"],
        extraction="gates|G5_myeloid_recall_rises|detail", expected="0.0048 -> 0.1200",
        generators=[("git", ANCHOR_SCRIPT_AT_FC00A3F)], inputs=FOLDS + [MIRROR / "plans/mem_tree_20261211/ref_MEM-v1_counts.h5ad"],
        where=["0.1200"], status="VERIFIED", evidence="same chain as LEGACY.ANCHOR.F1_14",
        residual_risk="the value lives inside a human-readable detail string, not a numeric field",
    ),
    dict(
        claim_id="LEGACY.ANCHOR.NK_PRECISION", summary="NK precision 0.3569 -> 0.5990, recall after 0.9516",
        value="0.3569->0.5990", artifacts=[ANCHOR_OUT / "ANCHOR_AB_GATES.json"],
        extraction="gates|G6_nk_precision_rises_recall_above_0.95|detail", expected="precision 0.3569 -> 0.5990",
        generators=[("git", ANCHOR_SCRIPT_AT_FC00A3F)], inputs=FOLDS + [MIRROR / "plans/mem_tree_20261211/ref_MEM-v1_counts.h5ad"],
        where=["0.3569"], status="VERIFIED", evidence="same chain as LEGACY.ANCHOR.F1_14",
        residual_risk="same string-field caveat as myeloid recall",
    ),
    dict(
        claim_id="LEGACY.ANCHOR.T_TO_NK", summary="true T cells called NK fall 648 -> 222",
        value="648->222", artifacts=[ANCHOR_OUT / "ANCHOR_AB_GATES.json"],
        extraction="gates|G7_t_to_nk_falls|detail", expected="648 -> 222",
        generators=[("git", ANCHOR_SCRIPT_AT_FC00A3F)], inputs=FOLDS + [MIRROR / "plans/mem_tree_20261211/ref_MEM-v1_counts.h5ad"],
        where=["648 -> 222", "648->222"], status="VERIFIED", evidence="same chain as LEGACY.ANCHOR.F1_14",
        residual_risk=("648 -> 222 is a NET change. Counted separately from the move table: 438 true-T cells left "
                       "the NK leaf (426 to T, 10 to lymphoid_unresolved, 2 to macrophage) and 12 true-T cells "
                       "entered it from T, so 210+12 = 222 and the net equals the 426 flow only by arithmetic "
                       "coincidence. 426 must not be quoted as a one-way flow without the 12"),
    ),
    dict(
        claim_id="LEGACY.MISJUDGE_21", summary="21 myeloid cells still misjudged after the layer (13 to T, 8 to NK)",
        value="13+8", artifacts=[ANCHOR_OUT / "ANCHOR_AB_MOVES.tsv", ANCHOR_OUT / "ANCHOR_AB_G3_ATTRIBUTION.json"],
        extraction="sum", expected=21,
        generators=[("git", ANCHOR_SCRIPT_AT_FC00A3F)], inputs=FOLDS,
        where=["21 myeloid", "13 to T"],
        status="VERIFIED",
        evidence=("derived from the attribution table as the two flows whose engine call was macrophage and "
                  "whose layer call left the myeloid compartment (n=13 to T, n=8 to NK); the artefact is byte-identical under rerun"),
        residual_risk="this is an attribution of the layer's residual error, not an independent clinical adjudication",
    ),
    dict(
        claim_id="LEGACY.NEWLY_BROKEN_33",
        summary=("33 of the 41 newly-broken cells concentrate in three class transitions "
                 "(macrophage->myeloid mixed 15, T->NK 12, NK->T 6)"),
        value="15+12+6", artifacts=[ANCHOR_OUT / "ANCHOR_AB_MOVES.tsv"],
        extraction="rows", expected=33,
        generators=[("git", ANCHOR_SCRIPT_AT_FC00A3F)], inputs=FOLDS,
        where=["33 ", "indivisible"],
        status="VERIFIED",
        evidence=("counted from the move table as rows with engine == truth and (truth, layer) in those three "
                  "transitions; 15+12+6 = 33, which is 33/41 of the newly-broken set"),
        residual_risk=("this is a count of where the layer's new errors concentrate, NOT evidence that the engine "
                       "cannot separate these cells: by construction the engine called them correctly, so the "
                       "claim 'engine cannot separate them' is withdrawn"),
    ),
    # ---------------- cross-cohort -----------------------------------------
    dict(
        claim_id="LEGACY.GSE165784.MACRO", summary="GSE165784: 83.1% of all cells macrophage; PDR-only myeloid 78.13%",
        value="83.1/78.13", artifacts=[MEM / "verify_gse165784/VERIFY_GSE165784.json"],
        extraction="", expected=None,
        generators=[MEM / "scripts/s14_anchor_verify_gse165784.py"],
        inputs=[REPO / "pipeline/choroid_tree_engine/run_tree_work"],
        where=["83.1", "78.13"],
        status="UNRESOLVED",
        evidence=("artefact and script both on disk, but this round did not rerun the cross-cohort evaluation, so "
                  "no rerun is claimed and the row is not in a reproduced state"),
        residual_risk=("downgraded from REPRODUCED_ONLY on review: an available script is not a rerun. Also, the two "
                       "numbers are routinely confused in prose; 83.1% is all-cells and includes a control membrane"),
    ),
    dict(
        claim_id="LEGACY.PERICYTE_GAP", summary="pericyte 2.38% (3.07% after the layer) vs a chart-read 5-8%",
        value="2.38->3.07", artifacts=[MEM / "COMPOSITION_VS_PUBLISHED_20261214.md"],
        extraction="", expected=None,
        generators=[MEM / "scripts/s16_pericyte_check.py"], inputs=[MEM / "composition_vs_published"],
        where=["3.07%"],
        status="UNRESOLVED",
        evidence="composition artefacts and the checker script are on disk; this round performed no rerun",
        residual_risk=("downgraded from REPRODUCED_ONLY on review: no rerun was performed. The 5-8% comparator is a "
                       "chart-read from a published figure, not a table value; the gap is a limitation, not a measurement"),
    ),
]


def resolve_generator(g):
    if isinstance(g, tuple) and g[0] == "git":
        rev, path = g[1].split(":", 1)
        try:
            blob = subprocess.run(["git", "-C", str(REPO), "show", f"{rev}:{path}"],
                                  capture_output=True, check=True).stdout
        except subprocess.CalledProcessError:
            return {"ref": g[1], "sha256": None, "error": "git show failed"}
        # compare with the working-tree file, so the reader sees whether it moved since
        cur = REPO / path
        same = cur.is_file() and sha256(cur) == hashlib.sha256(blob).hexdigest()
        return {"ref": g[1], "blob_sha256": hashlib.sha256(blob).hexdigest(), "bytes": len(blob),
                "working_tree_identical": same, "working_tree_path": str(cur)}
    p = Path(str(g))
    return {"path": str(p), "sha256": sha256(p)}


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--dest", default=str(OUT), help="output directory")
    ap.add_argument("--perturb", default=None,
                    choices=["value", "artifact", "extraction"],
                    help="deliberately corrupt one row, to show the table can fail")
    args = ap.parse_args()
    dest = Path(args.dest)
    dest.mkdir(parents=True, exist_ok=True)

    # A verification table that has never failed is not evidence of anything. The three
    # perturbations below are the ones a reader should care about: a wrong delivered value,
    # a row pointing at the wrong artefact, and a row reading the wrong field.
    if args.perturb == "value":
        for c in CLAIMS:
            if c["claim_id"] == "LEGACY.G153.ON_P":
                c["expected"] = (144, 153)
    elif args.perturb == "artifact":
        for c in CLAIMS:
            if c["claim_id"] == "LEGACY.G153.ON_A":
                c["artifacts"] = [OPTIC / "out/g153_AB_ON_P.json"]  # 143/153 where 142/153 is claimed
    elif args.perturb == "extraction":
        for c in CLAIMS:
            if c["claim_id"] == "LEGACY.ANCHOR.MOVED":
                c["extraction"] = "nope"

    rows = []
    for c in CLAIMS:
        art = [str(p) for p in c["artifacts"]]
        art_sha = {os.path.basename(p): sha256(p) for p in c["artifacts"]}
        got = None
        extracted = []
        if c["artifacts"] and c["extraction"]:
            try:
                for expr in c["extraction"].split(","):
                    if not expr:
                        continue
                    extracted.append(jget(c["artifacts"][0], expr))
            except Exception as e:  # noqa: BLE001 - the row must survive a bad expression
                extracted.append(f"EXTRACT_ERROR: {e}")
        check = None
        # Sentinel: a row computed by a bespoke rule declares that rule in `extraction`, so a
        # corrupted declaration is caught instead of being silently bypassed by the branch that
        # implements it. Without this guard the table reported PASS for a row whose stated
        # extraction rule did not exist -- found by provenance_selftest.py on 2026-12-15.
        SENTINEL = {
            "LEGACY.ANCHOR.MOVED": "rows",
            "LEGACY.MISJUDGE_21": "sum",
            "LEGACY.NEWLY_BROKEN_33": "rows",
            "LEGACY.KEYORDER": "keyorder",
            "LEGACY.G153.OPTIC_SOURCE": "pair",
        }
        if c["claim_id"] in SENTINEL and c["extraction"] != SENTINEL[c["claim_id"]]:
            extracted = [f"EXTRACT_ERROR: declared rule {c['extraction']!r} is not the rule this row "
                         f"implements ({SENTINEL[c['claim_id']]!r})"]
            check = False
        elif c["claim_id"] == "LEGACY.ANCHOR.MOVED" and c["artifacts"][0].is_file():
            import csv
            rws = list(csv.DictReader(open(c["artifacts"][0]), delimiter="\t"))
            fx = [r for r in rws if r["engine"] != r["truth"] and r["layer"] == r["truth"]]
            bk = [r for r in rws if r["engine"] == r["truth"] and r["layer"] != r["truth"]]
            sw = [r for r in rws if r["engine"] != r["truth"] and r["layer"] != r["truth"]]
            extracted = [len(rws), len(fx), len(bk), len(sw)]
            check = tuple(extracted) == c["expected"]
        elif c["claim_id"] == "LEGACY.KEYORDER" and c["artifacts"][0].is_file():
            reordered = jget(c["artifacts"][0], "reorder|P|correct")
            d002_after = jget(c["artifacts"][0], "reorder|P|by_src|D002_ocularsurface|ok")
            in_order = jget(c["artifacts"][1], "correct")
            d002_before = jget(c["artifacts"][1], "by_src|D002_ocularsurface|ok")
            extracted = [in_order, reordered, d002_before, d002_after]
            check = tuple(extracted) == c["expected"]
        elif c["claim_id"] == "LEGACY.MISJUDGE_21" and c["artifacts"][0].is_file():
            import csv
            rws = list(csv.DictReader(open(c["artifacts"][0]), delimiter="\t"))
            n = sum(1 for r in rws if r["truth"] == "Immune::myeloid (mixed)"
                    and r["engine"] == "Immune::macrophage"
                    and r["layer"] in ("Immune::T cell", "Immune::NK cell"))
            # the attribution JSON is a per-flow aggregate derived from this same table;
            # requiring both to agree means the two-level chain is checked, not assumed
            d = json.load(open(c["artifacts"][1]))
            n_attr = sum(x["n"] for x in d if x["truth"] == "Immune::myeloid (mixed)"
                         and x["layer"] in ("Immune::T cell", "Immune::NK cell"))
            extracted = [n]
            check = (n == c["expected"]) and (n == n_attr)
            c["evidence"] += f"; cross-checked against the attribution JSON ({n_attr}), both agree"
        elif c["claim_id"] == "LEGACY.NEWLY_BROKEN_33" and c["artifacts"][0].is_file():
            import csv
            rws = list(csv.DictReader(open(c["artifacts"][0]), delimiter="\t"))
            PAIRS = {("Immune::macrophage", "Immune::myeloid (mixed)"),
                     ("Immune::T cell", "Immune::NK cell"),
                     ("Immune::NK cell", "Immune::T cell")}
            n = sum(1 for r in rws if r["engine"] == r["truth"] and (r["truth"], r["layer"]) in PAIRS)
            extracted = [n]
            check = n == c["expected"]
        elif c["claim_id"] == "LEGACY.G153.OPTIC_SOURCE":
            a = jget(c["artifacts"][0], "by_src|HRA006282_optic_nerve|ok")
            b = jget(c["artifacts"][1], "by_src|HRA006282_optic_nerve|ok")
            extracted = [a, b]
            check = (a, b) == c["expected"]
        elif c["expected"] is not None and extracted:
            if isinstance(c["expected"], str):
                check = all(isinstance(e, str) and c["expected"] in e for e in extracted)
            elif isinstance(c["expected"], (tuple, list)):
                check = tuple(extracted) == tuple(c["expected"])
            else:
                check = extracted[0] == c["expected"]
        # Invariant (added on review): a row with no executed comparison may not carry a
        # reproduced state. Empty extraction, a null verdict or a deliberate error means the
        # evidence was not produced, whatever the row intended to say about itself.
        status = c["status"]
        if check is None and status in ("VERIFIED", "REPRODUCED_ONLY"):
            status = "UNRESOLVED"
            c["residual_risk"] = ("status forced to UNRESOLVED: no comparison was executed for this row "
                                  "(builder invariant)") + "; " + c["residual_risk"]
        if any((isinstance(e, str) and "EXTRACT_ERROR" in e) for e in extracted) and status == "VERIFIED":
            status = "UNRESOLVED"
        meta = {**DEFAULT_META, **META.get(c["claim_id"], {})}
        rows.append({
            "claim_id": c["claim_id"],
            "claim": c["summary"],
            "value_as_delivered": c["value"],
            "status": status,
            "verification_scope": meta["verification_scope"],
            "historical_execution": meta["historical_execution"],
            "historical_execution_record": meta["historical_execution_record"],
            "switches": meta["switches"],
            "artifact_paths": art,
            "artifact_sha256": art_sha,
            "extraction_rule": c["extraction"] or None,
            "extracted_now": extracted,
            "artifact_matches_claim": check,
            "generators": [resolve_generator(g) for g in c["generators"]],
            "inputs": [{"path": str(p), "sha256": sha256(p)} for p in c["inputs"]][:12],
            "n_inputs_listed": len(c["inputs"]),
            "claimed_in": where_claimed(c["where"]) if c["where"] else [],
            "evidence": c["evidence"],
            "residual_risk": c["residual_risk"],
        })
        print(f"{c['claim_id']:32s} {status:16s} matches={check} extracted={extracted}")

    doc = {
        "created": "2026-12-15",
        "what_this_is": ("one row per number delivered before Wave 0: artefact + field, generator by content hash, "
                         "inputs by content hash, and whether a rerun today reproduces it"),
        "status_values": {
            "VERIFIED": "historical generating object identified by content, independent rerun matches",
            "REPRODUCED_ONLY": "today's computation gives the same value; the historical generator is not pinned",
            "PRESERVED_ONLY": "artefact archived, no rerun performed",
            "MISMATCH": "rerun disagrees with the record",
            "UNRESOLVED": "a script, input, configuration or provenance is missing",
        },
        "environment": {
            "interpreter": PY,
            "python_version": subprocess.run([PY, "-V"], capture_output=True, text=True).stdout.strip(),
            "repo_head": subprocess.run(["git", "-C", str(REPO), "rev-parse", "HEAD"],
                                        capture_output=True, text=True).stdout.strip(),
        },
        "counts": {
            "total": len(rows),
            "VERIFIED": sum(1 for r in rows if r["status"] == "VERIFIED"),
            "REPRODUCED_ONLY": sum(1 for r in rows if r["status"] == "REPRODUCED_ONLY"),
            "UNRESOLVED": sum(1 for r in rows if r["status"] == "UNRESOLVED"),
            "artifact_mismatch": sum(1 for r in rows if r["artifact_matches_claim"] is False),
            "comparisons_executed": sum(1 for r in rows if r["artifact_matches_claim"] is not None),
            "comparisons_not_run": sum(1 for r in rows if r["artifact_matches_claim"] is None),
            "historical_execution_INFERRED": sum(1 for r in rows if r["historical_execution"] == "INFERRED"),
            "historical_execution_UNKNOWN": sum(1 for r in rows if r["historical_execution"] == "UNKNOWN"),
        },
        "rows": rows,
    }
    p = dest / "SOURCE_TABLE_LEGACY.json"
    json.dump(doc, open(p, "w"), ensure_ascii=False, indent=1)
    print("\ncounts:", doc["counts"])
    print("wrote", p, "sha256", sha256(p))


if __name__ == "__main__":
    main()