#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_wave2a_manifests.py — per-arm frozen-inputs manifests for Wave 2-A (`FREEZE-06`).

One manifest per arm, `FROZEN_INPUTS_WAVE2A_R0.json` / `..._R1.json`. They are built by copying the
frozen Wave 1.5-A manifest and replacing exactly the entries that must differ, then stating the
inheritance relation explicitly. `FROZEN_INPUTS.json` is never edited — its hash is recorded here so
that "not edited" is checkable rather than promised.

Why per arm and not one manifest: the observer derives `target_side` from whether `--core-root` equals
the registered `serving` or `repository` scope, and treats anything else as `"other"`, which becomes a
NAME_SHADOWING failure the moment an S3-named module loads from it. A copied core can therefore only be
run if that copy *is* a registered scope. Registering each arm's own tree as the `repository` role is
the only way to do that without touching observer code; the role name is inherited and its meaning for
this batch is registered here rather than left implicit.

Run after `tools/build_wave2a_targets.py`.
"""
from __future__ import annotations

import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
PLAN = os.path.dirname(HERE)
PREP = os.path.join(PLAN, "prep_wave2a")
OLD = os.path.join(PLAN, "FROZEN_INPUTS.json")
PREREG = os.path.join(PLAN, "PREREG_WAVE2A_ALIAS_v3.md")

ARMS = ("R0", "R1")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def side_rows(root, side):
    rows = []
    for fn in sorted(os.listdir(root)):
        ap = os.path.join(root, fn)
        if not (fn.endswith(".py") and os.path.isfile(ap)):
            continue
        rows.append({"side": side, "relpath": fn, "abspath": ap,
                     "sha256": sha(ap), "bytes": os.path.getsize(ap)})
    return rows


def main():
    old = json.load(open(OLD, encoding="utf-8"))
    old_sha = sha(OLD)
    prereg_sha = sha(PREREG)
    idents = json.load(open(os.path.join(PREP, "IDENTITIES_WAVE2A.json"), encoding="utf-8"))

    serving_rows = [e for e in old["s1_inventory"] if e["side"] == "serving"]
    old_repo_rows = [e for e in old["s1_inventory"] if e["side"] == "repository"]
    old_repo_names = sorted(e["relpath"] for e in old_repo_rows)

    written = {}
    for arm in ARMS:
        core_root = os.path.join(PREP, arm, "mcp_server")
        if not os.path.isdir(core_root):
            raise SystemExit("FATAL: %s missing; run build_wave2a_targets.py first" % core_root)
        arm_rows = side_rows(core_root, "repository")
        if sorted(r["relpath"] for r in arm_rows) != old_repo_names:
            raise SystemExit("FATAL: %s file set differs from the frozen repository inventory: %s"
                             % (arm, sorted({r['relpath'] for r in arm_rows}) ^ set(old_repo_names)))

        m = json.loads(json.dumps(old))            # deep copy, order preserved
        m["record"] = "FROZEN_INPUTS_WAVE2A_" + arm
        m["qualification_id"] = "WAVE2A_" + arm
        m["date"] = "2026-12-15"
        m["preregistration"] = {"path": "PREREG_WAVE2A_ALIAS_v3.md", "sha256": prereg_sha,
                                "note": old["preregistration"]["note"]}
        m["scopes"] = {"serving": old["scopes"]["serving"], "repository": core_root}
        m["s1_inventory"] = serving_rows + arm_rows
        m["s1_counts"] = {"serving": len(serving_rows), "repository": len(arm_rows)}
        m["s1_total"] = len(m["s1_inventory"])

        s_names = {e["relpath"] for e in serving_rows}
        r_names = {e["relpath"] for e in arm_rows}
        m["name_overlap"] = {"shared": sorted(s_names & r_names),
                             "serving_only": sorted(s_names - r_names),
                             "repository_only": sorted(r_names - s_names)}

        # hashes of the frozen tools must match what is on disk, or the manifest is born stale
        for name, rec in m["tools"].items():
            ap = os.path.join(PLAN, rec["path"])
            if not os.path.exists(ap):
                raise SystemExit("FATAL: frozen tool %s missing at %s" % (name, ap))
            if sha(ap) != rec["sha256"]:
                raise SystemExit("FATAL: frozen tool %s changed on disk (%s != %s)"
                                 % (name, sha(ap), rec["sha256"]))
        for name in ("extractor", "extractor_validation"):
            rec = m[name]
            ap = rec["path"] if os.path.isabs(rec["path"]) else os.path.join(PLAN, rec["path"])
            if sha(ap) != rec["sha256"]:
                raise SystemExit("FATAL: %s changed on disk" % name)

        m["inheritance"] = {
            "parent_manifest": "FROZEN_INPUTS.json",
            "parent_sha256": old_sha,
            "parent_edited": False,
            "statement": ("This manifest is the frozen Wave 1.5-A manifest with four substitutions: "
                          "record/qualification_id, preregistration, scopes.repository, and the "
                          "repository rows of s1_inventory (plus the counts and name-overlap derived "
                          "from them). Every other block — gate originals, annex A, expected copy "
                          "identities, expected identity multisets, tool identities, s3_names, "
                          "not_covered — is copied unchanged from the parent. The parent is not edited "
                          "to make this batch pass, so the parent's sha is still the one recorded in "
                          "FROZEN_INPUTS.json itself."),
            "substitutions": ["record", "qualification_id", "preregistration", "scopes.repository",
                              "s1_inventory.repository_rows", "s1_counts", "s1_total", "name_overlap"],
            "repository_role_meaning": ("for this batch the `repository` scope role denotes the arm's "
                                        "own assembled target tree, not the production repository; the "
                                        "production repository is still registered as an S1 member of "
                                        "the Wave 1.5-A manifest and is untouched"),
            "production_repository_used_as_run_target": False,
        }
        m["wave2a"] = {
            "arm": arm,
            "target_tree": os.path.join(PREP, arm),
            "target_digest": idents["targets"][arm]["digest"],
            "core_sha256": idents["targets"][arm]["core_sha256"],
            "crosswalk_sha256": idents["targets"][arm]["crosswalk_sha256"],
            "source_snapshot_digest": idents["source_snapshot"]["digest"],
            "patches": {k: v["sha256"] for k, v in idents["patches"].items()},
            "intervention_components": ["alias code", "alias-key data", "corneal_endothelium content"],
        }

        out = os.path.join(PLAN, "FROZEN_INPUTS_WAVE2A_%s.json" % arm)
        with open(out, "w", encoding="utf-8") as f:
            json.dump(m, f, ensure_ascii=False, indent=1, sort_keys=False)
        written[arm] = {"path": os.path.basename(out), "sha256": sha(out),
                        "repository_scope": core_root,
                        "n_s1": m["s1_total"],
                        "core_sha256": idents["targets"][arm]["core_sha256"]}

    # the two manifests must differ only in the registered substitutions
    a = json.load(open(os.path.join(PLAN, written["R0"]["path"]), encoding="utf-8"))
    b = json.load(open(os.path.join(PLAN, written["R1"]["path"]), encoding="utf-8"))
    differing = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))
    # name_overlap is derived from file NAMES, which are identical in both arms; it must NOT differ.
    expected = {"record", "qualification_id", "scopes", "s1_inventory", "wave2a"}
    if set(differing) != expected:
        raise SystemExit("FATAL: R0/R1 manifests differ in %s, expected %s"
                         % (differing, sorted(expected)))

    summary = {"generated_by": "tools/build_wave2a_manifests.py",
               "parent_manifest_sha256": old_sha, "parent_edited": False,
               "preregistration_sha256": prereg_sha,
               "manifests": written,
               "R0_vs_R1_top_level_differences": differing,
               "differing_core_sha256": {arm: idents["targets"][arm]["core_sha256"] for arm in ARMS},
               "differing_crosswalk_sha256": {arm: idents["targets"][arm]["crosswalk_sha256"]
                                              for arm in ARMS}}
    out = os.path.join(PLAN, "FROZEN_INPUTS_WAVE2A_SUMMARY.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=1)
    print(json.dumps(summary, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()