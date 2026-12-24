#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KB-K1-ABLATION / step 5: run meta + MANIFEST.sha256 (manifest written last, no tee after)."""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util as _ilu  # noqa: E402

sp = _ilu.spec_from_file_location("k1_common", os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                            "00_common.py"))
K1 = _ilu.module_from_spec(sp)
sp.loader.exec_module(K1)
ROOT = K1.ROOT

INPUTS = {
    "core": K1.REPO + "/mcp_server/eyekb_core.py",
    "align": K1.ALIGN,
    "antseg_lib": K1.ANTSEG,
    "crosswalk": K1.CROSSWALK,
    "a4_evidence_report": K1.A4 + "/05_kb/A4_run1/annotation_evidence_report.json",
    "a4_per_cluster": K1.A4 + "/08_score/PER_CLUSTER.tsv",
    "a4_five_category": K1.A4 + "/08_score/FIVE_CATEGORY.tsv",
    "a4_label_map": K1.A4 + "/08_score/LABEL_MAP_A4_v1.tsv",
    "a4_frozen_report": K1.A4 + "/09_report/REPORT_P0_4_A4_20261222.md",
    "joint28": K1.JOINT28,
    "frozen_main_table": "/mnt/D/EyeKB/plans/coord_20261222/P1_MAIN_TABLE_LINEAGE_20261222/MAIN_RESULT_TABLE.tsv",
    "out_review": "/mnt/D/EyeKB/plans/coord_20261222/OUT_REVIEW_FIX_A4_20261222.md",
    "plan_v0_2": "/mnt/D/EyeKB/plans/coord_20261222/PLAN_FIX_A4_BOTH_ARMS_v0.2_20261222.md",
}


def main():
    meta = {
        "task": "t_9e84cab0",
        "card": "R9 KB-K1-ABLATION",
        "generated_at_utc": subprocess.run(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"],
                                           capture_output=True, text=True).stdout.strip(),
        "core_commit": subprocess.run(["git", "-C", K1.REPO, "rev-parse", "HEAD"],
                                      capture_output=True, text=True).stdout.strip(),
        "core_git_status": subprocess.run(["git", "-C", K1.REPO, "status", "--short"],
                                          capture_output=True, text=True).stdout.strip(),
        "core_git_status_note": "pre-existing dirty lines are NOT from this card; this card wrote "
                                "only under /mnt/D/EyeKB/plans/coord_20261222/k1_ablation/",
        "env_switches": {k: v for k, v in os.environ.items() if k.startswith("EYEKB_")},
        "inputs_sha256": {k: K1.sha(p) for k, p in INPUTS.items()},
        "inputs_exists": {k: os.path.exists(p) for k, p in INPUTS.items()},
        "variants": list(K1.VARIANTS),
        "variants_sensitivity_non_primary": list(K1.VARIANTS_SENS),
        "a4_summary": json.load(open(ROOT + "/work/a4_2x2_summary.json", encoding="utf-8"))["summary"],
        "corpus28_summary": json.load(open(ROOT + "/work/corpus28_2x2_summary.json",
                                           encoding="utf-8"))["overall"],
        "corpus28_byte_identity": json.load(open(ROOT + "/work/corpus28_2x2_summary.json",
                                                 encoding="utf-8"))["byte_identity"],
        "a4_k1a_permissive": json.load(open(ROOT + "/work/aux_summary.json",
                                            encoding="utf-8"))["a4_k1a_permissive"],
        "recompute": "cd scripts && for f in 01_a4_k1_2x2.py 02_corpus28_k1_2x2.py "
                     "03_aux_tables.py 04_matrices.py 05_run_meta.py; do /usr/bin/python3 $f; done",
    }
    json.dump(meta, open(ROOT + "/work/run_meta.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("run_meta written")

    # manifest (last step; excludes itself and logs)
    EXCLUDE = {"MANIFEST.sha256", "05_run_meta.log"}   # self + the log this script is writing
    files = []
    for dp, dn, fn in os.walk(ROOT):
        if "__pycache__" in dp:          # regenerated on every rerun -> must not be pinned
            continue
        for f in fn:
            if f in EXCLUDE:
                continue
            files.append(os.path.join(dp, f))
    files.sort()
    lines = []
    for p in files:
        rel = os.path.relpath(p, ROOT)
        lines.append("%s  %s" % (K1.sha(p), rel))
    with open(ROOT + "/MANIFEST.sha256", "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("manifest entries:", len(lines))


if __name__ == "__main__":
    main()
