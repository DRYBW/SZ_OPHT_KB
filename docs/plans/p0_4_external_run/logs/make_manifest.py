#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S16 前半：TABLE_E_binding.tsv（绑定卡九项）+ RUN_MANIFEST.tsv + STEPS_DONE.tsv"""
import csv
import hashlib
import json
import os
import subprocess

RUN = "/mnt/D/EyeKB/plans/p0_4_external_run"
PRE = "/mnt/D/EyeKB/plans/coord_20261221/p0_4_prereg_20261221"


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


bs = json.load(open(os.path.join(RUN, "03_blind/A4/BUILD_SUMMARY.json")))
gate = json.load(open(os.path.join(RUN, "04_gate/MODE_GATE.json")))
nf = json.load(open(os.path.join(RUN, "08_score/N_FROZEN.json")))
lm = json.load(open(os.path.join(RUN, "08_score/LABEL_MAP_A4_v1.meta.json")))
meta = json.load(open(os.path.join(RUN, "07_baseline/BASELINE_META.json")))
dl = list(csv.DictReader(open(os.path.join(RUN, "01_download/DOWNLOAD_RECORD.tsv")), delimiter="\t"))
gp = next(a for a in gate["arms"] if a["role"] == "PRIMARY")
ga = next(a for a in gate["arms"] if a["role"] == "ALT_diagnostic")

inp = "; ".join(f"{r['file']} = {r['bytes_actual']} B sha256 {r['sha256']}" for r in dl)

te = [
    ("1_input_data", inp),
    ("2_input_build", f"logs/build_blind_A4.py + logs/join_truth.py（3 h5 仅 Gene Expression 合并，obs=sample/donor，cell_id=<Donor>__<barcode>）；"
                      f"input_blind.h5ad sha256 {bs['sha256_input_blind_h5ad']}；truth_per_cell.tsv sha256 {bs['sha256_truth_per_cell_tsv']}；"
                      f"barcode 对齐 3/3 供者 100%"),
    ("3_tissue_stage_routing", "species=human, tissue=ocular_surface, stage=adult；tissue-scope 开关态=默认（logs/ENV_LOG.txt 0 字节）；"
                               "routing probe: ocular_surface→CN-v2（PREREG work/ROUTING_PROBES.tsv）"),
    ("4_decision_module", "run_pipeline.py → query_marker（零 LLM 默认路径，--species human --tissue ocular_surface，无 --top-genes-n 覆盖/无 --llm-assist）；"
                          f"run_summary.json 记录 effective_profile_id（05_kb/A4_run1/run_summary.json）"),
    ("5_reference_tree", f"KB 臂：否；树臂主：CN-v2（ref cn_ref_v2.h5ad sha256 {gp['ref']['sha256']}；leaf→CL sha256 "
                         f"{sha('/mnt/D/EyeKB/plans/w7_leaf_cl_20261206/CN-v2__leaf_to_cl.json')}）；"
                         f"副（诊断）：CN-v3（ref sha256 {ga['ref']['sha256']}）"),
    ("6_literature_evidence", "否（默认判级路径；search_literature 不参与；run_summary.json llm_assist=false）"),
    ("7_output_fields", "KB: annotation_evidence_report.json → clusters[].kb_marker.celltype_ranking[0].cell_type（TOP1）；VERDICT≡TOP1（默认态无独立字段）；"
                        "树: 簇内多数 leaf（work/map.json）→ leaf→CL 冻结件；基线: BASELINE_TOP1.tsv"),
    ("8_units_truth_map", f"研究 → 供者(3) → 簇(18) → 细胞(22,042)；真值= rds celltype 逐细胞标签→簇众数→CL；"
                          f"N 单位= 冻结 Leiden 簇 {nf['N_clusters']}；标签映射版本= LABEL_MAP_A4_v1.tsv（{lm['mapped']} mapped/{lm['unmappable']} unmappable，程序 sha {lm['procedure_sha256'][:12]}…）"),
    ("9_release_identity", "repo commit 4c1782eef94e37e8b50f0b600162e7255945eb24；core eyekb_core.py sha256 "
                           "21418c65f2ce25c5e2df9c49f909da514a7e5e5065187bdb4de158a325f753d8；"
                           "10 默认库 sha 见 07_baseline/BASELINE_META.json marker_libs；树/映射 sha 见 §5；"
                           "文献索引 v3.1_2026-12（不参与判级）"),
]
with open(os.path.join(RUN, "08_score/TABLE_E_binding.tsv"), "w", newline="") as f:
    w = csv.writer(f, delimiter="\t")
    w.writerow(["item", "value"])
    w.writerows(te)

# ---------------------------------------------------------------- RUN_MANIFEST.tsv
items = []


def add(item, path, note=""):
    ap = path if os.path.isabs(path) else os.path.join(RUN, path)
    items.append({"item": item, "path": ap,
                  "bytes": os.path.getsize(ap) if os.path.exists(ap) else "",
                  "sha256": sha(ap) if os.path.exists(ap) else "", "note": note})


add("approval_record", "00_approval/APPROVAL_CHECK.txt", "G0-1：只批 A4 4 件 0.52GB；B1 未批")
add("download_record", "01_download/DOWNLOAD_RECORD.tsv")
for r in dl:
    add(f"download_{r['file']}", f"01_download/A4/{r['file']}", f"{r['bytes_actual']} B ({r['bytes_expected']} GEO metadata)")
add("obs_audit_A4_donor2046", "02_audit/A4_GSE299152_Donor2046_filtered_feature_bc_matrix.h5.h5ad.audit.tsv")
add("obs_audit_A4_donor2206", "02_audit/A4_GSE299152_Donor2206_filtered_feature_bc_matrix.h5.h5ad.audit.tsv")
add("obs_audit_A4_donor3748", "02_audit/A4_GSE299152_Donor3748_filtered_feature_bc_matrix.h5.h5ad.audit.tsv")
add("rds_meta_cols", "02_audit/A4_rds_meta_cols.tsv")
add("independence_registry_updated", "02_audit/INDEPENDENCE_REGISTRY_A4_updated.tsv")
add("input_blind_h5ad", "03_blind/A4/input_blind.h5ad", "obs=sample,donor；无作者标签列")
add("truth_per_cell_tsv", "03_blind/A4/truth_per_cell.tsv")
add("build_summary", "03_blind/A4/BUILD_SUMMARY.json")
add("mode_gate_json", "04_gate/MODE_GATE.json", f"primary gate_state={gp['gate_state']}")
add("gate_log_A4_CN-v2", "04_gate/A4_CN-v2.log")
add("gate_log_A4_CN-v3", "04_gate/A4_CN-v3.log")
add("kb_run1_markers", "05_kb/A4_run1/stage_a/cluster_markers.csv")
add("kb_run1_processed", "05_kb/A4_run1/stage_a/processed.h5ad")
add("kb_run2_markers", "05_kb/A4_run2/stage_a/cluster_markers.csv")
add("kb_run1_evidence_report", "05_kb/A4_run1/annotation_evidence_report.json")
add("kb_run1_summary", "05_kb/A4_run1/run_summary.json")
add("tree_CN-v2_json", "06_tree/A4_CN-v2/tree_CN-v2.json")
add("tree_CN-v2_map", "06_tree/A4_CN-v2/work/map.json")
add("tree_CN-v3_json", "06_tree/A4_CN-v3/tree_CN-v3.json")
add("tree_CN-v3_map", "06_tree/A4_CN-v3/work/map.json")
add("baseline_top1", "07_baseline/BASELINE_TOP1.tsv")
add("baseline_meta", "07_baseline/BASELINE_META.json")
add("candidate_set", "08_score/CANDIDATE_SET.tsv", f"n={meta['candidate_set_n']}")
add("n_frozen", "08_score/N_FROZEN.json", f"N_clusters={nf['N_clusters']}，n_cells_qc={nf['n_cells_qc']}")
add("label_map_A4_v1", "08_score/LABEL_MAP_A4_v1.tsv", f"{lm['mapped']} mapped / {lm['unmappable']} unmappable")
add("per_cluster", "08_score/PER_CLUSTER.tsv")
add("five_category", "08_score/FIVE_CATEGORY.tsv")
add("table_B_endpoints", "08_score/TABLE_B_endpoints.tsv")
add("table_D_per_donor", "08_score/TABLE_D_per_donor.tsv")
add("table_E_binding", "08_score/TABLE_E_binding.tsv")
add("paired_2x2", "08_score/PAIRED_2x2.tsv")
add("union_upper_bound", "08_score/UNION_UPPER_BOUND.tsv")
add("diagnostic_cnv3_five_category", "08_score/DIAGNOSTIC_CNv3_FIVE_CATEGORY.tsv")
add("steps_done", "STEPS_DONE.tsv")
add("report", "09_report/REPORT_P0_4_A4_20261222.md")
for s in ["build_blind_A4.py", "join_truth.py", "verify_download_A4.py", "make_mode_gate.py",
          "make_n_frozen.py", "baseline_top1.py", "make_labelmap_A4.py", "score.py",
          "update_independence_registry.py", "dump_rds_meta.R"]:
    add(f"script_{s}", f"logs/{s}")
add("env_log", "logs/ENV_LOG.txt", "0 bytes = 无 EYEKB_* 开关")
add("git_head", "logs/GIT_HEAD.txt")

extra = [{"item": "prereg", "path": os.path.join(PRE, "PREREG_EXTERNAL_A4_GSE299152_v1.0.md"),
          "bytes": os.path.getsize(os.path.join(PRE, "PREREG_EXTERNAL_A4_GSE299152_v1.0.md")),
          "sha256": sha(os.path.join(PRE, "PREREG_EXTERNAL_A4_GSE299152_v1.0.md")), "note": "FROZEN v1.0"},
         {"item": "runbook", "path": os.path.join(PRE, "RUNBOOK_P0_4.md"),
          "bytes": os.path.getsize(os.path.join(PRE, "RUNBOOK_P0_4.md")),
          "sha256": sha(os.path.join(PRE, "RUNBOOK_P0_4.md")), "note": "FROZEN v1.0"},
         {"item": "steps_tsv", "path": os.path.join(PRE, "STEPS.tsv"),
          "bytes": os.path.getsize(os.path.join(PRE, "STEPS.tsv")),
          "sha256": sha(os.path.join(PRE, "STEPS.tsv")), "note": "FROZEN v1.0"},
         {"item": "eval_protocol", "path": "/mnt/D/EyeKB/plans/coord_20261221/EVAL_PROTOCOL_M1_20261221.md",
          "bytes": os.path.getsize("/mnt/D/EyeKB/plans/coord_20261221/EVAL_PROTOCOL_M1_20261221.md"),
          "sha256": sha("/mnt/D/EyeKB/plans/coord_20261221/EVAL_PROTOCOL_M1_20261221.md"), "note": "v1.0 frozen"}]
items = extra + items

with open(os.path.join(RUN, "RUN_MANIFEST.tsv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["item", "path", "bytes", "sha256", "note"], delimiter="\t")
    w.writeheader()
    w.writerows(items)
print("wrote TABLE_E_binding.tsv and RUN_MANIFEST.tsv items:", len(items))
