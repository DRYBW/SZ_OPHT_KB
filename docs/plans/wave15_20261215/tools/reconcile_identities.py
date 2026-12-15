#!/usr/bin/env python3
"""Freeze-time identity reconciliation for Wave 1.5-A (C39-6 / §11).

Read-only. Recomputes every identity that `FROZEN_INPUTS.json` registers and reports, per object:
registered value, value measured on disk now, and the verdict. It does not rewrite the manifest —
that is the freeze act, and it is a single deliberate step on the approved text.

Two deliberate distinctions, because collapsing them is how a reconciliation record lies:

  * `match`      the registered value equals the measured value;
  * `mismatch`   both values exist and differ;
  * `absent`     the registered path does not exist, so no comparison was possible.

`compared` and `not_compared` are counted separately, and a verdict is never inferred for an object
that was not read.

Usage:  python3 tools/reconcile_identities.py [--json OUT] [--md OUT]
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "FROZEN_INPUTS.json"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def check(label, relpath, registered, kind="file"):
    p = ROOT / relpath
    row = {"object": label, "path": relpath, "registered": registered}
    if not p.exists():
        row.update(measured=None, verdict="absent",
                   note="registered path does not exist on disk")
        return row
    actual = sha256(p)
    row.update(measured=actual, verdict="match" if actual == registered else "mismatch")
    if kind == "file":
        row["bytes"] = p.stat().st_size
    return row


def main(argv):
    d = json.loads(MANIFEST.read_text())
    rows = []

    # -- the preregistration itself -----------------------------------------------------------
    rows.append(check("preregistration", d["preregistration"]["path"],
                      d["preregistration"]["sha256"]))
    # The candidate text is not registered by design: registration is the freeze act.
    rows.append({"object": "preregistration_candidate",
                 "path": "PREREG_WAVE15A_v3_13.md",
                 "registered": None,
                 "measured": sha256(ROOT / "PREREG_WAVE15A_v3_13.md"),
                 "verdict": "not_registered",
                 "note": "the freeze candidate; registering its SHA-256 is the freeze act"})

    # -- execution tools ----------------------------------------------------------------------
    for name, spec in d["tools"].items():
        rows.append(check(f"tools.{name}", spec["path"], spec["sha256"]))

    # -- extractor and its evidence chain -----------------------------------------------------
    rows.append(check("extractor", d["extractor"]["path"], d["extractor"]["sha256"]))
    rows.append(check("extractor_validation", d["extractor_validation"]["path"],
                      d["extractor_validation"]["sha256"]))

    # -- expected identity multisets ----------------------------------------------------------
    for gate, spec in d["expected_identity_multisets"].items():
        rows.append(check(f"expected_identity.{gate}", spec["path"], spec["sha256"]))

    # -- gate originals and the arm copies (annex A / §4.1) ------------------------------------
    for group, members in (d.get("gate_originals") or {}).items():
        for gate, spec in members.items():
            rows.append(check(f"gate_original.{group}.{gate}", spec["path"], spec["sha256"]))
    for gate, spec in (d.get("expected_copy_identities") or {}).items():
        for arm_file, entry in spec.items():
            rows.append(check(f"gate_copy.{gate}.{arm_file}", entry["path"], entry["sha256"]))

    # -- S1 inventory, both sides -------------------------------------------------------------
    for item in d["s1_inventory"]:
        p = Path(item["abspath"])
        row = {"object": f"s1.{item['side']}/{item['relpath']}",
               "path": item["abspath"], "registered": item["sha256"]}
        if not p.exists():
            row.update(measured=None, verdict="absent")
        else:
            actual = sha256(p)
            same_bytes = p.stat().st_size == item.get("bytes")
            row.update(measured=actual,
                       verdict="match" if actual == item["sha256"] else "mismatch")
            row["bytes_registered"] = item.get("bytes")
            row["bytes_measured"] = p.stat().st_size
            if actual == item["sha256"] and not same_bytes:
                row["verdict"] = "mismatch"
                row["note"] = "SHA-256 matches but the registered byte count does not"
        rows.append(row)

    compared = [r for r in rows if r["verdict"] in ("match", "mismatch")]
    not_compared = [r for r in rows if r["verdict"] == "absent"]
    mismatched = [r for r in rows if r["verdict"] == "mismatch"]

    record = {
        "record": "FREEZE_RECONCILIATION",
        "wave": "1.5-A",
        "date": "2026-12-15",
        "manifest": "FROZEN_INPUTS.json",
        "manifest_sha256": sha256(MANIFEST),
        "candidate_text": "PREREG_WAVE15A_v3_13.md",
        "candidate_text_sha256": sha256(ROOT / "PREREG_WAVE15A_v3_13.md"),
        "counts": {"objects": len(rows), "compared": len(compared),
                   "not_compared": len(not_compared), "mismatch": len(mismatched)},
        "verdict": ("IDENTITIES_CONSISTENT_EXCEPT_DECLARED" if mismatched
                    else "IDENTITIES_CONSISTENT"),
        "declared_mismatches": [r["object"] for r in mismatched],
        "rows": rows,
        "scope_notes": [
            "The four gate originals and both protected cores are not registered in this manifest; "
            "their identities are registered by §5.1 and are checked by facts 6 / 32 at run time, not here.",
            "A matching SHA-256 establishes that the two byte strings are currently identical. It does "
            "not establish that the historical artefacts were produced by this program (the extractor "
            "record's `historical_provenance` bound).",
            "`not_compared` objects were not read; no verdict is inferred for them.",
        ],
    }

    out_json = Path(argv[argv.index("--json") + 1]) if "--json" in argv else ROOT / "FREEZE_RECON_20261215.json"
    out_md = Path(argv[argv.index("--md") + 1]) if "--md" in argv else ROOT / "FREEZE_RECON_20261215.md"
    out_json.write_text(json.dumps(record, indent=1) + "\n")

    lines = ["# Freeze-time identity reconciliation — Wave 1.5-A", "",
             f"Candidate text: `{record['candidate_text']}` = `{record['candidate_text_sha256']}`  ",
             f"Manifest: `FROZEN_INPUTS.json` = `{record['manifest_sha256']}`  ",
             f"Objects: **{len(rows)}** — compared **{len(compared)}**, not compared "
             f"**{len(not_compared)}**, mismatch **{len(mismatched)}**", "",
             "| object | registered | measured now | verdict |", "|---|---|---|---|"]
    for r in rows:
        reg = (r["registered"] or "—")[:16] + "…" if r["registered"] else "—"
        mea = (r["measured"] or "—")[:16] + "…" if r["measured"] else "—"
        lines.append(f"| `{r['object']}` | `{reg}` | `{mea}` | **{r['verdict']}** |")
    lines += ["", "## Scope notes", ""] + [f"- {n}" for n in record["scope_notes"]]
    out_md.write_text("\n".join(lines) + "\n")

    print(f"objects={len(rows)} compared={len(compared)} not_compared={len(not_compared)} "
          f"mismatch={len(mismatched)} -> {record['verdict']}")
    for r in mismatched:
        print(f"  MISMATCH {r['object']}: registered {(r['registered'] or '')[:16]}… "
              f"vs measured {(r['measured'] or '')[:16]}…")
    for r in not_compared:
        print(f"  NOT COMPARED {r['object']}: {r['path']}")
    return 0 if not not_compared else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))