#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""apparatus_checks_wave2a.py — C1–C5 for Wave 2-A, closed with evidence where evidence exists.

Prereg §5 registers five applicability checks that must close *before* the first scoring run, and §9A
releases exactly: "validating the launch path with an isolated non-scoring test object" and "writing
the C1–C5 applicability report". This script does that and nothing else.

  C1  observer accepts arm names R0/R1        -> launch the observer twice with a stub gate
  C2  protected inventory accepts a copied core -> same launches; plus a negative launch with the
      parent manifest, to show the failure that the per-arm manifest exists to avoid
  C3  what F02 does when arms differ in core bytes -> probe the fact wiring directly
  C4  no §9.4 class for a two-arm matrix      -> run the frozen classifier on a two-arm layout
  C5  event chain and seals accept two new identities -> reachability only; registered, not faked

Nothing here scores. The stub gate imports the arm's core and prints where it came from; it never calls
`query_marker`, never reads the grading inputs, and writes nothing into a formal batch chain. The
observer writes its records into a scratch `--out` directory, never into `out/WAVE15C/`.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PLAN = os.path.dirname(HERE)
PREP = os.path.join(PLAN, "prep_wave2a")
OBSERVER = os.path.join(PLAN, "dist/observer/observer.py")
CONTROLLER = os.path.join(HERE, "controller.py")
PARENT_MANIFEST = os.path.join(PLAN, "FROZEN_INPUTS.json")
PY = sys.executable

STUB_GATE = '''# -*- coding: utf-8 -*-
"""Non-scoring launch-path test object (Wave 2-A, C1/C2).

Imports whatever core the arm hands over and reports where it came from. No query_marker call, no
grading input read, no score, no event emitted into any formal chain.
"""
import json, os, sys
print("STUB_GATE start cwd=%s" % os.getcwd())
sys.path.insert(0, os.environ.get("EYEKB_GATE_CORE_ROOT", "/mnt/D/EyeKB/mcp_server"))
import eyekb_core as kb
print(json.dumps({"stub_gate": True, "core_file": kb.__file__,
                  "has_alias": hasattr(kb, "_tissue_key")}))
print("STUB_GATE end")
'''


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def launch(arm, manifest, scratch, tag):
    """Run the observer with the stub gate. Returns a dict of what actually happened."""
    out = os.path.join(scratch, "out_" + tag)
    cwd = os.path.join(scratch, "cwd_" + tag)
    os.makedirs(out, exist_ok=True)
    os.makedirs(cwd, exist_ok=True)
    core_root = os.path.join(PREP, arm, "mcp_server")
    env = dict(os.environ, EYEKB_GATE_CORE_ROOT=core_root)
    env.pop("PYTHONPATH", None)
    cmd = [PY, OBSERVER, "--arm", arm, "--gate", "g153", "--out", out,
           "--gate-file", os.path.join(scratch, "STUBGATE.py"), "--frozen", manifest,
           "--core-root", core_root, "--qualification-id", "WAVE2A_LAUNCHTEST",
           "--run-id", "LAUNCHTEST_%s" % arm,
           "--", "--probe"]
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, env=env)
    ident = os.path.join(out, "identity.json")
    rec = json.load(open(ident, encoding="utf-8")) if os.path.exists(ident) else None
    return {"tag": tag, "rc": r.returncode, "stdout": r.stdout[-1500:], "stderr": r.stderr[-1500:],
            "identity": rec,
            "classes": sorted({c["class"] for c in (rec or {}).get("observation_classes") or []}),
            "verdict": (rec or {}).get("verdict"), "failures": (rec or {}).get("failures"),
            "target_side": (rec or {}).get("target_side"),
            "run_id": (rec or {}).get("run_id"), "arm_recorded": (rec or {}).get("arm"),
            "out_dir": out}


def main():
    report = {"generated_by": "tools/apparatus_checks_wave2a.py", "non_scoring": True,
              "scoring_runs_launched": 0}

    # the formal chains must be untouched by everything below
    formal = {p: sha(os.path.join(PLAN, "out", "WAVE15C", p))
              for p in ("EVENTS.jsonl", "SEALS.jsonl") if os.path.exists(os.path.join(PLAN, "out", "WAVE15C", p))}
    report["formal_chains_before"] = formal

    scratch = tempfile.mkdtemp(prefix="wave2a_apparatus_")
    try:
        stub = os.path.join(scratch, "STUBGATE.py")
        open(stub, "w", encoding="utf-8").write(STUB_GATE)

        # ---------------- C1 / C2: launch path with per-arm manifests -------------
        runs = {}
        for arm in ("R0", "R1"):
            man = os.path.join(PLAN, "FROZEN_INPUTS_WAVE2A_%s.json" % arm)
            runs[arm] = launch(arm, man, scratch, "perarm_" + arm)
        report["C1_C2_per_arm_launch"] = runs

        report["C1_arm_names_accepted"] = {
            "arm_recorded_R0": runs["R0"]["arm_recorded"],
            "arm_recorded_R1": runs["R1"]["arm_recorded"],
            "verdict_R0": runs["R0"]["verdict"], "verdict_R1": runs["R1"]["verdict"],
            "classes_R0": runs["R0"]["classes"], "classes_R1": runs["R1"]["classes"],
            "conclusion": ("PASS — the observer takes the arm as a free string and records it verbatim; "
                           "no arm-name validation exists to fail"
                           if runs["R0"]["arm_recorded"] == "R0" and runs["R1"]["arm_recorded"] == "R1"
                           else "FAIL — arm name was not preserved"),
        }
        report["C2_copied_core_under_per_arm_manifest"] = {
            "target_side_R0": runs["R0"]["target_side"], "target_side_R1": runs["R1"]["target_side"],
            "name_shadowing_R0": "NAME_SHADOWING" in (runs["R0"]["classes"] or []),
            "name_shadowing_R1": "NAME_SHADOWING" in (runs["R1"]["classes"] or []),
            "conclusion": ("PASS — a copied core is accepted when the copy is itself a registered "
                           "scope; target_side reads 'repository' and no NAME_SHADOWING arises"
                           if runs["R0"]["verdict"] == "VALID_RUN" == runs["R1"]["verdict"]
                           else "FAIL — see verdicts and classes above"),
        }

        # negative control: same launch, but with the parent manifest (production repository
        # registered as the repository scope). The copy is then outside both scopes.
        neg = launch("R1", PARENT_MANIFEST, scratch, "parent_manifest_R1")
        report["C2_negative_control_parent_manifest"] = {
            "verdict": neg["verdict"], "classes": neg["classes"], "failures": neg["failures"],
            "target_side": neg["target_side"],
            "note": ("this is the failure the per-arm manifest exists to avoid: with the parent "
                     "manifest the arm's tree is outside both registered scopes"),
        }

        # ---------------- C3: is the F02 fact wired at all? ------------------------
        ctl = load_module("wave2a_controller", CONTROLLER)
        parent = json.load(open(PARENT_MANIFEST, encoding="utf-8"))

        def probe_blocking(mutator, label):
            m = json.loads(json.dumps(parent))
            mutator(m)
            p = os.path.join(scratch, "MUT_%s.json" % label)
            json.dump(m, open(p, "w", encoding="utf-8"), ensure_ascii=False)
            f = ctl.Frozen(p).verify()
            return {"label": label, "blocking_facts": sorted(set(f.blocking)),
                    "mismatched_objects": [r["object"] for r in f.rows if r["state"] != "MATCH"]}

        def wrong_copy_hash(m):
            m["expected_copy_identities"]["GATE153"]["a1"]["sha256"] = "0" * 64

        def wrong_gate_original(m):
            m["gate_originals"]["serving"]["GATE153"]["sha256"] = "0" * 64

        def wrong_prereg(m):
            m["preregistration"]["sha256"] = "0" * 64

        probes = [probe_blocking(wrong_copy_hash, "gate_copy_hash_wrong"),
                  probe_blocking(wrong_gate_original, "gate_original_hash_wrong"),
                  probe_blocking(wrong_prereg, "prereg_hash_wrong_control")]
        report["C3_fact_wiring"] = {
            "probes": probes,
            "F02_reachable_from_launch_path":
                "COPY_DIFFERS_FROM_ARM_IDENTITY" in probes[0]["blocking_facts"],
            "F01_gate_original_trigger_reachable":
                "GATE_ORIGINAL_OR_CORE_CHANGED" in probes[1]["blocking_facts"],
            "control_fact_fires": "GOVERNING_DOC_CHANGED" in probes[2]["blocking_facts"],
            "note": ("the control proves the probe is not vacuous: a wrong registered hash does "
                     "produce a blocking fact when the fact is wired. The two gates-registered "
                     "facts are not wired in this controller version, so a wrong gate copy and a "
                     "wrong gate original are recorded as mismatched rows only."),
            "answer_to_C3": ("F02 does not fire when the two arms differ in core bytes, because "
                             "nothing in the launch path emits it; its subject is the gate copy "
                             "(annex A), never the core. Core differences are governed by S1 "
                             "(F01 family) and by target_side (F04 family)."),
        }

        # ---------------- C4: §9.4 classifier on a two-arm matrix ------------------
        os.environ["WAVE15A_BATCH"] = "WAVE2A_CLASSIFYTEST"
        ctl4 = load_module("wave2a_controller_c4", CONTROLLER)
        c4 = ctl4.classify("g153")
        report["C4_section_9_4_classifier"] = {
            "returned": c4,
            "class_issued": c4.get("class"),
            "controller_ARMS": sorted(ctl4.ARMS),
            "R0_R1_in_ARMS": [a in ctl4.ARMS for a in ("R0", "R1")],
            "conclusion": ("no §9.4 class can be issued for a two-arm matrix: the classifier needs "
                           "A0/A1/A2/B and returns INCOMPLETE otherwise"
                           if c4.get("state") == "INCOMPLETE" and c4.get("class") is None
                           else "UNEXPECTED — a class was issued for a two-arm layout"),
        }
        # empirical: can the controller even accept the arm name?
        r = subprocess.run([PY, CONTROLLER, "--arm", "R0", "--gate", "g153", "-r", "1", "--dry-run"],
                           capture_output=True, text=True)
        report["C4_controller_accepts_arm_R0"] = {"rc": r.returncode,
                                                  "stderr_tail": r.stderr.strip().splitlines()[-1:]
                                                  if r.stderr.strip() else [],
                                                  "accepted": r.returncode == 0}

        # ---------------- C5: seals ------------------------------------------------
        report["C5_seals"] = {
            "seal_path_in_controller": "out/<QUAL>/SEALS.jsonl, appended only when a manifest is sealed",
            "reachable_for_R0_R1": False,
            "reason": ("sealing happens inside the controller's per-run path, which cannot be "
                       "reached for these arms (C4: ARMS has no R0/R1; C2: the controller reads the "
                       "single parent manifest from a fixed path). Registered as OPEN, not simulated."),
        }

        report["formal_chains_after"] = {p: sha(os.path.join(PLAN, "out", "WAVE15C", p))
                                        for p in formal}
        report["formal_chains_untouched"] = report["formal_chains_before"] == report["formal_chains_after"]
        report["scoring_runs_launched"] = 0
        report["score_values_produced"] = 0
        report["scratch_dir"] = scratch
    finally:
        # keep the records by copying them out, then drop the scratch tree
        keep = os.path.join(PREP, "apparatus_checks")
        os.makedirs(keep, exist_ok=True)
        for arm in ("R0", "R1"):
            for fn in ("identity.json", "pre.json", "p1.json", "p2.json", "s1_before.json", "s1_after.json"):
                src = os.path.join(scratch, "out_perarm_" + arm, fn)
                if os.path.exists(src):
                    shutil.copy2(src, os.path.join(keep, "%s_%s" % (arm, fn)))
        out = os.path.join(PREP, "APPARATUS_CHECKS_WAVE2A.json")
        with open(out, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2, sort_keys=True)
        shutil.rmtree(scratch, ignore_errors=True)

    print(json.dumps({k: v for k, v in report.items()
                      if k in ("C1_arm_names_accepted", "C2_copied_core_under_per_arm_manifest",
                               "C2_negative_control_parent_manifest", "C3_fact_wiring",
                               "C4_section_9_4_classifier", "C4_controller_accepts_arm_R0",
                               "C5_seals", "formal_chains_untouched")},
                     ensure_ascii=False, indent=2)[:6000])


if __name__ == "__main__":
    main()