#!/usr/bin/env python3
import json
import pandas as pd
import anndata as ad

M = "/mnt/D/EyeKB/plans/coord_20261223/B1_PRESCREEN"
H5 = "/mnt/D/EyeKB/plans/p0_4_external_run/01_download/B1/97fc8fab-39b6-4a99-b1e2-2c9bf260cc96.h5ad"
a = ad.read_h5ad(H5, backed="r")
obs = a.obs
pairs = obs[["cell_type", "cell_type_ontology_term_id"]].astype(str).drop_duplicates().sort_values("cell_type")
lm = pd.read_csv("/mnt/D/EyeKB/plans/coord_20261221/p0_4_prereg_20261221/work/LABELMAP_DRAFT_B1_v0.tsv", sep="\t")
draft = set(zip(lm.iloc[:, 0].astype(str), lm.iloc[:, 1].astype(str)))
obs_set = set(zip(pairs["cell_type"], pairs["cell_type_ontology_term_id"]))
out = {
    "n_pairs_obs": len(obs_set),
    "n_pairs_draft": len(draft),
    "draft_only": sorted(list(draft - obs_set)),
    "obs_only": sorted(list(obs_set - draft)),
    "match": draft == obs_set,
    "obs_pairs": [{"cell_type": c, "ontology_term_id": t} for c, t in sorted(obs_set)],
}
json.dump(out, open(f"{M}/02_meta/B1_label_pairs_match_draft.json", "w"), ensure_ascii=False, indent=2)
print(out["match"], out["n_pairs_obs"])
a.file.close()
