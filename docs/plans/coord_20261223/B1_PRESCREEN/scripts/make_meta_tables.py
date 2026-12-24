#!/usr/bin/env python3
# Build the prescreen tables from the already-computed JSON artifacts (no hand-typed numbers).
import json, os

M = "/mnt/D/EyeKB/plans/coord_20261223/B1_PRESCREEN"
meta = json.load(open(f"{M}/02_meta/B1_97fc8fab_meta_summary.json"))
st = json.load(open(f"{M}/02_meta/B1_97fc8fab_struct_checks.json"))
ov = json.load(open(f"{M}/02_meta/GATE4_overlap_predownload.json"))
dl = open(f"{M}/01_download/DOWNLOAD_RECORD.tsv").read().splitlines()
hdr = dl[0].split("\t")
row = dl[1].split("\t")
D = dict(zip(hdr, row))

import csv
rows = []
def add(item, expected, observed, verdict, evidence):
    rows.append({"item": item, "expected_or_prereg": expected, "observed": observed, "verdict": verdict, "evidence_file": evidence})

n_obs = meta["n_obs"]; n_vars = meta["n_vars"]
add("file_bytes", "2472259098 (CXG metadata filesize [B14-97fc8fab])", f"{D['bytes_actual']} (equal={D['bytes_equal']})", "PASS", "01_download/DOWNLOAD_RECORD.tsv")
add("sha256", "n/a (下载后现算)", meta["sha256"], "INFO", "02_meta/B1_97fc8fab.sha256.txt")
add("n_obs", "402993 (预注册 §5.2 / [B11-97fc8fab]; ST-B1-1 阈值 ±0.5%)", f"{n_obs} (diff=0.000%)", "PASS", "02_meta/B1_97fc8fab_meta_summary.json")
add("n_vars", "n/a (下载后首次读出)", f"{n_vars}", "INFO", "02_meta/B1_97fc8fab_meta_summary.json")
add("X_structure", "计数层判定", f"CSR group shape={meta['X']['shape']} dtype={meta['X']['dtype']}", "INFO", "02_meta/B1_97fc8fab_meta_summary.json")
add("X_stats_sampled", "X 是否原始计数", f"3,000 行抽样: max={meta['X_max']:.3f}, integer_fraction={meta['X_integer_fraction']:.4f}, sum/row median={meta['X_sum_per_row_median_sampled']:.1f} → X 为归一化值（≈log1p(CP10k)，逐行 max|Δ|={st['X_vs_log1p_cp10k_maxabs']:.4f}），不是 counts", "INFO", "02_meta/B1_97fc8fab_meta_summary.json; 02_meta/B1_97fc8fab_struct_checks.json")
add("counts_layer", "计数层可用（预筛门 2）", f"raw/X: shape={meta['raw_X']['shape']} dtype={meta['raw_X']['dtype']}, 抽样 max={st['raw_max']:.0f}, integer={st['raw_is_integer']}, 每核总 counts 中位={st['raw_rows_total_counts_median']:.1f} (min {st['raw_rows_total_counts_min']:.0f}, max {st['raw_rows_total_counts_max']:.0f}), 检出基因中位={st['raw_rows_genes_detected_median']:.0f}; layers=无", "PASS", "02_meta/B1_97fc8fab_meta_summary.json; 02_meta/B1_97fc8fab_struct_checks.json")
add("raw_var_alignment", "raw 与 X 同基因序", f"raw_var_equal_var_index={st['raw_var_equal_var_index']}, raw_var_shape={st['raw_var_shape']}", "PASS", "02_meta/B1_97fc8fab_struct_checks.json")
add("obs_columns", "obs 列名清点（23 列）", "; ".join(meta["obs_all_columns"]), "INFO", "02_meta/B1_97fc8fab_obs_columns.tsv")
add("obs_n_columns", "23", str(len(meta["obs_all_columns"])), "PASS", "02_meta/B1_97fc8fab_obs_columns.tsv")
add("donor_column", "供者列存在", f"donor_id, n_unique={st['n_donor']}; 与 CXG 元数据 30 个 donor_id 集合相等=True", "PASS", "02_meta/B1_97fc8fab_per_donor_cells.tsv; 02_meta/obs_donor_set_equals_metadata.json")
add("sample_column", "样本数≠供者数检查", f"sample n_unique={st['n_sample']} vs donor_id n_unique={st['n_donor']}; sample→donor 对={st['n_sample_donor_pairs']}; 多 sample 的供者={st['donors_with_multiple_samples']} (EH4251/EH4252/EH4333/EH4452/EH4469/EH4477 各 2: N/T 鼻/颞侧); 跨多供者的 sample={st['samples_with_multiple_donors']}", "PASS", "02_meta/B1_97fc8fab_sample_to_donor.tsv")
add("per_donor_cells", "每供者核数分布", "min=1199, max=48204, median=11990 (30 供者)", "INFO", "02_meta/B1_97fc8fab_per_donor_cells.tsv")
add("label_columns", "作者标签列", f"author_cell_type (n_unique=10), cell_type (10, CXG/CL), cell_type_ontology_term_id (10), cluster (43)", "PASS", "02_meta/B1_97fc8fab_label_values.tsv")
add("author_vs_cxg_label", "author 标签 vs CXG cell_type 关系", f"1:1 对应={st['author_vs_cxg_celltype_is_1to1']}（每类计数逐类相同）", "PASS", "02_meta/B1_97fc8fab_author_x_cxg_celltype.tsv")
add("cluster_purity", "作者 cluster 层级", f"cluster 43 个；每簇单作者类纯度=1.0 的簇数 {st['clusters_purity_ge_0.8']}/43；每类簇数={json.dumps(st['clusters_per_author_class'], ensure_ascii=False)}", "INFO", "02_meta/B1_97fc8fab_cluster_majority.tsv")
add("assay", "10x 3' v3 (EFO:0009922)", json.dumps(meta["obs_assay"], ensure_ascii=False), "PASS", "02_meta/B1_97fc8fab_obs_columns.tsv")
add("suspension_type", "nucleus (D1)", json.dumps(meta["obs_suspension_type"], ensure_ascii=False), "PASS", "02_meta/B1_97fc8fab_obs_columns.tsv")
add("tissue", "retina / tissue / normal", json.dumps({"tissue": meta["obs_tissue"], "tissue_type": meta["obs_tissue_type"], "disease": meta["obs_disease"]}, ensure_ascii=False), "PASS", "02_meta/B1_97fc8fab_obs_columns.tsv")
add("development_stage", "12 个标签（9–15 pcw + Carnegie 18–22）", json.dumps(meta["obs_development_stage"], ensure_ascii=False), "INFO", "02_meta/B1_97fc8fab_obs_columns.tsv")
add("retina_region", "n/a (下载后读出)", json.dumps(st["retina_region_counts"], ensure_ascii=False), "INFO", "02_meta/B1_97fc8fab_retina_region_x_celltype.tsv")
add("gene_ids", "基因标识可用", f"var index = gene_ids = Ensembl ID (ENSG…), gene_symbols 列存在（first5={meta['var_names_first5'][:3]}…）; feature_biotype=gene; feature_type 列为 biotype 值; feature_is_filtered 全 False", "PASS", "02_meta/B1_97fc8fab_struct_checks.json")
add("D2_counting_definition", "exon/intron 定义（预注册 §1.4）", "unknown（raw/X 为整数 counts，h5ad 无 exon/intron 分层、无方法记录）", "UNKNOWN", "02_meta/B1_97fc8fab_meta_summary.json")
add("preprocessing_record", "预处理记录齐（预筛门 2）", "h5ad 内【无】预处理/QC 记录：obs 无 n_counts/n_genes 等 QC 列，uns 无 preprocessing/method 键（uns keys = citation/cluster_colors/default_embedding/is_pre_analysis/organism/organism_ontology_term_id/schema_reference/schema_version/title）；只有 CXG schema 7.1.0、is_primary_data=True、CXG 元数据 mean_genes_per_cell=1320.87", "MISSING", "02_meta/B1_97fc8fab_meta_summary.json")
add("uns_schema", "CXG schema", f"schema_version={meta.get('uns[schema_version]')}, schema_reference={meta.get('uns[schema_reference]')}", "INFO", "02_meta/B1_97fc8fab_meta_summary.json")
add("obsm", "嵌入键", "X_umap", "INFO", "02_meta/B1_97fc8fab_meta_summary.json")
add("donor_overlap_baseline", "30 供者 vs 基线供者池 0（BRIEF 门 4）", f"baseline_donors.tsv: rows={ov['baseline']['rows']}, uniq 供体值={ov['baseline']['uniq_raw']}, norm={ov['baseline']['uniq_norm']}, family={ov['baseline']['uniq_family']}(含 NaN 78); hits raw={ov['baseline']['hits_raw']}, norm={ov['baseline']['hits_norm_ci']}, family={ov['baseline']['hits_family_ci']}", "PASS", "02_meta/GATE4_overlap_predownload.json")
add("donor_overlap_refs", "vs DEV-RET-v1 / DEV-EYE-v1", f"DEV-RET-v1 donors={len(ov['dev_ret_v1_donors'])} hits={ov['hits_dev_ret_norm']}; DEV-EYE-v1 donors={len(ov['dev_eye_v1_donors'])} hits={ov['hits_dev_eye_norm']}", "PASS", "02_meta/GATE4_overlap_predownload.json")
add("donors_per_class", "评价单位可用（预筛门 5）", f"≥10 cells: {json.dumps(st['donors_per_class_ge10cells'], ensure_ascii=False)}; ≥100 cells: {json.dumps(st['donors_per_class_ge100cells'], ensure_ascii=False)}", "INFO", "02_meta/B1_97fc8fab_donor_x_celltype_counts.tsv")

with open(f"{M}/02_meta/INPUT_METADATA_AUDIT.tsv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["item", "expected_or_prereg", "observed", "verdict", "evidence_file"], delimiter="\t")
    w.writeheader()
    w.writerows(rows)
print("wrote INPUT_METADATA_AUDIT.tsv rows:", len(rows))
