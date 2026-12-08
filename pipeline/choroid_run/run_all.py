#!/usr/bin/env python3
"""One-command re-run of the choroid ageing independent analysis.

Why this file exists
--------------------
The first pass (2026-12-08) was driven by hand, one script at a time, from an
interactive shell.  That is not a pipeline: the interpreter was whatever `python`
happened to resolve to, the thread environment was whatever the shell carried,
and nothing recorded the output hashes.  A second person (or a later me) could
not reproduce it without guessing.

This wrapper fixes that.  It:

  1. pins the interpreter to the conda env the first run actually used
     (`pipeline_env`), instead of inheriting the caller's `python`;
  2. strips thread-count variables before every step, so the pipeline's own
     `setdefault` pinning is what takes effect (a stray OMP_NUM_THREADS=8 in the
     calling shell silently changes Leiden cluster counts);
  3. runs the six steps in dependency order, stops on the first failure;
  4. writes `manifest.json` with each step's command, wall time, return code and
     the SHA-256 of every artifact it produced.

`--verify` re-reads a previous manifest and compares hashes, which is how
byte-level reproducibility stops being a claim and becomes a check.

Steps
-----
  1 merge      m1_merge.py            -> merged_counts.h5ad
  2 pipeline   pipeline/run_pipeline.py -> run1/
  3 trees      m2_tree_arms.py        -> trees/
  4 assemble   m4_assemble.py         -> report_case/comparison_table.csv
  5 figures    m5_figures.py          -> report_case/figures/
  6 report     m3_build_report.py     -> report_case/REPORT_*.pdf

Usage
-----
  python run_all.py --out /path/to/indep_run            # full run, fresh dir
  python run_all.py --out DIR --from 3                  # resume from trees
  python run_all.py --out DIR --only 3,4                # subset
  python run_all.py --verify DIR/manifest.json          # hash comparison
"""
from __future__ import annotations
import _paths as _P  # noqa: E402  (local path resolver)

import argparse
import hashlib
import json
import os
import shlex
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone

sh = shlex.quote

HERE = os.path.dirname(os.path.abspath(__file__))

# Pinned environment.  Changing any of these changes the result.
PYTHON = _P.PYTHON
REPO = _P.REPO
ORTHO = _P.ORTHO
SEED = _P.SEED
THREAD_VARS = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
               "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
               "NUMBA_NUM_THREADS", "PYTHONHASHSEED")

# Artifacts compared byte-for-byte by --verify.  Anything whose content legitimately
# changes between runs (timestamps, wall time, selected probe cells) is excluded and
# checked as a reading instead.
BYTE_EXACT = [
    "merged_counts.h5ad",
    "run1/stage_a/processed.h5ad",
    "run1/stage_a/cluster_markers.csv",
    "run1/stage_a/cluster_sizes.csv",
    "trees/tree_clusters_RPE-v7.tsv",
    "trees/tree_clusters_M-RET-v1.tsv",
    "trees/tree_runs.json",
    "report_case/comparison_table.csv",
]


def sha256(path: str, chunk: int = 1 << 22) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            b = fh.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def clean_env(root: str) -> dict:
    env = {k: v for k, v in os.environ.items() if k not in THREAD_VARS}
    # Pinned, not stripped.  Python randomises string hashing per process by default,
    # and this codebase aggregates marker sets and dict panels whose iteration order
    # then decides tie-breaks.  Leaving PYTHONHASHSEED unset made two runs of the
    # identical input produce different cluster->type tables (observed 2026-12-08:
    # C4/R1/D9/M9 vs C3/M20 from byte-identical inputs).  Zero makes it stable.
    env["PYTHONHASHSEED"] = "0"
    env["CHOROID_RUN"] = os.path.join(root, "run1")
    env["CHOROID_TREES"] = os.path.join(root, "trees")
    env["CHOROID_REPORT"] = os.path.join(root, "report_case")
    env["CHOROID_FIGS"] = os.path.join(root, "report_case", "figures")
    env["PYTHONUNBUFFERED"] = "1"
    return env


def steps_for(root: str) -> list[dict]:
    j = lambda *p: os.path.join(root, *p)
    return [
        dict(n=1, name="merge",
             cmd=[PYTHON, os.path.join(HERE, "m1_merge.py"), root],
             produced=["merged_counts.h5ad"]),
        dict(n=2, name="pipeline",
             cmd=[PYTHON, os.path.join(REPO, "pipeline", "run_pipeline.py"),
                  "--input", j("merged_counts.h5ad"),
                  "--species", "mouse", "--tissue", "choroid",
                  "--sample-col", "sample_id",
                  "--seed", str(SEED),
                  "--out", j("run1")],
             produced=["run1/stage_a/processed.h5ad",
                       "run1/stage_a/cluster_markers.csv",
                       "run1/stage_a/cluster_sizes.csv",
                       "run1/annotation_evidence_report.json"]),
        dict(n=3, name="trees",
             # --counts MUST be the post-QC object, not merged_counts.h5ad: the
             # subsample index (`keep`) is a row position in processed.h5ad
             # (75,633 post-QC nuclei / 28,331 genes).  Pointing it at the merged
             # object (85,231 nuclei / 28,345 genes) does not raise an error — the
             # indices still fall in range — but every cell is silently the wrong
             # one and the tree reads become garbage.  This bit us on 2026-12-08.
             cmd=[PYTHON, os.path.join(HERE, "m2_tree_arms.py"),
                  "--counts", j("run1", "stage_a", "processed.h5ad"),
                  "--clusters", j("run1", "stage_a", "processed.h5ad"),
                  "--ortho", ORTHO,
                  "--out", j("trees")],
             produced=["trees/tree_clusters_RPE-v7.tsv",
                       "trees/tree_clusters_M-RET-v1.tsv",
                       "trees/tree_runs.json"]),
        dict(n=4, name="assemble",
             cmd=[PYTHON, os.path.join(HERE, "m4_assemble.py")],
             produced=["report_case/comparison_table.csv",
                       "report_case/annotation_evidence_report.json"]),
        dict(n=5, name="figures",
             cmd=[PYTHON, os.path.join(HERE, "m5_figures.py")],
             produced=["report_case/figures/composition.png",
                       "report_case/figures/umap_kb.png"]),
        dict(n=6, name="report",
             cmd=[PYTHON, os.path.join(HERE, "m3_build_report.py"),
                  "--run", j("run1"),
                  "--trees", j("trees"),
                  "--out", j("report_case"),
                  "--ortho", ORTHO],
             produced=["report_case/comparison_table.csv"]),
        dict(n=7, name="render_html",
             cmd=[PYTHON, os.path.join(HERE, "template_run", "render_eyekb_report.py"),
                  "--result-dir", j("report_case"),
                  "--out", j("report_case", "report.html"),
                  "--dataset-id", "choroid_independent_20261208",
                  "--strict", "--quiet"],
             produced=["report_case/report.html"]),
        dict(n=8, name="render_pdf",
             # Chromium is a snap: its confinement cannot reach /tmp or /mnt, so the
             # HTML has to be staged under $HOME before printing and the PDF copied back.
             shell=(f"set -e; mkdir -p ~/tmp_render; "
                    f"cp {sh(j('report_case', 'report.html'))} ~/tmp_render/choroid.html; "
                    f"chromium-browser --headless=new --no-sandbox --disable-gpu "
                    f"--no-pdf-header-footer --print-to-pdf=$HOME/tmp_render/choroid.pdf "
                    f"file://$HOME/tmp_render/choroid.html 2>/dev/null; "
                    f"cp $HOME/tmp_render/choroid.pdf {sh(j('report_case', 'REPORT_choroid_independent_20261208.pdf'))}; "
                    f"ls -l {sh(j('report_case', 'REPORT_choroid_independent_20261208.pdf'))}"),
             produced=["report_case/REPORT_choroid_independent_20261208.pdf"]),
    ]


def readings(root: str) -> dict:
    """Numbers a human would quote — compared separately from file hashes."""
    out: dict = {}
    try:
        rs = json.load(open(os.path.join(root, "run1", "run_summary.json")))
        out["n_clusters"] = rs.get("n_clusters")
        out["grades"] = rs.get("grades")
        out["s0"] = {k: rs.get("s0", {}).get(k) for k in ("species", "tissue", "mode")}
    except Exception as exc:  # noqa: BLE001
        out["run_summary_error"] = str(exc)
    try:
        m = json.load(open(os.path.join(root, "run1", "stage_a", "stage_a_metrics.json")))
        out["n_cells_in"] = m.get("qc_pre", {}).get("n_cells")
        out["n_cells_clustered"] = m.get("qc_post", {}).get("n_cells")
    except Exception as exc:  # noqa: BLE001
        out["metrics_error"] = str(exc)
    try:
        import csv
        with open(os.path.join(root, "report_case", "comparison_table.csv")) as fh:
            rows = list(csv.DictReader(fh))
        c = {}
        for r in rows:
            key = (r.get("verdict") or "?").strip().upper() or "?"
            c[key] = c.get(key, 0) + 1
        out["relation_counts"] = c
        out["n_rows"] = len(rows)
    except Exception as exc:  # noqa: BLE001
        out["comparison_error"] = str(exc)
    try:
        tr = json.load(open(os.path.join(root, "trees", "tree_runs.json")))
        out["tree_hashes"] = {k: (v.get("result_hash", "")[:12] if isinstance(v, dict) else str(v)[:12])
                              for k, v in tr.items()}
    except Exception as exc:  # noqa: BLE001
        out["trees_error"] = str(exc)
    return out


def run(root: str, only: set[int] | None, frm: int | None, log) -> dict:
    os.makedirs(root, exist_ok=True)
    env = clean_env(root)
    manifest = {
        "created": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "root": os.path.abspath(root),
        "python": PYTHON,
        "repo": REPO,
        "seed": SEED,
        "thread_vars_stripped": list(THREAD_VARS),
        "host_nproc": os.cpu_count(),
        "steps": [],
    }
    for st in steps_for(root):
        n = st["n"]
        if only and n not in only:
            continue
        if frm and n < frm:
            continue
        log(f"\n=== step {n} · {st['name']} ===")
        is_shell = bool(st.get("shell"))
        cmd = st["shell"] if is_shell else st["cmd"]
        log("  " + (cmd if is_shell else " ".join(st["cmd"])))
        t0 = time.time()
        proc = subprocess.run(cmd, env=env, cwd=root, shell=is_shell,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        dt = time.time() - t0
        tail = "\n".join(proc.stdout.strip().splitlines()[-4:])
        step_log = os.path.join(root, f"step{n}_{st['name']}.log")
        with open(step_log, "w") as fh:
            fh.write(proc.stdout)
        rec = dict(n=n, name=st["name"], cmd=cmd, secs=round(dt, 1),
                   rc=proc.returncode, log=os.path.basename(step_log),
                   tail=tail)
        manifest["steps"].append(rec)
        log(f"  rc={proc.returncode} · {dt:.1f}s")
        if proc.returncode != 0:
            log("  FAILED — stopping. Tail:\n" + tail)
            manifest["failed_step"] = n
            break
    arts = []
    for rel in BYTE_EXACT:
        p = os.path.join(root, rel)
        if os.path.exists(p):
            arts.append(dict(path=rel, bytes=os.path.getsize(p), sha256=sha256(p)))
        else:
            arts.append(dict(path=rel, missing=True))
    manifest["artifacts"] = arts
    manifest["readings"] = readings(root)
    mpath = os.path.join(root, "manifest.json")
    json.dump(manifest, open(mpath, "w"), indent=1)
    log(f"\nmanifest -> {mpath}")
    return manifest


def verify(ref_path: str, root: str | None, log) -> int:
    ref = json.load(open(ref_path))
    root = root or ref["root"]
    log(f"verify root: {root}")
    log(f"reference manifest: {ref_path}  (created {ref.get('created')})")
    bad = 0
    log("\n-- byte-exact artifacts --")
    for r in ref.get("artifacts", []):
        rel = r["path"]
        p = os.path.join(root, rel)
        if r.get("missing"):
            log(f"  SKIP  {rel} (absent in reference too)")
            continue
        if not os.path.exists(p):
            log(f"  FAIL  {rel} — missing now")
            bad += 1
            continue
        cur = sha256(p)
        ok = cur == r["sha256"]
        log(f"  {'PASS' if ok else 'FAIL'}  {rel}"
            f"  {r['bytes']}B" + ("" if ok else f"\n        ref {r['sha256'][:16]}  now {cur[:16]}"))
        bad += 0 if ok else 1
    log("\n-- readings --")
    cur = readings(root)
    for k, v in ref.get("readings", {}).items():
        cv = cur.get(k)
        ok = cv == v
        log(f"  {'PASS' if ok else 'DIFF'}  {k}: {v}" + ("" if ok else f"  ->  {cv}"))
        bad += 0 if ok else 1
    log(f"\n{'ALL PASS' if bad == 0 else f'{bad} MISMATCH'}")
    return 0 if bad == 0 else 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", help="output root for the run")
    ap.add_argument("--only", default="", help="comma-separated step numbers, e.g. 3,4")
    ap.add_argument("--from", dest="frm", type=int, default=None, help="start from step N")
    ap.add_argument("--verify", metavar="MANIFEST", help="compare against this manifest.json")
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args()

    def log(msg: str) -> None:
        if not a.quiet:
            print(msg, flush=True)

    if a.verify:
        return verify(a.verify, a.out, log)
    if not a.out:
        ap.error("--out is required (or use --verify)")
    if not os.path.exists(PYTHON):
        print(f"pinned interpreter missing: {PYTHON}", file=sys.stderr)
        return 2
    only = {int(x) for x in a.only.split(",") if x.strip()} if a.only else None
    man = run(os.path.abspath(a.out), only, a.frm, log)
    log("\n-- artifacts --")
    for r in man["artifacts"]:
        log(f"  {r['path']:<45} " + ("MISSING" if r.get("missing")
                                     else f"{r['bytes']:>12,}B  {r['sha256'][:16]}"))
    log("\n-- readings --")
    for k, v in man["readings"].items():
        log(f"  {k}: {v}")
    return 0 if "failed_step" not in man else 1


if __name__ == "__main__":
    raise SystemExit(main())