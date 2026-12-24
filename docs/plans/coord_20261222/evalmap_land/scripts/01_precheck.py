#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R13 KB-EVALMAP-LAND · step 1: pre-flight sha snapshot of every frozen input (read-only).

Writes PRECHECK.sha256 into the delivery directory. Fails (exit 2) if any frozen input's
sha256 differs from the value recorded by R11 (00_README.md 冻结源件与哈希) — i.e. someone
edited a frozen artifact before we started.

口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。
"""
import hashlib
import os
import sys

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PREV = "/mnt/D/EyeKB/plans/coord_20261222/cl_eval_mapping"

EXPECTED = {
    "/mnt/D/EyeKB/kb/markers/markers_cl_alignment_v2_unified.json":
        "cd05ad71ae779e24e38dfa5074c3517e47baead0ea10c16d6c41eda240d0c93f",
    "/mnt/D/EyeKB/kb/markers/markers_cl_alignment_v1.json":
        "64f077e8ce91ad07892d66b2ec4ec6d54d27e31ccf36fbab123d8741a4b8ddc3",
    "/mnt/D/EyeKB/kb/markers/markers_v10_antseg_increment.json":
        "47fa566e18ef361780169faeb813160547a55ede2eb7257e5eb1bdd17e5efe89",
    "/mnt/D/EyeKB/kb/markers/markers_v11_lensiris_increment.json":
        "76ce53bd19b427bca24d529b4c67778dbbfb5d8bc24607dd3743f6a1abf44470",
    "/mnt/D/EyeKB/kb/markers/markers_v12_holefill_increment.json":
        "98f01fb2ca1e1f6521e4f68c174d19ca5fed95f5867cafbcc1860ddfafac2c87",
    "/mnt/D/EyeKB/kb/markers/markers_v13_onfibro_increment.json":
        "5acce05ffafc1a100674a876eb77a2d8c45b297adcbf4f5a77e7fa1a23194ab7",
    "/mnt/D/OcularKB/ocularkb/rag/ontology/cl-base.obo":
        "c6274fb65cdf740b983a06b74cb678814249d7f8e580c2ec9de54bf204a2b1c7",
    "/mnt/D/EyeKB/plans/devline_ont_20261002/downloads/cl.obo":
        "7e19b4aef8e7fe7720b0c4474c6a5b8713c904ea9ab7b7d5d96f2cb28b8fc51f",
    "/mnt/D/EyeKB/plans/p0_4_external_run/08_score/PER_CLUSTER.tsv":
        "9ed1c8a56d1e5aa89ca3c61a52c09c26fbe4cedd7fd8cc9c7c97a82df26aa6f4",
    "/mnt/D/EyeKB/plans/p0_4_external_run/08_score/FIVE_CATEGORY.tsv":
        "0254c56a36b5cb17ef6a355c6ff0ba15578a3815951ea85e5d469e7a4d8bfe59",
    "/mnt/D/EyeKB/plans/p0_4_external_run/08_score/LABEL_MAP_A4_v1.tsv":
        "e4e443092f3c3039e656dae75a305fbd0af772cf0ace4a2264aa4fc9d1d080f6",
    "/mnt/D/EyeKB/plans/p0_4_external_run/08_score/CANDIDATE_SET.tsv":
        "3fd46cfe4b0d8cf38d5e48f99af22f16b78f41332e7f5942615d9a401dbf5583",
    "/mnt/D/EyeKB/plans/p0_4_external_run/03_blind/A4/truth_per_cell.tsv":
        "e42918895f92cf38b6422d8ee303020f51e28f21fd4d755c55503bf5b8ac0e04",
    "/mnt/D/EyeKB/plans/p0_4_external_run/08_score/cell_cluster.tsv":
        "25f9739faef0b9a4a1b27218975818eff1101209fd6326ed96bfdfc7ffabe8c7",
    "/mnt/D/EyeKB/plans/w7_leaf_cl_20261206/CN-v2__leaf_to_cl.json":
        "d2ec02445ae3355ad56bfa3018e1668ba5656a998c06c6caebd4271e8f028cbe",
    "/mnt/D/EyeKB/plans/coord_20261222/P1_MAIN_TABLE_LINEAGE_20261222/SENSITIVITY_KEPT_SEPARATE.tsv":
        "21a7198acf72bf3e57dbeec28bb25ec172ec4721d82efe962c519fa78b67b035",
}

# R11 delivery files (immutable inputs of this card)
R11_FILES = [
    "00_README.md", "02_EVAL_MAPPING_SPEC_v0.1.md", "02b_EVAL_MAPPING_SCHEMA_v0.1.json",
    "03_ADJUDICATION_PLAN_v0.1.md", "04_CANDIDATE_UNIVERSE_WORKLIST.tsv",
    "05_SENSITIVITY_A4_READONLY.md", "05_SENSITIVITY_A4_READONLY.tsv",
    "05b_GUARD_HOP_CHECK.tsv", "06_WORDING_AND_BOUNDARY.md",
    "01_INVENTORY_COUNTS.tsv", "01_A4_AFFECTED_CLUSTERS.tsv",
    "01_KEPT_SEPARATE_UNIFIED.tsv", "01_KEPT_SEPARATE_OTHER_SENSE_INCREMENT.tsv",
    "01_KEPT_SEPARATE_INVENTORY.md", "MANIFEST.sha256",
]


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    bad, lines = [], []
    for p, exp in sorted(EXPECTED.items()):
        if not os.path.exists(p):
            bad.append(f"MISSING {p}")
            continue
        got = sha(p)
        lines.append(f"{got}  {p}")
        if got != exp:
            bad.append(f"MISMATCH {p}\n  expected {exp}\n  got      {got}")
    for fn in R11_FILES:
        p = os.path.join(PREV, fn)
        if not os.path.exists(p):
            bad.append(f"MISSING_R11 {p}")
            continue
        lines.append(f"{sha(p)}  {p}")
    with open(os.path.join(OUT, "PRECHECK.sha256"), "w", encoding="utf-8") as f:
        f.write("# R13 KB-EVALMAP-LAND pre-flight snapshot (frozen inputs, read-only)\n")
        f.write("# note: these are shell `sha256sum -c` compatible canonical lines\n")
        for ln in lines:
            f.write(ln + "\n")
    print(f"[precheck] {len(lines)} files hashed -> PRECHECK.sha256")
    if bad:
        print("[precheck] FAIL:")
        for b in bad:
            print("  " + b)
        sys.exit(2)
    print("[precheck] OK: every frozen input matches the sha256 recorded by R11")


if __name__ == "__main__":
    main()
