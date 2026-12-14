#!/usr/bin/env python3
"""Preserve the objects that produced the delivered numbers, as an immutable archive.

The review's requirement is narrow: before anything else, make the experiment objects re-obtainable
and verifiable. This does that and nothing else -- it never writes to the repository, never edits a
source file, and never translates or reformats what it archives, because the original bytes are the
evidence.

What is archived:
  cores/          both eyekb_core.py builds, unmodified
  siblings/       the four modules the core imports, with the per-side hash comparison
  data/           the immutable data snapshot (tree hash + per-file manifest)
  reviews/        the independent review texts, unmodified
  outputs/        reference outputs and the machine summaries that cite them
  LEDGER.json     one row per archived object: source path, archived path, sha256, bytes, side
  SOURCE_TABLE.json  the claim -> generator -> input -> metric skeleton, filled only where the
                     evidence exists; every unfilled field is an explicit null, never a guess

Usage: preserve_objects.py <archive_dir>
"""
import hashlib
import json
import os
import shutil
import stat
import sys

REPO = "/home/ubuntu/EYEKB_REPO"
PLAN = os.path.join(REPO, "docs/plans/wave0_20261215")
SNAP = "/tmp/w0_snap_20261215"
LIVE = "/mnt/D/EyeKB"

CORE_LIVE = os.path.join(LIVE, "mcp_server/eyekb_core.py")
CORE_REPO = os.path.join(REPO, "mcp_server/eyekb_core.py")
SIBLINGS = ("softflags.py", "species_route.py", "rewrite_cn.py", "kbgov_vocab.json.gz")
REVIEWS = [
    os.path.join(PLAN, "astra_wave0_review.md"),
]
OUTPUTS = [
    os.path.join(PLAN, "out/FUNCTION_DIFF.json"),
    os.path.join(PLAN, "out/CODE_DELTA.json"),
    os.path.join(PLAN, "out/MODULE_DIFF.json"),
    os.path.join(PLAN, "out/REFEREE_code_only_snapshot.json"),
    os.path.join(PLAN, "out/REFEREE_live_vs_repo.json"),
    os.path.join(PLAN, "out/SELFTEST.json"),
    os.path.join(PLAN, "out/CLASSIFIER_TEST.json"),
    os.path.join(PLAN, "out/INCUMBENT_PROBE.json"),
    os.path.join(PLAN, "out/INCUMBENT_A_vs_C.json"),
    os.path.join(PLAN, "out/STAGE_PROBE_live.json"),
    os.path.join(PLAN, "out/STAGE_PROBE_repo.json"),
]


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def put(src, dest_dir, side, ledger):
    if not os.path.isfile(src):
        ledger.append({"source": src, "archived": None, "sha256": None, "bytes": None,
                       "side": side, "status": "MISSING_AT_ARCHIVE_TIME"})
        return
    os.makedirs(dest_dir, exist_ok=True)
    dest = os.path.join(dest_dir, os.path.basename(src))
    shutil.copyfile(src, dest)
    digest = sha256(dest)
    assert digest == sha256(src), f"copy corrupted: {src}"
    ledger.append({"source": src, "archived": os.path.relpath(dest, ARCHIVE),
                   "sha256": digest, "bytes": os.path.getsize(dest),
                   "side": side, "status": "PRESERVED_ONLY"})


def main():
    global ARCHIVE
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    ARCHIVE = sys.argv[1]
    if os.path.exists(ARCHIVE):
        raise SystemExit(f"{ARCHIVE} exists; the archive is immutable, pick a new path")

    ledger = []
    # both cores share a basename, so each is archived under a side-qualified name only. An earlier
    # version of this script wrote the serving copy as `eyekb_core.py` and then let the repository
    # copy overwrite it, which made the ledger row disagree with the file on disk.
    for side, src in (("serving", CORE_LIVE), ("repository", CORE_REPO)):
        dest = os.path.join(ARCHIVE, "cores", f"eyekb_core.{side}.py")
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.copyfile(src, dest)
        digest = sha256(dest)
        assert digest == sha256(src), f"copy corrupted: {src}"
        ledger.append({"source": src, "archived": os.path.relpath(dest, ARCHIVE),
                       "sha256": digest, "bytes": os.path.getsize(dest),
                       "side": side, "status": "PRESERVED_ONLY"})
    for f in SIBLINGS:
        put(os.path.join(LIVE, "mcp_server", f), os.path.join(ARCHIVE, "siblings"),
            "serving", ledger)
    for f in REVIEWS:
        put(f, os.path.join(ARCHIVE, "reviews"), "reviewer", ledger)
    for f in OUTPUTS:
        put(f, os.path.join(ARCHIVE, "outputs"), "derived", ledger)

    # the data snapshot is copied whole; its own manifest travels with it
    snap_dest = os.path.join(ARCHIVE, "data", "w0_snap_20261215")
    if os.path.isdir(SNAP) and not os.path.exists(snap_dest):
        shutil.copytree(SNAP, snap_dest, symlinks=False, copy_function=shutil.copyfile)
        tree = open(os.path.join(snap_dest, "TREE_SHA256")).read().strip()
        ledger.append({"source": SNAP, "archived": os.path.relpath(snap_dest, ARCHIVE),
                       "sha256": tree, "bytes": sum(
                           os.path.getsize(os.path.join(d, f))
                           for d, _, fs in os.walk(snap_dest) for f in fs),
                       "side": "serving-data", "status": "PRESERVED_ONLY",
                       "note": "sha256 field holds the snapshot tree hash, not a file hash"})

    sibling_check = {}
    for f in SIBLINGS:
        a = os.path.join(LIVE, "mcp_server", f)
        b = os.path.join(REPO, "mcp_server", f)
        sibling_check[f] = {
            "serving": sha256(a) if os.path.exists(a) else None,
            "repository": sha256(b) if os.path.exists(b) else None,
            "identical": os.path.exists(a) and os.path.exists(b) and sha256(a) == sha256(b),
        }

    core_ids = {
        "serving_core_sha256": sha256(CORE_LIVE),
        "repository_core_sha256": sha256(CORE_REPO),
    }

    archive_manifest = {
        "created": "2026-12-15",
        "plan": "docs/plans/wave0_20261215",
        "core_ids": core_ids,
        "sibling_comparison": sibling_check,
        "objects": ledger,
        "counts": {
            "objects": len(ledger),
            "missing": sum(1 for r in ledger if r["status"] == "MISSING_AT_ARCHIVE_TIME"),
        },
    }
    os.makedirs(ARCHIVE, exist_ok=True)
    with open(os.path.join(ARCHIVE, "LEDGER.json"), "w", encoding="utf-8") as f:
        json.dump(archive_manifest, f, ensure_ascii=False, indent=1)

    # the source table: one row per claim, fields filled only where the evidence exists.
    # Nulls here are deliberate and are the point of the table.
    claims = [
        {"claim_id": "W0.FUNCTION_INVENTORY", "claim": "35 identical / 11 changed / 13 only repo / "
                                                       "12 only live / identity 35 of 71",
         "generator_path": "docs/plans/wave0_20261215/diff_units.py",
         "generator_sha256": sha256(os.path.join(PLAN, "diff_units.py")),
         "command": "python3 diff_units.py out/FUNCTION_DIFF.json",
         "core_sha256": f"both: {core_ids['serving_core_sha256']} and {core_ids['repository_core_sha256']}",
         "input_path": "the two core files themselves", "input_sha256": "see core_sha256",
         "input_field": "AST body of each top-level FunctionDef",
         "raw_output_path": "docs/plans/wave0_20261215/out/FUNCTION_DIFF.json",
         "raw_output_sha256": sha256(os.path.join(PLAN, "out/FUNCTION_DIFF.json")),
         "recomputed_value": "identical (see A.6: snapshot run reproduces the same verdicts)",
         "status": "REPRODUCED_ONLY"},
        {"claim_id": "W0.REFEREE_14_5_5", "claim": "14 identical / 5 additive / 5 substantive over "
                                                    "24 calls with data held constant",
         "generator_path": "docs/plans/wave0_20261215/referee.py",
         "generator_sha256": sha256(os.path.join(PLAN, "referee.py")),
         "command": "python3 referee.py /tmp/A/.../eyekb_core.py /tmp/B/.../eyekb_core.py out/REFEREE_code_only_snapshot.json",
         "core_sha256": f"A={core_ids['serving_core_sha256']} B={core_ids['repository_core_sha256']}",
         "input_path": "data snapshot w0_snap_20261215 (kb + clients)",
         "input_sha256": open(os.path.join(SNAP, "TREE_SHA256")).read().strip(),
         "input_field": "the eight public functions as called by the 24-call corpus",
         "selection_rule": "6 of 7 public functions; hand-selected inputs, no coverage argument",
         "metric_formula": "count of calls per classify() verdict",
         "raw_output_path": "docs/plans/wave0_20261215/out/REFEREE_code_only_snapshot.json",
         "raw_output_sha256": sha256(os.path.join(PLAN, "out/REFEREE_code_only_snapshot.json")),
         "recomputed_value": "14 / 5 / 5, per-call verdicts identical to the live-symlink run",
         "status": "REPRODUCED_ONLY"},
        {"claim_id": "W0.INCUMBENT_NO_EFFECT", "claim": "swapping only the incumbent-set definition "
                                                        "changes the admission floor on 0 of 64 calls",
         "generator_path": "docs/plans/wave0_20261215/incumbent_probe.py",
         "generator_sha256": sha256(os.path.join(PLAN, "incumbent_probe.py")),
         "command": "python3 incumbent_probe.py A C out/INCUMBENT_A_vs_C.json",
         "core_sha256": f"A={core_ids['serving_core_sha256']} C=serving core with one substituted block",
         "input_path": "data snapshot w0_snap_20261215",
         "input_sha256": open(os.path.join(SNAP, "TREE_SHA256")).read().strip(),
         "input_field": "antseg_guard.best_incumbent_n_shared / min_shared / margin",
         "metric_formula": "floor = max(min_shared, best_incumbent_n_shared + margin)",
         "raw_output_path": "docs/plans/wave0_20261215/out/INCUMBENT_A_vs_C.json",
         "raw_output_sha256": sha256(os.path.join(PLAN, "out/INCUMBENT_A_vs_C.json")),
         "recomputed_value": "0 / 64 differ",
         "status": "REPRODUCED_ONLY",
         "note": "build C is a one-line substitution made for this experiment and is not archived "
                 "as a build; it is reconstructible from the recipe in REPORT.md A.4"},
        {"claim_id": "W0.TCELL_GOBLET", "claim": "a query for T cell returns goblet cell on the "
                                                 "serving build, n_matches 2",
         "generator_path": "docs/plans/wave0_20261215/referee.py",
         "generator_sha256": sha256(os.path.join(PLAN, "referee.py")),
         "command": "python3 referee.py ... (call i=20)",
         "core_sha256": f"serving={core_ids['serving_core_sha256']}",
         "input_path": "data snapshot w0_snap_20261215",
         "input_sha256": open(os.path.join(SNAP, "TREE_SHA256")).read().strip(),
         "input_field": "explain_annotation(cell_type='T cell', tissue='retina', top_k=5)",
         "metric_formula": "exact response diff, position [0] of entries",
         "raw_output_path": "docs/plans/wave0_20261215/out/REFEREE_code_only_snapshot.json",
         "raw_output_sha256": sha256(os.path.join(PLAN, "out/REFEREE_code_only_snapshot.json")),
         "recomputed_value": "same; mechanism separately shown by the _link_norm substring table",
         "status": "REPRODUCED_ONLY"},
        {"claim_id": "W0.MODULE_LEVEL", "claim": "70 module bindings in union; 51 identical; 19 "
                                                 "changed or one-sided; registry 15 vs 12 entries",
         "generator_path": "docs/plans/wave0_20261215/module_diff.py",
         "generator_sha256": sha256(os.path.join(PLAN, "module_diff.py")),
         "command": "python3 module_diff.py out/MODULE_DIFF.json",
         "core_sha256": f"both cores as above",
         "input_path": "the two core files themselves", "input_sha256": "see core_sha256",
         "input_field": "top-level assignments, annotations and imports",
         "raw_output_path": "docs/plans/wave0_20261215/out/MODULE_DIFF.json",
         "raw_output_sha256": sha256(os.path.join(PLAN, "out/MODULE_DIFF.json")),
         "recomputed_value": "identical",
         "status": "REPRODUCED_ONLY"},
    ]
    for c in claims:
        for field in ("generator_path", "generator_sha256", "command", "core_sha256", "input_path",
                      "input_sha256", "input_field", "selection_rule", "metric_formula",
                      "raw_output_path", "raw_output_sha256", "recomputed_value", "status"):
            c.setdefault(field, None)
    source_table = {
        "created": "2026-12-15",
        "scope": "Wave 0 only. Numbers delivered before Wave 0 (the 143/153, 59/82, 0.7997 and "
                 "similar results) are NOT in this table -- tracing those is the next step of the "
                 "same task, and their absence is recorded as UNRESOLVED rather than left implicit.",
        "status_values": {
            "VERIFIED": "historical generating object traceable, independent rerun matches",
            "REPRODUCED_ONLY": "current computation gives the same value; the historical generating "
                               "object is not confirmed to be the one that produced it",
            "PRESERVED_ONLY": "original object archived, rerun not yet performed",
            "MISMATCH": "recomputation conflicts with the record",
            "UNRESOLVED": "missing script, input, configuration or provenance",
        },
        "claims": claims,
        "out_of_scope": [{"claim_id": "PRE_WAVE0_RESULTS", "status": "UNRESOLVED",
                          "note": "143/153, 142/153, 139/153, 138/153, 59/82 and the anchor-layer "
                                  "figures: generating scripts and inputs exist in the repository, "
                                  "but no row-by-row source table has been built yet"}],
    }
    with open(os.path.join(ARCHIVE, "SOURCE_TABLE.json"), "w", encoding="utf-8") as f:
        json.dump(source_table, f, ensure_ascii=False, indent=1)

    for dirpath, dirnames, filenames in os.walk(ARCHIVE):
        for fn in filenames:
            p = os.path.join(dirpath, fn)
            os.chmod(p, stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)
        os.chmod(dirpath, stat.S_IRUSR | stat.S_IXUSR | stat.S_IRGRP | stat.S_IXGRP)

    print(f"archive      {ARCHIVE}")
    print(f"objects      {archive_manifest['counts']['objects']} "
          f"(missing {archive_manifest['counts']['missing']})")
    print(f"serving core {core_ids['serving_core_sha256']}")
    print(f"repo core    {core_ids['repository_core_sha256']}")
    print("siblings all identical:", all(v["identical"] for v in sibling_check.values()))
    print(f"source table {len(claims)} Wave 0 claims, "
          f"{len(source_table['out_of_scope'])} out-of-scope entries recorded as UNRESOLVED")


if __name__ == "__main__":
    main()