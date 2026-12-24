#!/usr/bin/env python3
# donor set / sample nesting / stage / region checks (metadata only)
import json
import pandas as pd
import anndata as ad

M = "/mnt/D/EyeKB/plans/coord_20261223/B1_PRESCREEN"
a = ad.read_h5ad("/mnt/D/EyeKB/plans/p0_4_external_run/01_download/B1/97fc8fab-39b6-4a99-b1e2-2c9bf260cc96.h5ad", backed="r")
obs = a.obs
meta = json.load(open("/mnt/D/EyeKB/plans/external_cohort_scout_20261221/work/cxg_datasets_20261221.json"))
row = [x for x in meta if str(x.get("dataset_id", "")).startswith("97fc8fab")][0]
obs_don = set(obs["donor_id"].astype(str).unique())
meta_don = set(row["donor_id"])
ds = pd.crosstab(obs["donor_id"], obs["development_stage"])
stages_per_donor = (ds > 0).sum(axis=1)
sr = pd.crosstab(obs["sample"], obs["retina_region"])
out = {
    "n_obs_donor_unique": len(obs_don),
    "n_meta_donor_unique": len(meta_don),
    "donor_set_equal": obs_don == meta_don,
    "meta_minus_obs": sorted(meta_don - obs_don),
    "obs_minus_meta": sorted(obs_don - meta_don),
    "stages_per_donor_hist": {str(k): int(v) for k, v in stages_per_donor.value_counts().items()},
    "sample_region_pairs_per_sample_gt1": int((sr > 0).sum(axis=1).gt(1).sum()),
    "n_sample": int(obs["sample"].nunique()),
    "n_donor": int(obs["donor_id"].nunique()),
    "sample_donor_pairs": int(obs.groupby(["sample", "donor_id"], observed=True).ngroups),
}
json.dump(out, open(f"{M}/02_meta/obs_donor_set_equals_metadata.json", "w"), ensure_ascii=False, indent=2)
print(json.dumps(out, ensure_ascii=False, indent=2))
a.file.close()
