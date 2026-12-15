#!/usr/bin/env python3
"""Build FROZEN_INPUTS.json for Wave 1.5-A (preregistration §5.1, §11).

Writes the frozen inventory over both registered directory scopes: every Python source file
present, with side, relative path, absolute path and SHA-256. Freeze succeeds only if every
file can actually be read and hashed — a successful `stat` is not enough (astra, R10 §6).

Also records the S3 name-shadowing set, the extractor and its validation record by SHA-256,
and the two expected identity multisets.

Idempotent, but refuses to overwrite an existing FROZEN_INPUTS.json belonging to a different
qualification_id (astra R11a: frozen inputs are never overwritten).
"""

import argparse
import hashlib
import json
import os
import sys

SCOPES = {
    "serving": "/mnt/D/EyeKB/mcp_server",
    "repository": "/home/ubuntu/EYEKB_REPO/mcp_server",
}

# preregistration §5.1 S3: four names with target-import semantics.
# __init__ and __main__ are deliberately absent — see R10a.
S3_NAMES = ["eyekb_core", "eyekb_states", "eyekb_tree_matrix", "tree_matrix_helper"]

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "FROZEN_INPUTS.json"))
    ap.add_argument("--qualification-id", default="WAVE15A")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    if os.path.exists(args.out) and not args.force:
        old = json.load(open(args.out, encoding="utf-8"))
        if old.get("qualification_id") != args.qualification_id:
            raise SystemExit(
                f"refusing to overwrite {args.out}: it belongs to qualification_id "
                f"{old.get('qualification_id')!r}. Freeze to "
                f"FROZEN_INPUTS_{args.qualification_id}.json instead (§11, R11a).")
        print(f"note: {args.out} already exists for {args.qualification_id}; rewriting (same batch)")

    inventory, failures = [], []
    for side, root in SCOPES.items():
        real_root = os.path.realpath(root)
        if not os.path.isdir(real_root):
            failures.append(f"{side}: scope does not exist: {real_root}")
            continue
        for name in sorted(os.listdir(real_root)):
            if not name.endswith(".py"):
                continue
            p = os.path.join(real_root, name)
            if not os.path.isfile(p):
                continue
            try:
                digest = sha(p)
                size = os.path.getsize(p)
            except OSError as exc:
                failures.append(f"{side}/{name}: unreadable: {exc}")
                continue
            inventory.append({"side": side, "relpath": name, "abspath": os.path.realpath(p),
                              "sha256": digest, "bytes": size})

    if failures:
        print("FREEZE FAILED — a file could not be hashed, which is not the same as absent:")
        for f in failures:
            print("  " + f)
        return 2

    counts = {}
    for e in inventory:
        counts[e["side"]] = counts.get(e["side"], 0) + 1

    names = {}
    for e in inventory:
        names.setdefault(e["relpath"][:-3], set()).add(e["side"])
    shared = sorted(n for n, s in names.items() if len(s) == 2)
    only_serving = sorted(n for n, s in names.items() if s == {"serving"})
    only_repo = sorted(n for n, s in names.items() if s == {"repository"})

    extractor = os.path.join(ROOT, "tools", "extract.py")
    validation = os.path.join(ROOT, "frozen", "EXTRACTOR_VALIDATION.json")
    f153 = os.path.join(ROOT, "frozen", "frozen153.json")
    f82 = os.path.join(ROOT, "frozen", "frozen82.json")
    observer = os.path.join(ROOT, "dist", "observer", "observer.py")
    canon = os.path.join(ROOT, "dist", "observer", "canonicalise.py")
    decide = os.path.join(ROOT, "dist", "observer", "decide.py")

    def need(p):
        if not os.path.exists(p):
            raise SystemExit(f"required artefact missing: {p}")
        return {"path": os.path.relpath(p, ROOT), "sha256": sha(p)}

    payload = {
        "record": "FROZEN_INPUTS",
        "qualification_id": args.qualification_id,
        "date": "2026-12-15",
        "preregistration": {
            "path": "PREREG_WAVE15A_v3_6.md",
            "sha256": sha(os.path.join(ROOT, "PREREG_WAVE15A_v3_6.md")),
            "note": "SHA-256 frozen at approval; any change to arms, frozen inputs, failure "
                    "conditions, canonicalisation or acceptance rules is a new version (§0)",
        },
        "scopes": SCOPES,
        "s3_names": S3_NAMES,
        "s3_rationale": "four names with target-import semantics. __init__ and __main__ are "
                        "excluded by construction: they are file-organisation conventions, and a "
                        "name-keyed pre-run baseline would match the interpreter's own __main__ "
                        "and refuse every run (R10a). They remain in S1 and are covered by disk "
                        "integrity and by S2 path checks.",
        "s1_inventory": inventory,
        "s1_counts": counts,
        "s1_total": len(inventory),
        "name_overlap": {"shared": shared, "serving_only": only_serving, "repository_only": only_repo},
        "extractor": need(extractor),
        "extractor_validation": need(validation),
        "expected_identity_multisets": {"g153": need(f153), "g82": need(f82)},
        "tools": {"observer": need(observer), "canonicaliser": need(canon),
                  "decide": need(decide)},
        "not_covered": "Python bytecode caches, site-packages, extension modules, and any code "
                       "outside the two registered directory scopes. This inventory freezes every "
                       "Python source file present in scope at freeze time; it does not claim that "
                       "all executable code comes from these files.",
    }

    tmp = args.out + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=1, ensure_ascii=False)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, args.out)

    print(f"wrote {args.out}")
    print(f"  S1 total {len(inventory)}  serving {counts.get('serving',0)}  "
          f"repository {counts.get('repository',0)}")
    print(f"  shared names {len(shared)}: {shared}")
    print(f"  serving-only {only_serving}")
    print(f"  repository-only {only_repo}")
    print(f"  S3 ({len(S3_NAMES)}): {S3_NAMES}")
    return 0


if __name__ == "__main__":
    sys.exit(main())