#!/usr/bin/env python3
"""KB-B1-BOUNDARY-AMEND · N/T 语义只读核实（obs 元数据层，不重算任何闸读数）

做什么：
  - 只读 B1 主卷 h5ad 的 obs 列（sample / donor_id / retina_region / disease /
    disease_ontology_term_id / suspension_type / assay / development_stage / development_stage_ontology_term_id）
  - 交叉表 sample × retina_region，检验「N/T 后缀 = nasal / temporal」是否成立
  - 逐样本给出 donor/区域/核数，并统计 disease 列取值（若非 normal 即触发一票否决）

输出（全部落本目录 tables/）：
  B1_AMEND_NT_SEMANTICS_SAMPLE_X_REGION.tsv   —— sample × retina_region 交叉表
  B1_AMEND_NT_SEMANTICS_CHECK.json            —— 机读结论（含 6 供者 N/T 配对核数）

不做：不读 X / raw/X 矩阵，不重跑域适配闸，不评分，不改前卡产物。
"""
import hashlib
import json
import os
import sys
import time

sys.dont_write_bytecode = True

import anndata as ad
import pandas as pd

BASE = "/mnt/D/EyeKB/plans/coord_20261224/B1_BOUNDARY_AMEND"
TAB = os.path.join(BASE, "tables")
B1 = "/mnt/D/EyeKB/plans/p0_4_external_run/01_download/B1/97fc8fab-39b6-4a99-b1e2-2c9bf260cc96.h5ad"
COLS = [
    "sample", "donor_id", "retina_region", "disease", "disease_ontology_term_id",
    "suspension_type", "assay", "development_stage", "development_stage_ontology_term_id",
]

t0 = time.time()
a = ad.read_h5ad(B1, backed="r")
obs = a.obs[COLS].copy()
a.file.close()

obs["sample"] = obs["sample"].astype(str)
obs["donor_id"] = obs["donor_id"].astype(str)
obs["retina_region"] = obs["retina_region"].astype(str)

ct = pd.crosstab(obs["sample"], obs["retina_region"])
ct.insert(0, "donor_id", obs.groupby("sample", observed=True)["donor_id"].first())
ct["n_cells"] = obs.groupby("sample", observed=True).size()
ct = ct.reset_index().sort_values(["donor_id", "sample"])
ct["nt_suffix"] = ct["sample"].str.extract(r"([NT])$", expand=False)
# 后缀 → 区域一致判定：N 应只出现在 nasal 列，T 只出现在 temporal 列
for reg in ["nasal retina", "temporal retina", "whole retina"]:
    if reg not in ct.columns:
        ct[reg] = 0
n_rows = ct[ct["nt_suffix"] == "N"]
t_rows = ct[ct["nt_suffix"] == "T"]
check = {
    "n_samples": int(len(ct)),
    "n_donors": int(obs["donor_id"].nunique()),
    "n_cells": int(len(obs)),
    "n_samples_with_N_suffix": int(len(n_rows)),
    "n_samples_with_T_suffix": int(len(t_rows)),
    "N_suffix_all_nasal_only": bool(len(n_rows) > 0 and (n_rows["nasal retina"] > 0).all()
                                     and (n_rows["temporal retina"] == 0).all()
                                     and (n_rows["whole retina"] == 0).all()),
    "T_suffix_all_temporal_only": bool(len(t_rows) > 0 and (t_rows["temporal retina"] > 0).all()
                                        and (t_rows["nasal retina"] == 0).all()
                                        and (t_rows["whole retina"] == 0).all()),
    "N_suffix_cells": int(n_rows["nasal retina"].sum()),
    "T_suffix_cells": int(t_rows["temporal retina"].sum()),
    "whole_retina_cells": int(ct["whole retina"].sum()),
    "donors_with_both_N_and_T": sorted(
        set(n_rows["donor_id"]) & set(t_rows["donor_id"])
    ),
    "disease_values": {str(k): int(v) for k, v in obs["disease"].value_counts().items()},
    "disease_onto_values": {str(k): int(v) for k, v in obs["disease_ontology_term_id"].value_counts().items()},
    "retina_region_values": {str(k): int(v) for k, v in obs["retina_region"].value_counts().items()},
    "suspension_type_values": {str(k): int(v) for k, v in obs["suspension_type"].value_counts().items()},
    "assay_values": {str(k): int(v) for k, v in obs["assay"].value_counts().items()},
    "dev_stage_n": int(obs["development_stage"].nunique()),
    "dev_stage_values": {str(k): int(v) for k, v in obs["development_stage"].value_counts().items()},
}

out_tsv = os.path.join(TAB, "B1_AMEND_NT_SEMANTICS_SAMPLE_X_REGION.tsv")
ct.to_csv(out_tsv, sep="\t", index=False)

check["verdict_nt_semantics"] = (
    "N/T = nasal/temporal (NAMED_SIDES) — confirmed by sample x retina_region crosstab"
    if check["N_suffix_all_nasal_only"] and check["T_suffix_all_temporal_only"]
    else "NOT_CONFIRMED_BY_CROSSTAB"
)
check["disease_gate_affected"] = bool(set(check["disease_values"]) != {"normal"})
check["output_tsv"] = out_tsv
print(json.dumps(check, ensure_ascii=False, indent=1))
print("elapsed_s=%.2f" % (time.time() - t0))
with open(os.path.join(TAB, "B1_AMEND_NT_SEMANTICS_CHECK.json"), "w") as f:
    json.dump(check, f, ensure_ascii=False, indent=1)
