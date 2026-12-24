#!/usr/bin/env python3
"""KB-PARA-RETEST step 00: freeze the pre-fix ("OLD") and post-fix ("NEW") release identities
and verify that the frozen-old tree reproduces the frozen v1.0 audit's explain_annotation evidence
for all 86 frame entries (the v1.0 audit's own evidence_explain_annotation.json).

Writes: FREEZE_IDENTITIES.json  (into the PARA_RETEST dir)
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

OUT = Path("/mnt/D/EyeKB/plans/coord_20261223/PARA_RETEST")
V1 = Path("/mnt/D/EyeKB/plans/coord_20261221/PARA_EVIDENCE_AUDIT_M1_20261221")
OLD_CORE = OUT / "frozen_old" / "mcp_server" / "eyekb_core.py"
LIVE = Path("/mnt/D/EyeKB")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    ident = {"old": {}, "new": {}}
    ident["old"]["core_eyekb_core_py"] = {"path": str(OLD_CORE), "sha256": sha(OLD_CORE)}
    ident["old"]["server_py"] = {"path": str(OUT / "frozen_old" / "mcp_server" / "server.py"),
                                 "sha256": sha(OUT / "frozen_old" / "mcp_server" / "server.py")}
    ident["old"]["link_registry"] = {"path": str(LIVE / "kb/link_registry/LINK_REGISTRY_v1.jsonl"),
                                     "sha256": sha(LIVE / "kb/link_registry/LINK_REGISTRY_v1.jsonl")}
    ident["old"]["gene_paper_index_tsv"] = {
        "path": "/mnt/D/EyeKB/plans/coord_20261223/EVIDCH_FIX/rollback/pre_live/kb/link_registry/out/GENE_PAPER_INDEX_v1.tsv",
        "sha256": sha("/mnt/D/EyeKB/plans/coord_20261223/EVIDCH_FIX/rollback/pre_live/kb/link_registry/out/GENE_PAPER_INDEX_v1.tsv")}
    ident["old"]["db_pointer"] = {"path": str(LIVE / "kb/literature_db/EYEKB_DB_POINTER.yaml"),
                                  "sha256": sha(LIVE / "kb/literature_db/EYEKB_DB_POINTER.yaml")}
    ident["new"]["core_eyekb_core_py"] = {"path": str(LIVE / "mcp_server/eyekb_core.py"),
                                          "sha256": sha(LIVE / "mcp_server/eyekb_core.py")}
    ident["new"]["server_py"] = {"path": str(LIVE / "mcp_server/server.py"),
                                 "sha256": sha(LIVE / "mcp_server/server.py")}
    ident["new"]["link_registry"] = {"path": str(LIVE / "kb/link_registry/LINK_REGISTRY_v2.jsonl"),
                                     "sha256": sha(LIVE / "kb/link_registry/LINK_REGISTRY_v2.jsonl")}
    ident["new"]["gene_paper_index_tsv"] = {"path": str(LIVE / "kb/link_registry/out/GENE_PAPER_INDEX_v1.tsv"),
                                            "sha256": sha(LIVE / "kb/link_registry/out/GENE_PAPER_INDEX_v1.tsv")}
    ident["new"]["db_pointer"] = ident["old"]["db_pointer"]
    # corpus
    bs = json.load(open("/mnt/D/OcularKB/ocularkb/rag/literature_db/v3.1_2026-12/build_stats.json"))
    ident["corpus_v3_1_build_stats"] = {"path": "/mnt/D/OcularKB/ocularkb/rag/literature_db/v3.1_2026-12/build_stats.json",
                                         "sha256": sha("/mnt/D/OcularKB/ocularkb/rag/literature_db/v3.1_2026-12/build_stats.json"),
                                         "n_chunks": bs.get("n_chunks") or bs.get("chunks"),
                                         "raw_keys": sorted(bs.keys())[:12]}
    # frozen references from the v1.0 protocol identities
    ident["v1_0_audit_identity"] = {
        "core_sha256": "21418c65f2ce25c5e2df9c49f909da514a7e5e5065187bdb4de158a325f753d8",
        "registry_sha256_2026_10_21_live_v1": ident["old"]["link_registry"]["sha256"],
    }
    ident["old_repro_check"] = "see OLD_REPRO_CHECK.json"

    # --- reproduce v1.0 evidence with the frozen-old tree (subprocess, isolated import)
    code = r'''
import json, sys
sys.path.insert(0, "%s")
import eyekb_core as core
old = json.load(open("%s/evidence_explain_annotation.json"))
bad = []
for k, v in old.items():
    lib, ct, T, S = k.split("|")
    resp = core.explain_annotation(ct, tissue=T, top_k=5)
    ent = None
    if resp.get("found"):
        for e in resp.get("entries", []):
            if e.get("library") == lib:
                ent = e; break
        if ent is None and len(resp.get("entries", [])) == 1:
            ent = resp["entries"][0]
    cites = (ent or {}).get("citations", [])
    if bool(resp.get("found")) != bool(v.get("found")) or len(cites) != v.get("n_citations_returned"):
        bad.append({"key": k, "found": [v.get("found"), bool(resp.get("found"))],
                    "n_cit": [v.get("n_citations_returned"), len(cites)]})
        continue
    if [c.get("pmid") for c in cites] != [c.get("pmid") for c in v.get("citations", [])]:
        bad.append({"key": k, "pmid_seq": "differs"})
        continue
    if [len(c.get("snippet") or "") for c in cites] != [len(x.get("snippet") or "") for x in v.get("citations", [])]:
        bad.append({"key": k, "snippet_len": "differs"})
print(json.dumps({"n_entries": len(old), "n_mismatch": len(bad), "mismatches": bad[:12]}))
''' % (str(OUT / "frozen_old" / "mcp_server"), str(V1))
    r = subprocess.run(["/home/ubuntu/training-venv/bin/python", "-c", code], capture_output=True, text=True)
    (OUT / "OLD_REPRO_CHECK.json").write_text(r.stdout.strip() + "\n")
    print("old repro:", r.stdout.strip()[:600], r.stderr[-300:] if r.returncode else "")
    ident["old_repro_check_path"] = str(OUT / "OLD_REPRO_CHECK.json")
    (OUT / "FREEZE_IDENTITIES.json").write_text(json.dumps(ident, ensure_ascii=False, indent=1) + "\n")
    print("wrote", OUT / "FREEZE_IDENTITIES.json")


if __name__ == "__main__":
    main()
