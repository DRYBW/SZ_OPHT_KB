#!/usr/bin/env python3
"""Extractor evidence-chain recheck for Wave 1.5-A (the §11 item after the tool identities).

Read-only with respect to every registered artefact. Two questions, kept apart:

  1. do the files the validation record names still have the bytes it recorded?
  2. does the extractor, run twice now, still produce the frozen identity multiset?

And one it cannot answer, which the record states itself: whether the historical artefacts were
produced by this program. Reproducibility now is not history.

Note on the comparison: each output embeds a `provenance` block that records its own argv and `--out`
path, so re-deriving into a temporary file cannot be byte-identical to the frozen file by
construction. The comparison is therefore made on the derived content with `provenance` removed, and
that is stated in the record rather than glossed as "byte identical".

Usage: python3 tools/reconcile_extractor_chain.py [--json OUT] [--md OUT]
"""
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RECORD = ROOT / "frozen" / "EXTRACTOR_VALIDATION.json"
RECORDED_PY = "/home/ubuntu/桌面/Hermes离线安装包/venv/bin/python3"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def content_digest(path):
    """SHA-256 of the derived content: the JSON with the self-referential provenance block removed."""
    d = json.loads(Path(path).read_text())
    d.pop("provenance", None)
    blob = json.dumps(d, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(blob).hexdigest()


def walk_triples(node, out):
    if isinstance(node, dict):
        if isinstance(node.get("path"), str) and isinstance(node.get("sha256"), str):
            out.append(node)
        for v in node.values():
            walk_triples(v, out)
    elif isinstance(node, list):
        for v in node:
            walk_triples(v, out)


def main(argv):
    rec = json.loads(RECORD.read_text())
    triples, rows, seen = [], [], set()
    walk_triples(rec, triples)
    for t in triples:
        p = Path(t["path"])
        key = (str(p), t["sha256"])
        if key in seen:
            continue
        seen.add(key)
        row = {"path": str(p), "registered": t["sha256"]}
        if not p.exists():
            row.update(measured=None, verdict="absent")
        else:
            actual = sha256(p)
            verdict = "match" if actual == t["sha256"] else "mismatch"
            if "bytes" in t and p.stat().st_size != t["bytes"]:
                verdict = "mismatch"
                row["byte_note"] = "registered byte count differs from the file on disk"
            row.update(measured=actual, bytes=t.get("bytes"), verdict=verdict)
        rows.append(row)

    py = RECORDED_PY if Path(RECORDED_PY).exists() else sys.executable
    det = {}
    with tempfile.TemporaryDirectory(prefix="extractor_chain_") as td:
        cmds = {
            "153": [[py, "tools/extract.py", "id153", "--parts",
                     "/mnt/D/EyeKB/plans/refmap_plan_20261201/parts"]],
            "82": [[py, "tools/extract.py", "id82", "--cache",
                    "/mnt/D/EyeKB/plans/refmap_plan_20261201/probe_cache"]],
        }
        for label, base in cmds.items():
            frozen = ROOT / "frozen" / f"frozen{label}.json"
            frozen_digest = content_digest(frozen)
            runs = []
            for i in (1, 2):
                out = Path(td) / f"frozen{label}_run{i}.json"
                p = subprocess.run(base[0] + ["--out", str(out)], cwd=ROOT,
                                   capture_output=True, text=True)
                runs.append({"attempt": i, "rc": p.returncode,
                             "stderr": (p.stderr or "")[-300:],
                             "content_digest": content_digest(out) if out.exists() else None})
            det[label] = {"python": py, "runs": runs, "frozen_content_digest": frozen_digest,
                          "matches_frozen": all(r["content_digest"] == frozen_digest for r in runs),
                          "comparison": "derived content with the self-referential `provenance` "
                                        "block removed; the frozen file records its own argv/--out, "
                                        "so byte identity is impossible by construction"}

    counts = {"objects": len(rows),
              "compared": sum(r["verdict"] in ("match", "mismatch") for r in rows),
              "not_compared": sum(r["verdict"] == "absent" for r in rows),
              "mismatch": sum(r["verdict"] == "mismatch" for r in rows)}
    out = {"record": "EXTRACTOR_CHAIN_RECHECK", "wave": "1.5-A", "date": "2026-12-15",
           "validation_record": str(RECORD.relative_to(ROOT)),
           "validation_record_sha256": sha256(RECORD),
           "file_checks": rows, "file_counts": counts, "determinism": det}
    out_json = Path(argv[argv.index("--json") + 1]) if "--json" in argv else ROOT / "EXTRACTOR_CHAIN_RECHECK_20261215.json"
    out_json.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(counts))
    for r in rows:
        if r["verdict"] != "match":
            print(f"  {r['verdict'].upper()} {r['path']}")
    print("determinism:", {k: v["matches_frozen"] for k, v in det.items()})
    ok = counts["mismatch"] == 0 and counts["not_compared"] == 0 and \
        all(v["matches_frozen"] for v in det.values())
    print("CHAIN_OK" if ok else "CHAIN_PROBLEM")
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))