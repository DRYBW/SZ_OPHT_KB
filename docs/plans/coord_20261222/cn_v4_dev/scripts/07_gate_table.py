#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CN-v4 (KB-CN-v4-DEV) step 7: tidy the C1/C2 compatibility-gate readings into one table.

CN-v4 is judged on its OWN run (04_gate_cn_v4.log).  The frozen CN-v2 reading is quoted from
the frozen MODE_GATE.json (read-only) for side-by-side contrast only — it is NOT inherited.
"""
import json
import re

DEV = "/mnt/D/EyeKB/plans/coord_20261222/cn_v4_dev"
LOG = f"{DEV}/logs/04_gate_cn_v4.log"
FROZEN = "/mnt/D/EyeKB/plans/p0_4_external_run/04_gate/MODE_GATE.json"

txt = open(LOG, encoding="utf-8", errors="replace").read()
ref = re.search(r"参考 (\S+)  n=(\d+)  基因=(\d+)", txt)
ribo = re.search(r"参考核糖体基因检出中位 = ([0-9.]+)\s+判据 C3.*?→\s*(\S+)", txt)
rows = re.findall(r"^(\S+\.h5ad)\s+(\d+)\s+(\d+)\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s+(\S+)\s*$",
                  txt, re.M)
assert ref and ribo and rows, "gate log parse failed"

frozen = json.load(open(FROZEN, encoding="utf-8"))
v2 = next(a for a in frozen["arms"] if a["tree_id"] == "CN-v2")

out = []
out.append("# ref\tcn_ref_v4.h5ad\tn_obs=%s\tn_genes=%s\tC3_ref_ribo=%s\tC3_pass=%s" % (
    ref.group(2), ref.group(3), ribo.group(1), ribo.group(2)))
out.append("arm\tref\tquery\tn_query\tshared_genes\tC1\trigo_query\tC2\tverdict")
for r in rows:
    q, n, shared, c1, ribq, c2, verdict = r
    out.append("CN-v4\tn=27040\t%s\t%s\t%s\t%s\t%s\t%s\t%s" % (q, n, shared, c1, ribq, c2, verdict))
out.append("# frozen CN-v2 reading (read-only, NOT inherited): C1=%s C2=%s ribo_ref=%s gate_state=%s" % (
    v2["query"]["C1"], v2["query"]["C2"], v2["ref"]["ribo_detection_median"], v2["gate_state"]))
open(f"{DEV}/tables/T09_C1C2_GATE_CN_V4.tsv", "w", encoding="utf-8").write("\n".join(out) + "\n")
print("\n".join(out))
