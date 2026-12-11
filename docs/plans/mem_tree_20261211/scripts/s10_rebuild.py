#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MEM-v1 rebuild after the C3 identity audit (one pass, one registration).

What changes and what must not:
  * the myeloid leaf is relabelled `Immune::myeloid (mixed)` (CL:0000763). The
    cluster behind it failed the pre-registered co-expression test on 2026-12-11,
    so the microglial label was withdrawn (DECISION_C3_identity_20261211.md);
  * every reference row now carries `source_cell_id`, so a leaf can be traced back
    to a barcode without re-deriving the sampling;
  * the expression matrix, the cell order and the leaf membership are unchanged.
    That is asserted against a checksum of the pre-rebuild object, not assumed.

Steps: rebuild the object -> rebuild precompute/reference_markers -> rewrite the
MEM-v1 entry on all six registration surfaces -> verify with s8.
"""
from __future__ import annotations
import csv, hashlib, importlib.util, json, shutil, subprocess, sys
from pathlib import Path

import numpy as np
import pandas as pd
import anndata as ad
import scipy.sparse as sp

W = Path("/mnt/D/EyeKB/plans/mem_tree_20261211")
LIVE_DIR = Path("/mnt/D/EyeKB/plans/tree_expand_20261203")
REPO_DIR = Path("/home/ubuntu/EYEKB_REPO/pipeline/choroid_tree_engine")
SIDE_DIR = Path("/mnt/D/EyeKB/plans/w7_leaf_cl_20261206")
SCRIPTS = Path("/home/ubuntu/EYEKB_REPO/docs/plans/mem_tree_20261211/scripts")
CTM_PY = "/mnt/D/EyeKB/envs/ctm_venv/bin/python"
STAMP = "20261211b"

OLD_LEAF = "Immune::microglial cell"
NEW_LEAF = "Immune::myeloid (mixed)"

spec = importlib.util.spec_from_file_location("s3", str(SCRIPTS / "s3_build_ref.py"))
s3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(s3)
spec5 = importlib.util.spec_from_file_location("s5", str(SCRIPTS / "s5_register.py"))
s5 = importlib.util.module_from_spec(spec5); spec5.loader.exec_module(s5)

LEAF = dict(s3.LEAF)
LEAF["microglia"] = ("Immune", "myeloid (mixed)")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def xdigest(X):
    X = sp.csr_matrix(X)
    return hashlib.sha256(np.ascontiguousarray(X.indptr).tobytes()
                          + np.ascontiguousarray(X.indices).tobytes()
                          + np.ascontiguousarray(X.data).tobytes()).hexdigest()


def rebuild():
    a245 = ad.read_h5ad(W / "ref_gse245561_counts.h5ad")
    apvr = ad.read_h5ad(W / "ref_gse294329_counts.h5ad")
    genes = a245.var_names.intersection(apvr.var_names)
    rows, Xs = [], []
    for ds, cl, leaf, ev in s3.SEEDS:
        src = a245 if ds == s3.G245_ID else apvr
        ckey = "cluster" if ds == s3.G245_ID else "leiden"
        sub = src[(src.obs[ckey].astype(str) == cl).values]
        donors = sub.obs["sample"].astype(str).values
        rng = np.random.default_rng(s3.SEED)
        keep = []
        for d in pd.unique(donors):
            idx = np.where(donors == d)[0]
            if len(idx) > s3.CAP_PER_DONOR:
                idx = rng.choice(idx, s3.CAP_PER_DONOR, replace=False)
            keep.extend(idx.tolist())
        keep = np.sort(np.array(keep))
        X = sub.X[keep][:, [sub.var_names.get_loc(g) for g in genes]]
        Xs.append((X.tocsr() if sp.issparse(X) else sp.csr_matrix(X)).astype(np.float32))
        so = sub.obs.iloc[keep]
        for i in range(len(keep)):
            rows.append({"lineage": LEAF[leaf][0], "cell_type_bare": LEAF[leaf][1],
                         "cell_type": f"{LEAF[leaf][0]}::{LEAF[leaf][1]}",
                         "leaf": f"{LEAF[leaf][0]}::{LEAF[leaf][1]}",
                         "dataset": ds, "donor": str(so["sample"].iloc[i]),
                         "seed_cluster": cl, "evidence": ev,
                         "source_cell_id": str(sub.obs_names[keep[i]])})
    X = sp.vstack(Xs).tocsr()
    obs = pd.DataFrame(rows)
    ref = ad.AnnData(X=X, obs=obs, var=pd.DataFrame(index=genes))
    ref.obs_names = [f"mem_{i:06d}" for i in range(ref.n_obs)]
    for c in ["lineage", "cell_type", "leaf", "dataset", "donor", "seed_cluster", "source_cell_id"]:
        ref.obs[c] = ref.obs[c].astype("category")
    return ref


def main() -> int:
    target = W / "ref_MEM-v1_counts.h5ad"
    old = ad.read_h5ad(target)
    old_x, old_order = xdigest(old.X), list(map(str, old.obs["leaf"].values))
    print(f"[old] cells={old.n_obs} leaves={old.obs['leaf'].nunique()} xdigest={old_x[:16]}")

    ref = rebuild()
    new_x, new_order = xdigest(ref.X), list(map(str, ref.obs["leaf"].values))
    assert new_x == old_x, "expression matrix changed; rebuild must not touch values"
    assert ref.n_obs == old.n_obs, (ref.n_obs, old.n_obs)
    changed = [i for i, (a, b) in enumerate(zip(old_order, new_order)) if a != b]
    assert all(old_order[i] == OLD_LEAF and new_order[i] == NEW_LEAF for i in changed), "unexpected label drift"
    print(f"[new] cells={ref.n_obs} leaves={ref.obs['leaf'].nunique()} xdigest={new_x[:16]} "
          f"relabelled={len(changed)} cells ({OLD_LEAF} -> {NEW_LEAF})")
    print(ref.obs.groupby("leaf", observed=True).size().to_string())

    shutil.copy2(target, str(target) + f".bak-pre-{STAMP}")
    ref.write_h5ad(target)
    print("[write]", target, ref.shape)

    # precompute + reference markers (same parameters as the original build)
    pc, mk = W / "precomp_MEM-v1.h5", W / "refmarkers_MEM-v1"
    if pc.exists():
        shutil.copy2(pc, str(pc) + f".bak-pre-{STAMP}")
    if mk.exists():
        shutil.copytree(mk, str(mk) + f".bak-pre-{STAMP}", dirs_exist_ok=True)
    c1 = [CTM_PY, "-m", "cell_type_mapper.cli.precompute_stats_scrattch",
          "--hierarchy", '["lineage","cell_type"]', "--h5ad_path", str(target),
          "--normalization", "log2CPM", "--output_path", str(pc), "--n_processors", "12", "--clobber", "True"]
    c2 = [CTM_PY, "-m", "cell_type_mapper.cli.reference_markers",
          "--precomputed_path_list", json.dumps([str(pc)]), "--output_dir", str(mk),
          "--n_processors", "12", "--clobber", "True"]
    for tag, cmd in (("precomp", c1), ("refmarkers", c2)):
        r = subprocess.run(cmd, capture_output=True, text=True)
        print(f"[{tag}] rc={r.returncode} {(r.stdout or r.stderr or '').strip().splitlines()[-1][:120] if (r.stdout or r.stderr) else ''}")
        if r.returncode:
            print((r.stderr or "")[-1200:]); return 2

    # ---- registration: rewrite the MEM-v1 entry on every surface ----
    leaves = [l[0] for l in s5.LEAVES]
    assert NEW_LEAF in leaves and OLD_LEAF not in leaves

    def rewrite_tsv(path):
        raw = path.read_text(encoding="utf-8")
        lines = raw.splitlines(keepends=True)
        hdr = lines[0].rstrip("\n").split("\t")
        out, hit = [], 0
        for ln in lines:
            if ln.split("\t")[0] == s5.TID:
                cells = ln.rstrip("\n").split("\t")
                row = dict(zip(hdr, cells))
                row.update({k: str(v) for k, v in s5.ROW.items() if k in row})
                out.append("\t".join(row[c] for c in hdr) + "\n"); hit += 1
            else:
                out.append(ln)
        assert hit == 1, (path, hit)
        new = "".join(out)
        # every other line must stay byte-identical
        assert [l for l in lines if l.split("\t")[0] != s5.TID] == [l for l in new.splitlines(keepends=True) if l.split("\t")[0] != s5.TID]
        path.write_text(new, encoding="utf-8")
        return hit

    for p in (LIVE_DIR / "TREE_REGISTRY.tsv", REPO_DIR / "TREE_REGISTRY.tsv"):
        print("[tsv]", p.name, rewrite_tsv(p))

    precomp_block = None
    for p, has_row in ((LIVE_DIR / "TREE_REGISTRY.json", True), (REPO_DIR / "TREE_REGISTRY.json", False)):
        d = json.loads(p.read_text(encoding="utf-8"))
        others = {k: json.dumps(v, sort_keys=True, ensure_ascii=False) for k, v in d.items() if k != s5.TID}
        ent = d[s5.TID]
        ent["precomp"]["leaf_names"] = leaves
        ent["precomp"]["n_leaf"] = len(leaves)
        ent["precomp"]["size"] = pc.stat().st_size
        ent["precomp"]["rebuilt"] = STAMP
        if has_row:
            ent["row"] = s5.ROW
        shutil.copy2(p, str(p) + f".bak-pre-{STAMP}")
        p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
        d2 = json.loads(p.read_text(encoding="utf-8"))
        assert {k: json.dumps(v, sort_keys=True, ensure_ascii=False) for k, v in d2.items() if k != s5.TID} == others, p
        assert d2[s5.TID]["precomp"]["leaf_names"] == leaves
        precomp_block = d2[s5.TID]["precomp"]
        print("[json]", p.name, "leaf_names updated, other trees untouched")

    sp_ = SIDE_DIR / f"{s5.TID}__leaf_to_cl.json"
    sc = json.loads(sp_.read_text(encoding="utf-8"))
    ids_before = {k: v["cl_id"] for k, v in sc["map"].items() if k != OLD_LEAF}
    sc["map"] = {l[0]: {"cl_id": l[1], "label": l[2], "confidence": l[3],
                        "evidence": l[4], "query_term": l[2]} for l in s5.LEAVES}
    sc["n_leaves"] = len(s5.LEAVES)
    sc["n_resolved"] = sum(1 for l in s5.LEAVES if l[1])
    sc["n_unresolved"] = sum(1 for l in s5.LEAVES if not l[1])
    sc["rebuild"] = {"stamp": STAMP, "reason": "myeloid leaf relabelled after the C3 identity audit"}
    shutil.copy2(sp_, str(sp_) + f".bak-pre-{STAMP}")
    sp_.write_text(json.dumps(sc, ensure_ascii=False, indent=1), encoding="utf-8")
    sc2 = json.loads(sp_.read_text(encoding="utf-8"))
    assert OLD_LEAF not in sc2["map"] and NEW_LEAF in sc2["map"]
    assert {k: v["cl_id"] for k, v in sc2["map"].items() if k != NEW_LEAF} == ids_before
    print("[sidecar] map rebuilt,", len(sc2["map"]), "leaves; untouched CL ids identical")

    uni = REPO_DIR / "leaf_to_cl_unified.tsv"
    raw = uni.read_text(encoding="utf-8")
    lines = raw.splitlines(keepends=True)
    hdr = lines[0].rstrip("\n").split("\t")
    keep = [l for l in lines[1:] if not l.startswith(f"{s5.TID}\t")]
    add = "".join("\t".join([s5.TID, "REFERENCE_ONLY", l[0], l[1], l[2], l[3],
                             l[4].replace("\t", " "), "True", ""]) + "\n" for l in s5.LEAVES)
    uni.write_text(lines[0] + "".join(keep) + add, encoding="utf-8")
    got = [r for r in csv.DictReader(open(uni, encoding="utf-8"), delimiter="\t") if r["tree_id"] == s5.TID]
    assert len(got) == len(s5.LEAVES) and got[0]["leaf"] == leaves[0]
    print("[unified]", len(got), "rows rewritten for", s5.TID)

    json.dump({"stamp": STAMP, "relabelled_cells": len(changed), "old_leaf": OLD_LEAF,
               "new_leaf": NEW_LEAF, "xdigest_unchanged": new_x, "n_cells": int(ref.n_obs),
               "precomp_size": pc.stat().st_size,
               "sha": {"ref": sha(target), "precomp": sha(pc)}},
              open(W / f"REBUILD_{STAMP}.json", "w"), ensure_ascii=False, indent=1)
    print("\n[done] REBUILD_%s.json written; now run s8_verify_registration.py" % STAMP)
    return 0


if __name__ == "__main__":
    sys.exit(main())