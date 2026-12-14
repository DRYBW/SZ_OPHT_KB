#!/usr/bin/env python3
"""Run one reference tree on one matrix: ``run_tree(tree_id, adata)``.

Caliber: the same standard used by comparable published work in this field. No
stricter threshold is applied here, and no threshold in this module may be used
to call a call negative.

Division of labour with the routing layer (the two coexist, neither replaces the
other):

  * the routing layer chooses a tree from tissue/species/stage;
  * ``run_tree`` is handed a ``tree_id`` and performs no inference about which
    tree to use. This is the entry point for "a tree as one independent judging
    step": given an already-arbitrated tree, the same matrix must produce the
    same numbers on two consecutive runs, or downstream must not cite them.

Pinned behaviour (no new parameters are introduced here):

  * the seed is pinned to ``rng_seed=20261201`` (``RNG_SEED_FROZEN``); the CLI
    may override it, but the returned ``engine.rng_seed`` records the value
    actually used, and reports read only that field;
  * the remaining engine parameters match the routing layer exactly:
    normalization raw / bootstrap_iteration 100 / bootstrap_factor 0.5 /
    min_markers 10 / n_runners_up 5 / hierarchical / n_per_utility 30;
  * the return value carries ``top1 / p_top1 / runner_up / off_tree_p /
    off_tree_p_def`` plus the unrounded floats (``raw``) and ``result_hash`` —
    bit-for-bit comparison happens on ``raw``, rounded values are for display;
  * ``off_tree_p`` is defined here and repeated in the docs; the two query
    channels (``adata`` and ``genes``) define it differently, so the return
    value always carries an ``off_tree_p_def`` field and the two must not be
    mixed.

Aggregation order (the precondition for bit-level reproducibility):
    the engine emits one probability per cell, and the order of floating-point
    addition changes the last digit when averaging across cells. Here cells are
    always sorted by ``cell_id`` first and summed with ``math.fsum``, so the
    aggregate does not depend on the order in which the engine returns cells.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import time

import h5py

W = os.path.dirname(os.path.abspath(__file__))
if W not in sys.path:
    sys.path.insert(0, W)

import tree_registry as TQ  # noqa: E402  (registry rows + marker directory mapping)

PY = TQ.TREE_PYTHON
RNG_SEED_FROZEN = 20261201
# Identical to the recorded run configuration. Changing anything here changes
# the caliber and has to be recorded in the run report.
ENGINE_PARAMS = {
    "normalization": "raw",
    "bootstrap_iteration": 100,
    "bootstrap_factor": 0.5,
    "min_markers": 10,
    "n_runners_up": 5,
    "algorithm": "hierarchical",
    "n_per_utility": 30,
}
OFF_TREE_P_DEF = ("1 - mean majorclass bootstrapping_probability "
                  "(same definition as the adata channel of the routing layer)")

# --------------------------------------------------------------------------- #
# Optional anchor layer (post-process). OFF unless EYEKB_ANCHOR_LAYER=1.
#
# Design rules, so that enabling it can never silently change a published number:
#   * off by default, and when off this module takes no new code path at all;
#   * only trees that have both curated anchors and measured reference rates are
#     listed in ANCHOR_LAYER_TREES -- an unlisted tree is passed through and the
#     reason is recorded, never guessed;
#   * the engine's own output keys are untouched. The layer adds new keys
#     (``anchor_layer``, ``cell_top1_counts_layered``, ``top1_layered``) and
#     ``result_hash`` still identifies the unlayered engine result.
# --------------------------------------------------------------------------- #
ANCHOR_LAYER_ENV = "EYEKB_ANCHOR_LAYER"
ANCHOR_CLUSTER_KEY_ENV = "EYEKB_ANCHOR_CLUSTER_KEY"
ANCHOR_CLUSTER_KEY_DEFAULT = "leiden"
ANCHOR_LAYER_TREES = {"MEM-v1"}


def anchor_layer_enabled():
    """True only for the documented on-values; anything else (including unset) is off."""
    return os.environ.get(ANCHOR_LAYER_ENV, "0").strip().lower() in ("1", "true", "yes")


def _detection_matrix(adata, genes):
    """(n_cells x n_genes) int8 matrix of counts>0. Zeros survive log1p, so this is
    the same set on raw counts and on log2CPM."""
    import numpy as np

    var = list(map(str, adata.var_names))
    vindex = {g: i for i, g in enumerate(var)}
    present = [g for g in genes if g in vindex]
    missing = [g for g in genes if g not in vindex]
    det = np.zeros((adata.n_obs, len(present)), dtype="int8")
    X = adata.X
    for j, g in enumerate(present):
        col = X[:, vindex[g]]
        arr = col.toarray().ravel() if hasattr(col, "toarray") else np.asarray(col).ravel()
        det[:, j] = (arr > 0).astype("int8")
    return det, present, missing


def apply_anchor_layer(tree_id, adata, map_json_path, out_dir):
    """Apply the frozen anchor layer to one engine result. Never raises upward.

    Returns a dict that is informative in every branch: a non-applied layer still
    reports why (tree not registered / anchor genes missing / no cluster key).
    """
    from anchor_layer import (  # local import: keeps the off path free of the dep
        ANCHORS, apply_layer, demote_weak_clusters, summarize,
    )

    if tree_id not in ANCHOR_LAYER_TREES:
        return {"enabled": True, "applied": False,
                "reason": "tree_not_registered_for_layer",
                "trees_with_layer": sorted(ANCHOR_LAYER_TREES)}

    genes = sorted({g for a in ANCHORS.values() for g in a["pos"] + a["neg"]})
    det, present, missing = _detection_matrix(adata, genes)
    if missing:
        return {"enabled": True, "applied": False, "reason": "anchor_genes_missing",
                "missing": missing, "present": present}

    obs_ids = list(map(str, adata.obs_names))
    row_of = {c: i for i, c in enumerate(obs_ids)}

    res = json.load(open(map_json_path))
    tt = res["taxonomy_tree"]
    hlev = list(tt.get("hierarchy") or [k for k, v in tt.items()
                                        if isinstance(v, dict) and k != "metadata"])
    leaf_lv = hlev[-1]
    engine_all = {str(r["cell_id"]): r[leaf_lv]["assignment"] for r in res["results"]}
    engine = {c: engine_all[c] for c in obs_ids if c in engine_all}
    if not engine:
        return {"enabled": True, "applied": False, "reason": "no_engine_cell_ids_match"}

    new_leaves, moves, silent = apply_layer(engine, det, genes, row_of)

    # Cluster-level guard: only if the matrix carries a cluster column.
    key = os.environ.get(ANCHOR_CLUSTER_KEY_ENV, ANCHOR_CLUSTER_KEY_DEFAULT).strip()
    demotions, cluster_note = [], f"skipped: no obs['{key}']"
    if key and key in adata.obs.columns:
        cluster_of = {c: str(v) for c, v in zip(obs_ids, adata.obs[key].astype(str))}
        new_leaves, demotions = demote_weak_clusters(new_leaves, det, genes, row_of, cluster_of)
        cluster_note = f"applied on obs['{key}']"

    s = summarize(moves)
    counts = collections.Counter(new_leaves.values())
    paths = {}
    if moves or demotions:
        p = os.path.join(out_dir, "anchor_layer_moves.tsv")
        with open(p, "w") as fh:
            fh.write("cell_id\tengine\tlayer\treason\n")
            for m in moves:
                fh.write(f"{m['cell_id']}\t{m['engine']}\t{m['layer']}\t{m['reason']}\n")
        paths["moves_tsv"] = p
    n_changed = sum(1 for c, lf in new_leaves.items() if lf != engine.get(c))

    return {
        "enabled": True, "applied": True,
        "n_cells_matched": len(engine), "n_cells_unmatched": len(obs_ids) - len(engine),
        "n_changed": n_changed, "n_changed_by_cell_pass": s["n_moved"],
        "by_move": s["by_move"], "into_sinks": s["into_sinks"],
        "n_cells_silent": silent, "cluster_demotion": cluster_note,
        "cluster_demotions": demotions,
        "cell_top1_counts_layered": dict(sorted(counts.items())),
        "top1_layered": sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[0][0],
        "paths": paths,
        "anchor_genes": present,
    }


# --------------------------------------------------------------------------- #
# Registry lookup by tree_id (no tissue/species/stage inference)
# --------------------------------------------------------------------------- #
def tree_ids():
    return [r["tree_id"] for r in TQ.load_registry()]


def row_by_id(tree_id):
    """Fetch a registry row by exact tree_id; None if absent (no fuzzy match)."""
    tid = str(tree_id).strip()
    rows = TQ.load_registry()
    for r in rows:
        if r["tree_id"] == tid:
            return r
    for r in rows:  # the only fallback allowed: case-insensitive, and it is reported back
        if r["tree_id"].lower() == tid.lower():
            r = dict(r)
            r["_id_match"] = "case-insensitive"
            return r
    return None


# --------------------------------------------------------------------------- #
# Input matrix: deterministic slice + content digest
# --------------------------------------------------------------------------- #
def _matrix_digest(a):
    """sha256 over the *content* of a matrix (not the h5ad bytes, which drift).

    Covers shape / var_names / obs_names / the CSR triple of X / dtype. The same
    sliced matrix must yield the same digest in any run.
    """
    import numpy as np
    from scipy import sparse

    h = hashlib.sha256()
    h.update(f"shape={a.shape[0]}x{a.shape[1]};".encode())
    h.update(("var=" + "|".join(map(str, a.var_names)) + ";").encode())
    h.update(("obs=" + "|".join(map(str, a.obs_names)) + ";").encode())
    X = a.X
    if sparse.issparse(X):
        csr = X.tocsr()
        h.update(f"dtype={csr.dtype};nnz={csr.nnz};".encode())
        h.update(np.ascontiguousarray(csr.indptr, dtype=np.int64).tobytes())
        h.update(np.ascontiguousarray(csr.indices, dtype=np.int64).tobytes())
        h.update(np.ascontiguousarray(csr.data, dtype=np.float32).tobytes())
    else:
        arr = np.ascontiguousarray(X, dtype=np.float32)
        h.update(f"dtype=dense;nnz={arr.size};".encode())
        h.update(arr.tobytes())
    return h.hexdigest()


def prepare_query(adata, n_cells=None):
    """Turn the input into the h5ad the engine expects.

    Returns ``(subset, meta, digest_in)``.

    * ``adata`` may be a path (read backed, only the first n_cells) or an AnnData;
    * ``n_cells=None`` uses every cell, otherwise the **first n_cells** in file
      order (deterministic);
    * the normalization test follows the same rule as the routing layer:
      X.max()>30 is read as raw counts and converted to log2CPM here.
    """
    import anndata as ad
    import numpy as np
    from scipy import sparse

    if isinstance(adata, str):
        a = ad.read_h5ad(adata, backed="r")
        n_take = a.n_obs if n_cells is None else min(int(n_cells), a.n_obs)
        sub = a[:n_take].to_memory()
        a.file.close()
    else:
        n_take = adata.n_obs if n_cells is None else min(int(n_cells), adata.n_obs)
        sub = adata[:n_take].copy()

    digest_in = _matrix_digest(sub)
    X = sub.X
    mx = float(X.max()) if hasattr(X, "max") and X.size else 0.0
    if mx > 30:
        Xc = X.tocsr().astype("float64") if sparse.issparse(X) else sparse.csr_matrix(
            np.asarray(X, dtype="float64"))
        tot = np.asarray(Xc.sum(axis=1)).ravel()
        tot[tot == 0] = 1.0
        sub.X = sparse.csr_matrix(
            Xc.multiply(1e6 / tot[:, None]).log1p() / np.log(2.0)).astype("float32")
        conv = "input_max>30 -> converted from counts to log2CPM"
    else:
        conv = "used as log2CPM"
    meta = {"n_cells": int(sub.n_obs), "n_genes": int(sub.n_vars),
            "input_max": round(mx, 6), "input_norm": conv,
            "input_digest": _matrix_digest(sub)}
    return sub, meta, digest_in


# --------------------------------------------------------------------------- #
# Engine
# --------------------------------------------------------------------------- #
def _link_marker_stats(marker_path, precomp, tmp):
    """Return a marker file whose recorded statistics path points at ``precomp``.

    A reference-marker file names the precomputed statistics it was derived from.
    That name is either absolute or a bare filename, and cell_type_mapper resolves
    it against the working directory — so a marker set built elsewhere fails on
    lookup even though the statistics themselves are present and correct.

    This writes a copy of the marker file into the work directory with that one
    field set to the statistics file the registry resolved, and returns the copy
    together with the original value for the record. Nothing statistical changes:
    the marker pairs are untouched.
    """
    dst = os.path.join(tmp, "markers_linked.h5")
    shutil.copyfile(marker_path, dst)
    declared = None
    with h5py.File(dst, "r+") as h:
        raw = h["metadata"][()]
        meta = json.loads(raw.decode() if isinstance(raw, bytes) else raw)
        declared = meta.get("precomputed_path")
        meta["precomputed_path"] = os.path.abspath(precomp)
        h["metadata"][()] = json.dumps(meta)
    return dst, declared


def _engine_cmds(mk, precomp, qpath, tmp, rng_seed, n_processors):
    qm = os.path.join(tmp, "qm.json")
    mp = os.path.join(tmp, "map.json")
    cmd1 = [PY, "-m", "cell_type_mapper.cli.query_markers",
            "--reference_marker_path_list", json.dumps([mk]),
            "--output_path", qm, "--query_path", qpath,
            "--n_per_utility", str(ENGINE_PARAMS["n_per_utility"]),
            "--n_processors", str(n_processors)]
    cmd2 = [PY, "-m", "cell_type_mapper.cli.from_specified_markers",
            "--precomputed_stats.path", precomp,
            "--query_markers.serialized_lookup", qm,
            "--type_assignment.normalization", ENGINE_PARAMS["normalization"],
            "--query_path", qpath,
            "--extended_result_path", mp,
            "--csv_result_path", os.path.join(tmp, "map.csv"),
            "--type_assignment.bootstrap_iteration", str(ENGINE_PARAMS["bootstrap_iteration"]),
            "--type_assignment.bootstrap_factor", str(ENGINE_PARAMS["bootstrap_factor"]),
            "--type_assignment.min_markers", str(ENGINE_PARAMS["min_markers"]),
            "--type_assignment.n_runners_up", str(ENGINE_PARAMS["n_runners_up"]),
            "--type_assignment.algorithm", ENGINE_PARAMS["algorithm"],
            "--type_assignment.rng_seed", str(rng_seed),
            "--type_assignment.n_processors", str(n_processors)]
    return cmd1, cmd2, qm, mp


# --------------------------------------------------------------------------- #
# Aggregation (single authoritative implementation; verification scripts import it)
# --------------------------------------------------------------------------- #
def canonical_from_map(map_json_path, want_top1=True):
    """Canonical aggregate from a ``from_specified_markers`` extended-result json.

    Cells are sorted by cell_id before fsum, so the result does not depend on the
    order the engine returned them in and reproduces bit-for-bit. Returns a dict
    with full-precision floats under ``raw`` plus rounded values for display.
    """
    res = json.load(open(map_json_path))
    tt = res["taxonomy_tree"]
    hlev = list(tt.get("hierarchy") or [k for k, v in tt.items()
                                       if isinstance(v, dict) and k != "metadata"])
    rows = res["results"]
    maj_lv, leaf_lv = hlev[0], hlev[-1]

    def key(i):
        cid = rows[i].get("cell_id", None)
        return (str(cid) if cid is not None else "", i)

    order = sorted(range(len(rows)), key=key)
    labs = [rows[i][leaf_lv]["assignment"] for i in order]
    probs = [float(rows[i][leaf_lv]["bootstrapping_probability"]) for i in order]
    agg = [float(rows[i][leaf_lv].get("aggregate_probability", "nan")) for i in order]
    majp = [float(rows[i][maj_lv]["bootstrapping_probability"]) for i in order]
    corr = [float(rows[i][leaf_lv].get("avg_correlation", "nan")) for i in order]

    cnt = collections.Counter(labs)
    top1 = sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0]))[0][0] if want_top1 else None
    ru = collections.Counter()
    if want_top1:
        for i, lb in zip(order, labs):
            if lb != top1:
                continue
            r = rows[i][leaf_lv].get("runner_up_assignment") or []
            if r:
                ru[str(r[0])] += 1
    runner_up = sorted(ru.items(), key=lambda kv: (-kv[1], kv[0]))[0][0] if ru else None
    n = len(rows)
    out = {
        "n_cells": n,
        "tree_levels": [maj_lv, leaf_lv],
        "top1": top1,
        "runner_up": runner_up,
        "runner_up_counts": dict(ru) if ru else {},
        "cell_top1_counts": dict(sorted(cnt.items())),
        "raw": {
            "p_top1": math.fsum(probs) / n,
            "p_top1_mean_aggregate": math.fsum(agg) / n if n else None,
            "p_major": math.fsum(majp) / n,
            "off_tree_p": 1.0 - math.fsum(majp) / n,
            "mean_avg_correlation": math.fsum(corr) / n,
            "p_top1_min": min(probs),
            "p_top1_max": max(probs),
            "sum_p_top1": math.fsum(probs),
            "sum_p_major": math.fsum(majp),
        },
    }
    return out


def _canonical_hash(obj):
    s = json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
                   allow_nan=False)
    return hashlib.sha256(s.encode()).hexdigest()


# --------------------------------------------------------------------------- #
# Main entry point
# --------------------------------------------------------------------------- #
def run_tree(tree_id, adata, n_cells=None, rng_seed=RNG_SEED_FROZEN,
             workdir=None, n_processors=8, keep_workdir=False, tag=""):
    t0 = time.perf_counter()
    row = row_by_id(tree_id)
    if row is None:
        return {"status": "unknown_tree_id", "tree_id": tree_id,
                "detail": "no such tree_id in the registry (this entry point never guesses)",
                "tree_ids_available": tree_ids()}
    precomp = row.get("precomp")
    mdir = TQ.MARKERS_DIR.get(row["tree_id"])
    mk = os.path.join(mdir, "reference_markers.h5") if mdir else None
    if not (os.path.exists(PY)):
        return {"status": "engine_python_missing", "tree_id": row["tree_id"],
                "detail": PY,
                "hint": "set EYEKB_TREE_PYTHON to an interpreter with cell_type_mapper installed"}
    if not (precomp and os.path.exists(precomp)):
        return {"status": "precomp_missing", "tree_id": row["tree_id"], "detail": str(precomp)}
    if not (mk and os.path.exists(mk)):
        return {"status": "markers_missing", "tree_id": row["tree_id"], "detail": str(mk)}

    tmp = workdir or os.path.join(W, "run_tree_work", f"{row['tree_id']}_{tag or 'run'}")
    os.makedirs(tmp, exist_ok=True)
    t_load0 = time.perf_counter()
    sub, meta, digest_in = prepare_query(adata, n_cells=n_cells)
    qpath = os.path.join(tmp, "query.h5ad")
    # anndata>=0.11 refuses to write a query file whose obs.index has an
    # ArrowString dtype (RuntimeError: allow_write_nullable_strings is False),
    # which fails the whole tree. Relax the write only; the data is unchanged,
    # and older anndata versions without the setting are skipped silently.
    try:
        import anndata as _ad
        if hasattr(_ad, "settings") and hasattr(_ad.settings, "allow_write_nullable_strings"):
            _ad.settings.allow_write_nullable_strings = True
    except Exception:
        pass
    sub.write_h5ad(qpath)
    t_load = time.perf_counter() - t_load0

    mk_linked, declared_stats = _link_marker_stats(mk, precomp, tmp)
    cmd1, cmd2, qm, mp = _engine_cmds(mk_linked, precomp, qpath, tmp, rng_seed, n_processors)
    timings = {}
    t1 = time.perf_counter()
    r1 = subprocess.run(cmd1, capture_output=True, text=True)
    timings["query_markers_s"] = round(time.perf_counter() - t1, 4)
    if r1.returncode != 0:
        return {"status": "engine_error", "tree_id": row["tree_id"], "step": "query_markers",
                "stderr_tail": (r1.stderr or "")[-1200:], "workdir": tmp}
    t2 = time.perf_counter()
    r2 = subprocess.run(cmd2, capture_output=True, text=True)
    timings["from_specified_markers_s"] = round(time.perf_counter() - t2, 4)
    if r2.returncode != 0:
        return {"status": "engine_error", "tree_id": row["tree_id"],
                "step": "from_specified_markers", "stderr_tail": (r2.stderr or "")[-1200:],
                "workdir": tmp}

    can = canonical_from_map(mp)
    timings["engine_s"] = round(timings["query_markers_s"] + timings["from_specified_markers_s"], 4)
    timings["total_s"] = round(time.perf_counter() - t0, 4)

    core = {
        "status": "ok", "mode": "adata", "tree_id": row["tree_id"],
        "rng_seed": int(rng_seed), "n_cells": can["n_cells"],
        "top1": can["top1"], "runner_up": can["runner_up"],
        "raw": can["raw"], "cell_top1_counts": can["cell_top1_counts"],
        "tree_levels": can["tree_levels"],
        "input_digest": meta["input_digest"],
    }
    out = dict(core)
    out.update({
        "p_top1": round(can["raw"]["p_top1"], 4),
        "p_top1_def": "mean bootstrapping_probability at this level across cells "
                      "(a single cell gives that cell's probability)",
        "off_tree_p": round(can["raw"]["off_tree_p"], 4),
        "off_tree_p_def": OFF_TREE_P_DEF,
        "runner_up_def": "modal runner_up_assignment[0] among cells whose top1 is the "
                         "call (ties broken alphabetically)",
        "result_hash": _canonical_hash(core),
        "engine": {"rng_seed": int(rng_seed), "params": ENGINE_PARAMS,
                   "n_processors": n_processors, "precomp": precomp, "markers": mk,
                   "markers_declared_stats": declared_stats},
        "input": meta, "timings": timings, "workdir": tmp,
        "map_json": mp,
        "id_match": row.get("_id_match", "exact"),
    })
    if not keep_workdir and workdir is None:
        pass  # keep the small qm/map json for later inspection; --clean removes it
    if anchor_layer_enabled():
        try:
            lay = apply_anchor_layer(row["tree_id"], sub, mp, tmp)
        except Exception as e:  # a failed layer must never take the engine result down
            lay = {"enabled": True, "applied": False,
                   "reason": f"layer_error:{type(e).__name__}:{e}"}
        out["anchor_layer"] = lay
        if lay.get("applied"):
            out["cell_top1_counts_layered"] = lay["cell_top1_counts_layered"]
            out["top1_layered"] = lay["top1_layered"]
    return out


def clean_workdir(out):
    wd = out.get("workdir")
    if wd and os.path.isdir(wd) and os.path.abspath(wd).startswith(os.path.join(W, "run_tree_work")):
        import shutil
        shutil.rmtree(wd, ignore_errors=True)
        out["workdir_cleaned"] = True
    return out


def main():
    ap = argparse.ArgumentParser(description="Run one reference tree on one matrix by tree_id")
    ap.add_argument("--tree-id", required=True, help="exact tree_id from TREE_REGISTRY.tsv")
    ap.add_argument("--adata", required=True, help="query matrix (h5ad path)")
    ap.add_argument("--n-cells", type=int, default=None, help="use the first N cells (default all)")
    ap.add_argument("--rng-seed", type=int, default=RNG_SEED_FROZEN)
    ap.add_argument("--n-processors", type=int, default=8)
    ap.add_argument("--workdir", default=None)
    ap.add_argument("--out", default=None, help="write the result json here")
    ap.add_argument("--clean", action="store_true", help="delete the workdir afterwards")
    ap.add_argument("--anchor-layer", action="store_true",
                    help="force the anchor layer on for this run (same as EYEKB_ANCHOR_LAYER=1; "
                         "off by default, applied only to trees registered for it)")
    a = ap.parse_args()
    if a.anchor_layer:
        os.environ[ANCHOR_LAYER_ENV] = "1"
    out = run_tree(a.tree_id, a.adata, n_cells=a.n_cells, rng_seed=a.rng_seed,
                   workdir=a.workdir, n_processors=a.n_processors,
                   tag="cli")
    if a.clean:
        out = clean_workdir(out)
    txt = json.dumps(out, ensure_ascii=False, indent=1)
    print(txt)
    if a.out:
        open(a.out, "w").write(txt + "\n")


if __name__ == "__main__":
    main()