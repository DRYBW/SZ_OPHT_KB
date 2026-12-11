#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MEM-v1, step 4: precompute + reference_markers (parameters match the shipping
ON-v3/ON-v4 artefacts field by field).

precompute : hierarchy=["lineage","cell_type"]  normalization=log2CPM  layer=X  n_processors=12
refmarkers : --n_valid is not passed, so the engine default is used (the same
             setting as the shipping ON-v3/ON-v4 trees)
Outputs: precomp_MEM-v1.h5, refmarkers_MEM-v1/reference_markers.h5
Paths written into metadata are always absolute, so an MCP process started from
an arbitrary working directory still resolves them.
"""
from __future__ import annotations
import json, os, subprocess, time

W = "/mnt/D/EyeKB/plans/mem_tree_20261211"
PY = "/mnt/D/EyeKB/envs/ctm_venv/bin/python"
REF = os.path.join(W, "ref_MEM-v1_counts.h5ad")
PC = os.path.join(W, "precomp_MEM-v1.h5")
MKD = os.path.join(W, "refmarkers_MEM-v1")
NP = 12
HIER = '["lineage","cell_type"]'

C1 = [PY, "-m", "cell_type_mapper.cli.precompute_stats_scrattch",
      "--hierarchy", HIER, "--h5ad_path", REF, "--normalization", "log2CPM",
      "--output_path", PC, "--n_processors", str(NP), "--clobber", "True"]
C2 = [PY, "-m", "cell_type_mapper.cli.reference_markers",
      "--precomputed_path_list", json.dumps([PC]),
      "--output_dir", MKD, "--n_processors", str(NP), "--clobber", "True"]


def run(cmd, log):
    t0 = time.time()
    with open(log, "w") as fh:
        fh.write("$ " + " ".join(cmd) + "\n")
        fh.flush()
        r = subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT, text=True)
    tail = open(log, errors="replace").read().strip().splitlines()[-4:]
    print(f"[rc={r.returncode}] {time.time()-t0:.0f}s :: " + " | ".join(tail)[:400], flush=True)
    return r.returncode


def main():
    assert os.path.isfile(REF), REF
    out = {"ref": REF, "precomp": PC, "markers_dir": MKD, "hierarchy": HIER, "n_processors": NP}
    out["rc_precomp"] = run(C1, os.path.join(W, "log_precomp.txt"))
    out["rc_refmarkers"] = 1
    if out["rc_precomp"] == 0:
        out["rc_refmarkers"] = run(C2, os.path.join(W, "log_refmarkers.txt"))
    if out["rc_precomp"] == 0:
        import h5py
        with h5py.File(PC, "r") as f:
            d = json.loads(f["metadata"][()].decode())
        cfg = d["config"]
        out["precomp_config"] = {k: cfg[k] for k in ("hierarchy", "normalization", "layer", "n_processors", "h5ad_path")}
        out["precomp_path_is_absolute"] = os.path.isabs(cfg["h5ad_path"])
        out["precomp_size"] = os.path.getsize(PC)
    if out["rc_refmarkers"] == 0:
        import h5py
        with h5py.File(os.path.join(MKD, "reference_markers.h5"), "r") as f:
            md = json.loads(f["metadata"][()].decode())
        out["refmarkers_config"] = {k: md["config"][k] for k in
                                    ("n_valid", "p_th", "q1_th", "qdiff_th", "log2_fold_th")}
    json.dump(out, open(os.path.join(W, "S4_PRECOMP.json"), "w"), ensure_ascii=False, indent=1)
    print("[written] S4_PRECOMP.json")
    if out["rc_precomp"] or out["rc_refmarkers"]:
        raise SystemExit("FAIL: precompute/refmarkers exited non-zero")


if __name__ == "__main__":
    main()