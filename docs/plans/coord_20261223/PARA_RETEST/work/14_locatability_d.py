#!/usr/bin/env python3
"""KB-PARA-RETEST step 14: locatability for the D-panel NEW-arm returned paragraphs (same rule as
H-panel: snippet head 120 chars found in a chunk of the same PMID in v3.1_2026-12; primary is
whitespace-normalised because P-1 folds whitespace to single spaces; raw reported too)."""
import collections
import csv
import json
import re
from pathlib import Path

import pyarrow.dataset as ds

OUT = Path("/mnt/D/EyeKB/plans/coord_20261223/PARA_RETEST")
P2 = OUT / "part2_dpanel"
DB = "/mnt/D/OcularKB/ocularkb/rag/literature_db/v3.1_2026-12/chunks.parquet"


def norm(x):
    return re.sub(r"\s+", " ", x or "").strip()


def main():
    rows = list(csv.DictReader(open(P2 / "scored_d.tsv", encoding="utf-8"), delimiter="\t"))
    newu = {r["unit_id"]: r for r in csv.DictReader(open(P2 / "dpanel_units_new.tsv", encoding="utf-8"),
                                                    delimiter="\t")}
    pmids = sorted({newu[r["unit_id"]]["pmid_new"] for r in rows if r["has_paragraph_new"] == "1"})
    dataset = ds.dataset(DB, format="parquet")
    tbl = dataset.to_table(columns=["paper_id", "text"], filter=ds.field("paper_id").isin(pmids))
    by_paper = collections.defaultdict(list)
    for pid, txt in zip(tbl["paper_id"].to_pylist(), tbl["text"].to_pylist()):
        by_paper[str(pid)].append(txt or "")
    res, raw, nm, n = {}, 0, 0, 0
    for r in rows:
        u = newu[r["unit_id"]]
        if u["has_paragraph_new"] != "1":
            res[r["unit_id"]] = {"locatable": None}
            continue
        n += 1
        snip = u["snippet_new"]
        chunks = by_paper.get(str(u["pmid_new"]), [])
        rh = any(snip.strip()[:120] in t for t in chunks)
        nh = any(norm(snip)[:120] in norm(t) for t in chunks)
        raw += rh
        nm += nh
        res[r["unit_id"]] = {"locatable": bool(chunks) and (rh or nh), "raw_hit": bool(rh), "norm_hit": bool(nh)}
    (P2 / "locatability_d.json").write_text(json.dumps(res, ensure_ascii=False, indent=0) + "\n")
    m = json.load(open(P2 / "DPANEL_METRICS.json"))
    m["locatability_rate_given_text"] = {
        "numerator": nm, "denominator": n, "unweighted": round(nm / n, 4) if n else None,
        "cp_two_sided_95": [0.0, 0.0], "detail_raw_vs_norm": {"n": n, "raw_hit": raw, "norm_hit": nm},
    }
    import sys
    sys.path.insert(0, str(OUT / "work"))
    import metrics_lib as M
    m["locatability_rate_given_text"]["cp_two_sided_95"] = list(M.cp_two_sided(nm, n))
    m["locatability_rate_given_text"]["weighted"] = round(M.wratio(rows, lambda r: res[r["unit_id"]].get("locatable") is True, w="weight_v1"), 4)
    (P2 / "DPANEL_METRICS.json").write_text(json.dumps(m, ensure_ascii=False, indent=1) + "\n")
    print("D locatability", nm, "/", n, "raw", raw)


if __name__ == "__main__":
    main()
