#!/usr/bin/env python3
"""p2_snapshot.py <tag> — capture the byte-identity snapshot of `eyekb_core.search_literature`
for the two frozen query sets used as the P-2 regression gate (card t_05e9bfb0):

  * golden41 — the 41 frozen retrieval anchors (tests/REPRO_EXPECTED.json), run on the repo's
    bundled corpus (literature_db/v2.4.2_2026-09_slim) with the anchored (cell_type, species, tissue).
  * r4_86    — the 86 default-argument calls frozen by the R4 paragraph-evidence audit
    (PARA_EVIDENCE_AUDIT_M1_20261221/evidence_returned.json), run on the current live default corpus
    (v3.1_2026-12) with the recorded args; also compares the top-5 PMID sequence against the freeze.

Writes work/p2_snapshot_<tag>.json. Run once BEFORE the core change (PRE) and once after (POST)
and diff the hashes: gene=None must be byte-identical.
"""
import hashlib
import json
import sys
from pathlib import Path

REPO = Path("/home/ubuntu/EYEKB_REPO")
OUT = Path("/mnt/D/EyeKB/plans/coord_20261223/EVIDCH_FIX")
R4 = Path("/mnt/D/EyeKB/plans/coord_20261221/PARA_EVIDENCE_AUDIT_M1_20261221/evidence_returned.json")
sys.path.insert(0, str(REPO / "mcp_server"))
import eyekb_core as core   # noqa: E402

GOLD_DB = str(REPO / "literature_db/v2.4.2_2026-09_slim")
LIVE_DB = "/mnt/D/OcularKB/ocularkb/rag/literature_db/v3.1_2026-12"


def sha(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:32]


def call(**kw):
    try:
        return core.search_literature(**kw)
    except TypeError:
        kw.pop("gene", None)
        return core.search_literature(**kw)


def main(tag):
    out = {"tag": tag, "golden41": {}, "r4_86": {}, "r4_pmid_match": 0, "r4_n": 0}

    gold = json.loads((REPO / "tests/REPRO_EXPECTED.json").read_text())["results"]
    for i, g in enumerate(gold):
        resp = call(cell_type=g["cell_type"], species=g.get("species"), tissue=g.get("tissue"),
                    top_k=5, db=GOLD_DB, gene=None)
        key = f"{i}:{g['cell_type']}|{g.get('species')}|{g.get('tissue')}"
        out["golden41"][key] = {
            "sha": sha(resp),
            "pmids": [r["pmid"] for r in resp.get("results", [])],
            "mode": resp.get("retrieval_mode"),
        }

    r4 = json.loads(R4.read_text())
    for k, v in r4.items():
        a = v["call"]["args"]
        resp = call(cell_type=a["cell_type"], tissue=a.get("tissue") or None, top_k=a.get("top_k", 5),
                    dev_stage=a.get("dev_stage") or None, db=LIVE_DB, gene=None)
        pm = [r["pmid"] for r in resp.get("results", [])]
        frozen = [r["pmid"] for r in v.get("results", [])]
        out["r4_86"][k] = {"sha": sha(resp), "pmids": pm, "mode": resp.get("retrieval_mode"),
                           "frozen_pmids_equal": pm == frozen}
        out["r4_n"] += 1
        out["r4_pmid_match"] += int(pm == frozen)

    p = OUT / "work" / f"p2_snapshot_{tag}.json"
    p.write_text(json.dumps(out, ensure_ascii=False) + "\n")
    modes = {v["mode"] for v in out["golden41"].values()} | {v["mode"] for v in out["r4_86"].values()}
    print(f"{tag}: golden41={len(out['golden41'])} r4_86={out['r4_n']} "
          f"r4_pmid_match={out['r4_pmid_match']}/{out['r4_n']} modes={sorted(modes)} -> {p}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "PRE")
