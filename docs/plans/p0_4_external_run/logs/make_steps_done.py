#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""STEPS_DONE.tsv：逐条记录 STEPS.tsv S00..S16 的执行状态（A4-only：B1 未获批准 → B1 相关步 SKIPPED）。"""
import csv
import hashlib
import os

RUN = "/mnt/D/EyeKB/plans/p0_4_external_run"


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


rows = [
    ("S00", "DONE", "G0-1..G0-5 全 PASS：MANIFEST 21/21 OK；HEAD=4c1782ee；core=21418c65；EYEKB_* 空；df 622G",
     "00_approval/APPROVAL_CHECK.txt; logs/ENV_LOG.txt; logs/GIT_HEAD.txt"),
    ("S01", "DONE", "RUN_ROOT 目录 + ENV_LOG(0B) + GIT_HEAD", "logs/ENV_LOG.txt; logs/GIT_HEAD.txt"),
    ("S02", "DONE", "A4 4 件全部下完（3 h5 + 1 rds）；单流 curl --limit-rate 2M -C -，串行，卷间 sleep 5；2 次 rc=56 后 -C - 续传成功",
     "01_download/A4/{3 h5,1 rds}; 01_download/A4/DOWNLOAD.log"),
    ("S03", "SKIPPED", "B1 未获批准（G0-1：B1 2.47GB 未批，禁止下载）→ 未下载、未跑 B1 任何步", "00_approval/APPROVAL_CHECK.txt"),
    ("S04", "DONE", "sha256/bytes 落 DOWNLOAD_RECORD.tsv + SHA256SUMS.local + BYTES.local", "01_download/DOWNLOAD_RECORD.tsv"),
    ("S05", "DONE", "3 h5→h5ad + audit_obs（obs 空、整数 counts、GeneExpression 36601 + AntibodyCapture 9）；rds meta 列 10 列（celltype/RNA_snn_res.1/Lectin_clusters/orig.ident…）；OBS-1..OBS-4 全过",
     "02_audit/A4_*.audit.tsv; 02_audit/A4_rds_meta_cols.tsv"),
    ("S06", "SKIPPED", "B1 未下载（OBS-5..OBS-7 不适用）", "—"),
    ("S07", "DONE", "dim2/dim3/dim5/dim6 回填：dim3=INDEPENDENT（rds 逐细胞 celltype，10 类，与簇号分列）；dim5=COMPATIBLE（C1 0.924/C2 0.038）；dim6=8 mapped/2 unmappable",
     "02_audit/INDEPENDENCE_REGISTRY_A4_updated.tsv"),
    ("S08", "DONE", "A4 盲件：3 h5 仅 Gene Expression 合并 26,628 细胞；obs=sample/donor 无作者标签；barcode 对齐 rds→h5 3/3 供者 100%（22,042/22,042）；ST-5 PASS",
     "03_blind/A4/input_blind.h5ad; truth_per_cell.tsv; BUILD_SUMMARY.json"),
    ("S09", "SKIPPED", "B1 未下载", "—"),
    ("S10", "DONE", "闸四臂中 A4 两臂：A4×CN-v2 COMPATIBLE（C1=0.924,C2=0.038,C3=0.828）；A4×CN-v3 OUT_OF_DOMAIN（C1=0.837,C2=0.712,C3=0.155，预注册预期的跨计数模式诊断臂）；B1 两臂 SKIPPED",
     "04_gate/MODE_GATE.json; 04_gate/A4_CN-v2.log; 04_gate/A4_CN-v3.log"),
    ("S11", "DONE", "LABEL_MAP_A4_v1.tsv：obs 10 个论文缩写按 OBS-2 可解释别名展开 → 冻结 resolve_label → 8 mapped / 2 unmappable（= §4.3 预测）",
     "08_score/LABEL_MAP_A4_v1.tsv"),
    ("S12", "DONE", "KB 两跑（零 LLM，human/ocular_surface）：两跑 cluster_markers.csv / processed.h5ad / cluster_sizes.csv 逐字节相同；N_FROZEN=18 簇 / 26,329 细胞",
     "05_kb/A4_run1, A4_run2; 08_score/N_FROZEN.json"),
    ("S13", "DONE", "树通道：A4→CN-v2（主，68s，26,628 细胞全部分配，id_match=exact）+ CN-v3（副诊断）；未传 --anchor-layer；仅 --tree-id 显式",
     "06_tree/A4_CN-v2/tree_CN-v2.json; 06_tree/A4_CN-v3/tree_CN-v3.json"),
    ("S14", "DONE", "公平 marker 基线：与 KB 同输入（cluster_markers top-10 / 同候选类集合 91 / 同基因宇宙）；18 簇，2 abstain，4 簇平票（字典序）",
     "07_baseline/BASELINE_TOP1.tsv; CANDIDATE_SET.tsv"),
    ("S15", "DONE", "五类评分 + 配对：表 A/B/D/E + PER_CLUSTER + PAIRED_2x2 + UNION_UPPER_BOUND + DIAGNOSTIC_CNv3；五类之和 = N（18 / cell 22,042）",
     "08_score/FIVE_CATEGORY.tsv; TABLE_B_endpoints.tsv; TABLE_D_per_donor.tsv; PER_CLUSTER.tsv; PAIRED_2x2.tsv"),
    ("S16", "DONE", "报告 + MANIFEST：09_report/REPORT_P0_4_A4_20261222.md + RUN_MANIFEST.tsv + MANIFEST.sha256",
     "09_report/REPORT_P0_4_A4_20261222.md; RUN_MANIFEST.tsv; MANIFEST.sha256"),
]

out = []
for st, status, note, art in rows:
    out.append({"step": st, "status": status, "note": note, "artifact": art})
with open(os.path.join(RUN, "STEPS_DONE.tsv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["step", "status", "note", "artifact"], delimiter="\t")
    w.writeheader()
    w.writerows(out)
print("wrote STEPS_DONE.tsv", len(out), "rows")
