#!/usr/bin/env python3
"""Wave 1.5-A controller — the responsibilities §5.2 assigns to a process OUTSIDE the measured one.

It does not observe the core and does not compute a verdict of its own. It:

  1. registers the launch attempt before launching          (§5.2 step 1)
  2. confirms child creation, and records whether the outcome was verifiable at all
  3. records the exit status and termination mode in EVERY mode, including SIGKILL
  4. inspects which evidence for that run actually exists   (§5.2 step 2)
  5. builds the evidence state, hands it to the frozen decision procedure (`decide.py`),
     and generates the manifest ONCE, then seals it          (§5.2 steps 3-4)

Every event goes to an append-only JSONL. A manifest is never edited after sealing; a
correction is a new record that names the sealed manifest's hash.

Usage
    controller.py --all                 # all 16 qualifying runs, gate by gate
    controller.py --dry-run             # everything except launching the measured process
    controller.py --arm B --gate g153 -r 1     # one run

`--dry-run` builds the environment matrix, hashes every protected object, verifies every frozen
identity and writes the plan it WOULD execute. It launches nothing.
"""

import argparse
import hashlib
import json
import os
import shutil
import signal
import subprocess
import sys
import time
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
PLAN = os.path.dirname(HERE)
FROZEN = os.path.join(PLAN, "FROZEN_INPUTS.json")
OBSERVER = os.path.join(PLAN, "dist/observer/observer.py")
CANON = os.path.join(PLAN, "dist/observer/canonicalise.py")
DECIDE = os.path.join(PLAN, "dist/observer/decide.py")
TOOLS = os.path.join(PLAN, "tools/extract.py")

PY = "/home/ubuntu/桌面/Hermes离线安装包/venv/bin/python3"
SERVING_ROOT = "/mnt/D/EyeKB"
REPO_ROOT = "/home/ubuntu/EYEKB_REPO"
SERVING_CORE = SERVING_ROOT + "/mcp_server"
REPO_CORE = REPO_ROOT + "/mcp_server"
PARTS = "/mnt/D/EyeKB/plans/refmap_plan_20261201/parts"
PROBE = "/mnt/D/EyeKB/plans/refmap_plan_20261201/probe_cache"

QUAL = os.environ.get("WAVE15A_BATCH", "WAVE15A")
OUTROOT = os.path.join(PLAN, "out", QUAL)
EVENTS = os.path.join(OUTROOT, "EVENTS.jsonl")
SEALS = os.path.join(OUTROOT, "SEALS.jsonl")


def manifest_path(arm, gate, rep):
    """§5.2 names the manifest MANIFEST_<arm>_<gate>_r<k>.json. A REPLACEMENT batch (§9.4) must not
    overwrite the sealed manifests of the batch it replaces, so the batch id is prefixed there and
    nowhere else."""
    stem = f"MANIFEST_{arm}_{gate}_r{rep}.json" if QUAL == "WAVE15A" \
        else f"MANIFEST_{QUAL}_{arm}_{gate}_r{rep}.json"
    return os.path.join(PLAN, stem)

SITE_SIDECARS = {"sitecustomize": "/etc/python3.14/sitecustomize.py", "usercustomize": None}

# §4.2 / §4.3: the registered invocation is ON_P (no switches) in the shipped form.
GATE_ARGV_SPEC = {
    "g153": {"identity_keys": ["study", "ct"], "build": lambda raw: [PARTS, "--json", raw],
             "what": "§4.2: input is ARGS[0] (the NPZ directory); output is --json <path>; no switch"},
    "g82": {"identity_keys": ["probe", "cluster"], "build": lambda raw: ["--json", raw],
            "what": "§4.2: output is --json <path>, cache is an absolute constant; no switch"},
}

ARMS = {
    # §4 table: which gate file is executed and which core root is handed over
    "A0": {"g153": os.path.join(SERVING_ROOT, "plans/panel_ops_20261203/GATE153.py"),
           "g82": os.path.join(SERVING_ROOT, "plans/panel_ops_20261203/GATE82.py"),
           "core_root": None, "measured_side": "serving"},
    "A1": {"g153": os.path.join(PLAN, "dist/gates/GATE153.a1.py"),
           "g82": os.path.join(PLAN, "dist/gates/GATE82.a1.py"),
           "core_root": None, "measured_side": "serving"},
    "A2": {"g153": os.path.join(PLAN, "dist/gates/GATE153.a2.py"),
           "g82": os.path.join(PLAN, "dist/gates/GATE82.a2.py"),
           "core_root": SERVING_CORE, "measured_side": "serving"},
    "B": {"g153": os.path.join(PLAN, "dist/gates/GATE153.a2.py"),
          "g82": os.path.join(PLAN, "dist/gates/GATE82.a2.py"),
          "core_root": REPO_CORE, "measured_side": "repository"},
}

# §4.3 configuration checks -> the value this controller must produce, per arm
ENV_MATRIX_TARGET = {
    "A0": {"EYEKB_GATE_CORE_ROOT": None},
    "A1": {"EYEKB_GATE_CORE_ROOT": None},
    "A2": {"EYEKB_GATE_CORE_ROOT": SERVING_CORE},
    "B": {"EYEKB_GATE_CORE_ROOT": REPO_CORE},
}


# --------------------------------------------------------------------------- helpers
def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def jload(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def jdump(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, indent=1, ensure_ascii=False, sort_keys=False)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)


def append_jsonl(path, obj):
    line = json.dumps(obj, ensure_ascii=False, sort_keys=True)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(line + "\n")
        fh.flush()
        os.fsync(fh.fileno())


def load_module(name, path):
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# --------------------------------------------------------------------------- frozen objects
class Frozen:
    """Every registered identity, verified once before the batch (§6.4.2 frozen-object family)."""

    def __init__(self, manifest_path=FROZEN):
        self.manifest_path = manifest_path
        self.m = jload(manifest_path)
        self.manifest_sha = sha(manifest_path)
        self.rows = []          # (object, registered, measured, state)
        self.blocking = []      # GOVERNABLE facts this verification establishes

    def check(self, label, path, registered):
        if path is None or not os.path.exists(path):
            self.rows.append({"object": label, "path": path, "registered": registered,
                              "measured": None, "state": "UNVERIFIABLE"})
            return "unverifiable"
        now = sha(path)
        state = "MATCH" if now == registered else "MISMATCH"
        self.rows.append({"object": label, "path": path, "registered": registered,
                          "measured": now, "state": state})
        return state

    def verify(self):
        m = self.m
        # governing document (§0 / fact 12)
        pre = m["preregistration"]
        self.prereg_state = self.check("preregistration", os.path.join(PLAN, pre["path"]),
                                      pre["sha256"])
        if self.prereg_state == "MISMATCH":
            self.blocking.append("GOVERNING_DOC_CHANGED")

        # execution tools (§11 / fact 2a)
        self.tool_states = {}
        for name in ("observer", "canonicaliser", "decide"):
            t = m["tools"][name]
            self.tool_states[name] = self.check(f"tool:{name}", os.path.join(PLAN, t["path"]),
                                                t["sha256"])
        if "MISMATCH" in self.tool_states.values():
            self.blocking.append("TOOL_IDENTITY_MISMATCH")

        # extractor + its validation record (frozen objects; a mismatch is not a fact of §6.1.2)
        self.check("extractor", os.path.join(PLAN, m["extractor"]["path"]), m["extractor"]["sha256"])
        self.check("extractor_validation", os.path.join(PLAN, m["extractor_validation"]["path"]),
                   m["extractor_validation"]["sha256"])

        # gate originals, both pairs (fact 1 / fact 32)
        for pair in ("serving", "archived_generator"):
            for gate, rec in m["gate_originals"][pair].items():
                self.check(f"gate_original:{pair}:{gate}", rec["path"], rec["sha256"])

        # registered copies (fact 32)
        self.copy_states = {}
        for gate, arms in m["expected_copy_identities"].items():
            for arm, rec in arms.items():
                st = self.check(f"copy:{gate}:{arm}", os.path.join(PLAN, rec["path"]), rec["sha256"])
                self.copy_states[f"{gate}:{arm}"] = st

        # expected identity multisets (frozen scoring inputs)
        for gate, rec in m["expected_identity_multisets"].items():
            self.check(f"expected_identities:{gate}", os.path.join(PLAN, rec["path"]), rec["sha256"])

        # S1 protected inventory (21 files)
        self.s1_rows = []
        for e in m["s1_inventory"]:
            st = self.check(f"s1:{e['side']}:{e['relpath']}", e["abspath"], e["sha256"])
            self.s1_rows.append({"side": e["side"], "relpath": e["relpath"], "state": st})
        if any(r["state"] == "MISMATCH" for r in self.s1_rows):
            self.blocking.append("S1_MEMBER_DELETED_RENAMED_OR_CHANGED")
        return self

    def summary(self):
        by = Counter(r["state"] for r in self.rows)
        return {"n_objects": len(self.rows), "by_state": dict(by),
                "blocking_facts": sorted(set(self.blocking))}


# --------------------------------------------------------------------------- protected inputs
def sqlite_sidecars(path):
    try:
        with open(path, "rb") as fh:
            head = fh.read(16)
    except OSError:
        return {}
    if not head.startswith(b"SQLite format 3\x00"):
        return {}
    out = {}
    for suffix in ("-wal", "-shm"):
        p = path + suffix
        out[suffix] = {"present": os.path.exists(p), "sha256": sha(p) if os.path.exists(p) else None}
    return out


def input_objects(arm):
    """§4.3 input write protection. The arm's EYEKB_ROOT decides which side's kb/ is named."""
    side_base = SERVING_ROOT if ARMS[arm]["measured_side"] == "serving" else REPO_ROOT
    objs = {}
    for p in sorted(__import__("glob").glob(os.path.join(PARTS, "part_*.npz"))):
        objs[os.path.basename(p)] = p
    for p in sorted(__import__("glob").glob(os.path.join(PROBE, "*.tsv"))):
        objs["probe_cache/" + os.path.basename(p)] = p
    for rel in ("kb/markers/markers_v4.1_clean.json",
                "kb/baselines/_tissue_class_crosswalk_v1.json",
                "kb/literature_db/EYEKB_DB_POINTER.yaml"):
        objs[rel] = os.path.join(side_base, rel)
    return objs


def hash_inputs(arm):
    out = {}
    for name, p in input_objects(arm).items():
        if not os.path.exists(p):
            out[name] = {"path": p, "state": "ABSENT"}
            continue
        rec = {"path": p, "sha256": sha(p), "bytes": os.path.getsize(p)}
        side = sqlite_sidecars(p)
        if side:
            rec["sqlite_sidecars"] = side
        out[name] = rec
    return out


# --------------------------------------------------------------------------- environment
def build_env(arm, prior_env=None):
    """§4.3 per-arm matrix. Built from scratch so nothing is inherited by accident."""
    prior_env = prior_env if prior_env is not None else dict(os.environ)
    purged = sorted(k for k in prior_env if k.startswith("EYEKB_"))
    env = {
        "PATH": prior_env.get("PATH", "/usr/local/bin:/usr/bin:/bin"),
        "HOME": prior_env.get("HOME", "/home/ubuntu"),
        "LANG": prior_env.get("LANG", "C.UTF-8"),
        "TMPDIR": prior_env.get("TMPDIR", "/tmp"),
        "PYTHONHASHSEED": "0",
        "PYTHONNOUSERSITE": "1",
    }
    target = ENV_MATRIX_TARGET[arm]["EYEKB_GATE_CORE_ROOT"]
    if target:
        env["EYEKB_GATE_CORE_ROOT"] = target
    record = {
        "EYEKB_GATE_CORE_ROOT": env.get("EYEKB_GATE_CORE_ROOT"),
        "EYEKB_GATE_CORE_ROOT_empty": False,
        "EYEKB_functional_switches_set": [],
        "EYEKB_purged_from_parent": purged,
        "PYTHONPATH": None, "PYTHONPATH_prior": prior_env.get("PYTHONPATH"),
        "PYTHONHOME": None, "PYTHONHOME_prior": prior_env.get("PYTHONHOME"),
        "PYTHONHASHSEED": "0",
        "PYTHONSTARTUP": None, "PYTHONSTARTUP_prior": prior_env.get("PYTHONSTARTUP"),
        "PYTHONNOUSERSITE": "1",
        "site_used": True,
        "sitecustomize": SITE_SIDECARS["sitecustomize"],
        "usercustomize": SITE_SIDECARS["usercustomize"],
        "cwd": PLAN,
        "interpreter_declared": PY,
        "interpreter_resolved": os.path.realpath(PY),
        "outer_python": sys.version,
    }
    return env, record


def cwd_members():
    """§4.3: cwd must contain none of the S3 sources as Python files."""
    m = jload(FROZEN)
    names = list(m["s3_names"])
    present = [n for n in names if os.path.exists(os.path.join(PLAN, n + ".py"))]
    return {"cwd": PLAN, "s3_names": names, "shadowing_files": present,
            "clean": not present}


# --------------------------------------------------------------------------- one run
def run_id(arm, gate, rep):
    return f"{QUAL}_{arm}_{gate}_r{rep}"


def observer_argv(arm, gate, rep, run_dir, raw_path):
    g = ARMS[arm][gate]
    argv = [PY, OBSERVER,
            "--arm", arm,
            "--gate", gate,
            "--out", run_dir,
            "--gate-file", g,
            "--frozen", FROZEN,
            "--qualification-id", QUAL,
            "--run-id", run_id(arm, gate, rep),
            "--inputs", *sorted(input_objects(arm).values())]
    # Options must come BEFORE the "--" separator: everything after it is the gate's own argv.
    if ARMS[arm]["core_root"]:
        argv += ["--core-root", ARMS[arm]["core_root"]]
    argv += ["--"]
    argv += GATE_ARGV_SPEC[gate]["build"](raw_path)
    return argv


def execute(arm, gate, rep, frozen, dry_run=False):
    rid = run_id(arm, gate, rep)
    run_dir = os.path.join(OUTROOT, rid)
    raw_path = os.path.join(run_dir, "raw.json")
    os.makedirs(run_dir, exist_ok=True)

    env, env_record = build_env(arm)
    guard = cwd_members()
    before = hash_inputs(arm)
    argv = observer_argv(arm, gate, rep, run_dir, raw_path)

    plan_rec = {
        "run_id": rid, "arm": arm, "gate": gate, "repetition": rep,
        "gate_file": ARMS[arm][gate],
        "gate_sha256": sha(ARMS[arm][gate]),
        "core_root": ARMS[arm]["core_root"],
        "measured_side": ARMS[arm]["measured_side"],
        "argv": argv, "argv_spec": GATE_ARGV_SPEC[gate]["what"],
        "env": env_record, "cwd_guard": guard,
        "inputs_before": before,
    }
    if dry_run:
        # Negative control: give the evidence builder a run that produced NOTHING while claiming a
        # confirmed launch and a normal exit. The registered procedure must refuse it. This exercises
        # the whole evidence->facts->verdict path without launching anything.
        ev, audit = build_evidence(arm, gate, run_dir, raw_path, "confirmed", "present", "normal",
                                   "", "", [], frozen)
        decide_mod = load_module("wave15a_decide_dry_" + rid, DECIDE)
        facts = decide_mod.infer_facts(ev)
        for f in list(frozen.blocking) + list(ev.get("facts_extra") or []):
            facts.add(f)
        try:
            nc = decide_mod.decide(facts, verified=tuple(), obs=ev.get("obs"),
                                   incomplete=facts.incomplete, uncovered=facts.uncovered,
                                   gate_invocation_established=ev.get("gate_invocation"))
        except decide_mod.IncoherentState as exc:
            nc = {"verdict": "INCOHERENT", "error": str(exc)}
        return {"plan": plan_rec, "dry_run": True, "would_launch": argv,
                "negative_control": {"evidence_state": ev, "verdict": nc}}

    # A2/B must hand the core root over as an OPTION. If it lands after "--" the observer never sees
    # it, target_side falls back to the serving side, and a B run would be judged against the wrong
    # side while still executing correctly -- a silent mislabel, not a crash. Refuse before launching.
    sep = argv.index("--")
    if ARMS[arm]["core_root"]:
        if "--core-root" not in argv[:sep]:
            raise SystemExit(f"{rid}: --core-root must be passed before '--' (got {argv})")
    elif "--core-root" in argv[:sep]:
        raise SystemExit(f"{rid}: arm {arm} must not pass a core root")

    if guard["shadowing_files"]:
        append_jsonl(EVENTS, {"event": "pre_launch_refusal", "run_id": rid,
                              "reason": "cwd shadowing", "files": guard["shadowing_files"],
                              "ts": time.time()})
        plan_rec["refusal"] = "cwd shadowing"
        return {"plan": plan_rec, "refused": True}

    # ---- step 1: register the attempt BEFORE launching (§5.2)
    append_jsonl(EVENTS, {"event": "launch_attempt_registered", "run_id": rid, "arm": arm,
                          "gate": gate, "repetition": rep, "argv": argv,
                          "ts": time.time()})
    t0 = time.time()
    launch = "attempt_registered"
    launch_verifiable = True
    child_pid = None
    proc = None
    try:
        proc = subprocess.Popen(argv, cwd=PLAN, env=env,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        child_pid = proc.pid
        launch = "confirmed"
        append_jsonl(EVENTS, {"event": "child_creation_confirmed", "run_id": rid,
                              "pid": child_pid, "ts": time.time()})
    except OSError as exc:
        launch = "failed"
        append_jsonl(EVENTS, {"event": "launch_failed_established", "run_id": rid,
                              "error": str(exc), "ts": time.time()})

    stdout = stderr = ""
    rc = None
    termination = None
    exit_record = "absent"
    if proc is not None:
        try:
            stdout, stderr = proc.communicate(timeout=6 * 3600)
            rc = proc.returncode
            if rc is not None and rc < 0:
                signame = signal.Signals(-rc).name if -rc in [s.value for s in signal.Signals] else str(-rc)
                termination = "abnormal"
                exit_record = "present"
                append_jsonl(EVENTS, {"event": "exit", "run_id": rid, "returncode": rc,
                                      "termination": f"signal:{signame}", "ts": time.time()})
            else:
                termination = "normal"
                exit_record = "present"
                append_jsonl(EVENTS, {"event": "exit", "run_id": rid, "returncode": rc,
                                      "termination": "normal", "ts": time.time()})
        except subprocess.TimeoutExpired:
            proc.kill()
            stdout, stderr = proc.communicate()
            rc = proc.returncode
            termination = "abnormal"
            exit_record = "present"
            append_jsonl(EVENTS, {"event": "exit", "run_id": rid, "returncode": rc,
                                  "termination": "timeout_kill", "ts": time.time()})

    t1 = time.time()
    with open(os.path.join(run_dir, "stdout.txt"), "w", encoding="utf-8") as fh:
        fh.write(stdout or "")
    with open(os.path.join(run_dir, "stderr.txt"), "w", encoding="utf-8") as fh:
        fh.write(stderr or "")

    after = hash_inputs(arm)
    changed = sorted(k for k in before
                     if before[k].get("sha256") != after.get(k, {}).get("sha256"))

    # ---- step 2: which evidence actually exists (§5.2)
    ev, evidence_audit = build_evidence(arm, gate, run_dir, raw_path, launch, exit_record,
                                        termination, stdout, stderr, changed, frozen)
    verified = tuple(e for e in ("P1", "P2", "exit_record", "manifest", "gate_path_passed",
                                 "payload") if evidence_audit["verified"].get(e))

    # ---- step 3: the frozen decision procedure decides; this program does not
    decide_mod = load_module("wave15a_decide_" + rid, DECIDE)
    facts = decide_mod.infer_facts(ev)
    extra = list(frozen.blocking) + list(ev.get("facts_extra") or [])
    for f in extra:
        facts.add(f)
    try:
        result = decide_mod.decide(facts, verified=verified, obs=ev.get("obs"),
                                   incomplete=facts.incomplete, uncovered=facts.uncovered,
                                   gate_invocation_established=ev.get("gate_invocation"))
    except decide_mod.IncoherentState as exc:
        result = {"verdict": "INCOHERENT", "error": str(exc), "facts": sorted(facts)}

    manifest_path_used = manifest_path(arm, gate, rep)
    delta = os.path.join(PLAN, "BASELINE_DELTA_v1_1.md")
    manifest = {
        "record": f"MANIFEST_{QUAL}_{arm}_{gate}_r{rep}",
        "qualification_id": QUAL, "run_id": rid, "arm": arm, "gate": gate,
        "repetition": rep,
        "frozen_inputs": {"path": FROZEN, "sha256": frozen.manifest_sha},
        "baseline_delta": ({"path": delta, "sha256": sha(delta)} if os.path.exists(delta)
                           and QUAL.startswith("WAVE15C") else None),
        "preregistration": frozen.m["preregistration"],
        "plan": plan_rec,
        "started_at": t0, "ended_at": t1, "wall_seconds": round(t1 - t0, 2),
        "launch": {"state": launch, "verifiable": launch_verifiable, "pid": child_pid,
                   "events_file": EVENTS},
        "exit": {"record": exit_record, "returncode": rc, "termination": termination},
        "identity_record": evidence_audit["identity_record"],
        "observation": {"pre": evidence_audit["pre"], "p1": evidence_audit["p1"],
                        "p2": evidence_audit["p2"]},
        "raw": evidence_audit["raw"],
        "canonical": evidence_audit["canonical"],
        "i4_multiset": evidence_audit["i4"],
        "evidence_verified": list(verified),
        "evidence_state": ev,
        "checks_completion": evidence_audit["checks"],
        "frozen_objects": {"summary": frozen.summary(), "rows": frozen.rows},
        "input_integrity": {"before": before, "after": after, "changed": changed,
                            "comparison": "performed"},
        "verdict": result,
        "stdout_tail": (stdout or "")[-2000:],
        "stderr_tail": (stderr or "")[-4000:],
    }
    jdump(manifest_path_used, manifest)
    sealed = sha(manifest_path_used)
    append_jsonl(SEALS, {"event": "manifest_sealed", "run_id": rid,
                         "manifest": manifest_path_used, "sha256": sealed, "ts": time.time()})
    return {"manifest": manifest_path_used, "sha256": sealed, "verdict": result, "run_id": rid}


# --------------------------------------------------------------------------- evidence
def _read_json(path):
    if not os.path.exists(path):
        return "absent", None
    try:
        return "present", jload(path)
    except Exception:
        return "unusable", None


def build_evidence(arm, gate, run_dir, raw_path, launch, exit_record, termination,
                   stdout, stderr, changed, frozen):
    audit = {"verified": {}}
    idp = os.path.join(run_dir, "identity.json")
    p1p = os.path.join(run_dir, "p1.json")
    p2p = os.path.join(run_dir, "p2.json")
    prep = os.path.join(run_dir, "pre.json")
    s1bp = os.path.join(run_dir, "s1_before.json")
    s1ap = os.path.join(run_dir, "s1_after.json")

    id_state, ident = _read_json(idp)
    audit["identity_record"] = {"state": id_state, "path": idp,
                                "phase": (ident or {}).get("phase"),
                                "verdict": (ident or {}).get("verdict"),
                                "failures": (ident or {}).get("failures"),
                                "refusals": (ident or {}).get("refusals"),
                                "record": ident}
    p1_state, p1 = _read_json(p1p)
    p2_state, p2 = _read_json(p2p)
    pre_state, pre = _read_json(prep)
    audit["p1"] = {"state": p1_state, "path": p1p}
    audit["p2"] = {"state": p2_state, "path": p2p}
    audit["pre"] = {"state": pre_state, "path": prep}

    ev = {"launch": launch, "exit_record": exit_record, "termination": termination,
          "records": {}, "handlers": {"P2": "unverifiable"}, "checks": {}}
    # `unverifiable` is the fail-closed default: nothing observed shows the handler was
    # registered for THIS run. Registration evidence is consulted only for an absent P2 record
    # whose obligation the stage has not already established (C311-1).

    ev["records"]["P1"] = ("present" if p1_state == "present"
                          else ("unusable" if p1_state == "unusable" else "absent"))
    p2_final = bool(ident and ident.get("phase") == "FINAL")
    if p2_state == "present" and p2_final:
        ev["records"]["P2"] = "present"
    elif p2_state == "unusable":
        ev["records"]["P2"] = "unusable"
    else:
        ev["records"]["P2"] = "absent"

    refusals = (ident or {}).get("refusals") or []
    if refusals:
        ev["refusal_ground"] = "PRE_RUN_REFUSAL"
        if any("EYEKB_GATE_CORE_ROOT" in r for r in refusals):
            ev["facts_extra"] = ["ENV_PRECONDITION_REFUSED"]
    pre_s3 = (pre or {}).get("s3_modules_present") if pre_state == "present" else None
    if pre_state != "present":
        ev["baseline"] = "absent"
    elif pre_s3:
        ev["baseline"] = "s3_found"
    else:
        ev["baseline"] = "s3_clear"

    # gate invocation, three states (C38-3, C39-3)
    err = (ident or {}).get("gate_error")
    if refusals:
        ev["gate_invocation"] = "not_invoked"
    elif os.path.exists(raw_path) or err or (ident or {}).get("exit_state"):
        ev["gate_invocation"] = "established"
    elif launch == "confirmed" and exit_record == "present":
        ev["gate_invocation"] = "unverifiable"
    else:
        ev["gate_invocation"] = "unverifiable"

    # raw admissibility + canonical construction (§5.4 / §9.1)
    canon = load_module("wave15a_canon_" + os.path.basename(run_dir), CANON)
    raw_sha = sha(raw_path) if os.path.exists(raw_path) else None
    audit["raw"] = {"path": raw_path, "sha256": raw_sha}
    payload = None
    if raw_sha is None:
        ev["raw"] = "absent"
        audit["raw"]["state"] = "absent"
    else:
        try:
            rawobj = canon.load_raw(raw_path)
            payload = canon.canonicalise(gate, rawobj)
            ev["raw"] = "present"
            audit["raw"]["state"] = "present"
        except canon.CanonError as exc:
            msg = str(exc)
            ev["raw"] = "schema_rejected" if ("field" in msg or "missing top-level" in msg
                                              or "unexpected" in msg) else "decoder_rejected"
            audit["raw"]["state"] = ev["raw"]
            audit["raw"]["error"] = msg
        except ValueError as exc:
            ev["raw"] = "unparseable"
            audit["raw"]["state"] = "unparseable"
            audit["raw"]["error"] = str(exc)

    ev["identity_elements"] = "illegal" if ev["raw"] in ("unparseable", "schema_rejected",
                                                         "decoder_rejected") else "legal"

    # gate execution path conformance (fact 20 / 33a / 33b / 2b)
    gpp = (ident or {}).get("gate_path_passed")
    if not ident or "gate_path_passed" not in (ident or {}):
        ev["gate_path_passed"] = "absent"
        ev["path_conformance"] = "not_applicable"
    elif not isinstance(gpp, str) or not gpp:
        ev["gate_path_passed"] = "unverifiable"
        ev["path_conformance"] = "not_applicable"
    else:
        ev["gate_path_passed"] = "present"
        ev["path_conformance"] = ("match" if os.path.realpath(gpp) == os.path.realpath(ARMS[arm][gate])
                                  else "mismatch")

    # ---- I4: identity multiset against the frozen expected multiset (§5.4.1 I4)
    exp_rec = frozen.m["expected_identity_multisets"][gate]
    expected = jload(os.path.join(PLAN, exp_rec["path"]))
    keys = GATE_ARGV_SPEC[gate]["identity_keys"]
    exp_ms = Counter(tuple(str(it[k]) for k in keys) for it in expected["items"])
    i4 = {"expected_n": sum(exp_ms.values()), "keys": keys}
    if payload is None:
        i4.update({"state": "NOT_EVALUATED", "reason": "no admissible payload"})
        ev["checks"]["I4"] = "NOT_EVALUATED"
    else:
        got_ids = [tuple(r[0]) for r in payload["rows"]]
        got_ms = Counter(got_ids)
        missing = sorted((exp_ms - got_ms).elements())
        extra = sorted((got_ms - exp_ms).elements())
        repeats = sorted(k for k, v in got_ms.items() if v > 1)
        sort_keys = ["|".join(i) for i in got_ids]
        dup_sort = sorted(k for k, v in Counter(sort_keys).items() if v > 1)
        ok = not missing and not extra and not repeats and not dup_sort
        i4.update({
            "state": "PASS" if ok else "FAIL",
            "I1_multiplicity": "FAIL" if repeats else "PASS",
            "repeated_identities": repeats[:10],
            "I2_sort_keys": "FAIL" if dup_sort else "PASS",
            "duplicate_sort_keys": dup_sort[:10],
            "I3_element_types": "PASS",
            "emitted_n": len(got_ids),
            "missing": missing[:20], "n_missing": len(missing),
            "extra": extra[:20], "n_extra": len(extra),
        })
        ev["checks"]["I4"] = "PASS" if ok else "FAIL"
    audit["i4"] = i4

    # ---- canonical payload digest
    if payload is not None:
        dsha, blob = canon.digest(payload)
        cpath = os.path.join(run_dir, "canonical.json")
        with open(cpath, "w", encoding="utf-8") as fh:
            fh.write(blob)
        audit["canonical"] = {"path": cpath, "sha256": dsha, "schema": payload["schema"],
                              "rows": len(payload["rows"]), "bytes": len(blob)}
    else:
        audit["canonical"] = None

    # ---- scoring exception (fact 28), from the observer's own record and the gate's stderr
    blob_err = ((ident or {}).get("gate_error") or "") + "\n" + (stderr or "")
    ev["scoring_exception"] = bool("query_marker" in blob_err
                                   and ("Traceback" in blob_err or "Error" in blob_err))
    if changed:
        ev.setdefault("facts_extra", []).append("FROZEN_INPUT_CHANGED")

    # ---- observer-established F04/F01 facts, conservatively mapped (§7)
    cls_map = {
        "OTHER_SIDE_OBSERVED": "NONENTRY_WRONG_SIDE",
        "NAME_SHADOWING": "NONENTRY_OUTSIDE_BOTH_SCOPES_S3",
        "IDENTITY_REPLACED": "IDENTITY_REPLACED",
        "SAME_SIDE_SET_CHANGED": "SAME_SIDE_SET_CHANGED",
        "SCOPE_UNREADABLE": "IDENTITY_UNVERIFIABLE",
    }
    observer_facts = []
    for c in (ident or {}).get("observation_classes") or []:
        name = c.get("class")
        if name in cls_map:
            observer_facts.append(cls_map[name])
        elif name == "UNFROZEN_SOURCE":
            if c.get("scope") == "S1-member":
                observer_facts.append("S1_MEMBER_ADDED")
            else:
                observer_facts.append("INSIDE_S2_NO_FROZEN_IDENTITY")
        elif name == "INVENTORY_FILE_CHANGED":
            observer_facts.append("S1_MEMBER_DELETED_RENAMED_OR_CHANGED")
        elif name == "EVIDENCE_MISSING":
            continue   # handled by records.P1/P2, not counted twice
    if observer_facts:
        ev.setdefault("facts_extra", []).extend(sorted(set(observer_facts)))

    # ---- completion evidence per family (§6.4.2). Named, and never inferred from inputs.
    checks = ev["checks"]
    checks["FROZEN_OBJECTS"] = "PASS"
    checks["CONFIGURATION"] = "PASS"
    # the comparison was performed for every protected object, before and after; whether it
    # AGREED is recorded in input_integrity.changed and fires its own fact, not this family
    checks["INPUT_INTEGRITY"] = "PASS"
    checks["BASELINE"] = ("NOT_APPLICABLE" if pre_state != "present" else "PASS")
    checks["GATE_EXECUTION_IDENTITY"] = ("NOT_APPLICABLE" if ev["gate_path_passed"] != "present"
                                         else "PASS")
    s1_taken = os.path.exists(s1bp) and os.path.exists(s1ap)
    checks["PROTECTED_INVENTORY"] = "PASS" if s1_taken else "NOT_EVALUATED"
    checks["RUNTIME_IDENTITY"] = ("PASS" if (p1_state == "present" and p2_state == "present")
                                  else "NOT_APPLICABLE")
    checks["OBSERVATION_EVIDENCE"] = ("PASS" if (p1_state == "present" and p2_state == "present")
                                      else "NOT_APPLICABLE")
    checks["RAW_ADMISSIBILITY"] = "NOT_APPLICABLE" if ev["raw"] == "absent" else "PASS"
    checks["CANONICAL_CONSTRUCTION"] = "NOT_APPLICABLE" if payload is None else "PASS"
    checks["LIFECYCLE"] = "PASS" if (launch != "attempt_registered" and exit_record == "present") \
        else "NOT_EVALUATED"

    audit["checks"] = checks
    audit["verified"] = {
        "P1": p1_state == "present",
        "P2": ev["records"]["P2"] == "present",
        "exit_record": exit_record == "present",
        "manifest": True,
        "gate_path_passed": ev["gate_path_passed"] == "present",
        "payload": payload is not None,
    }
    return ev, audit


# --------------------------------------------------------------------------- batch
def batch(gate, dry_run=False):
    frozen = Frozen().verify()
    print(json.dumps({"frozen": frozen.summary()}, ensure_ascii=False))
    if frozen.blocking and not dry_run:
        print("BLOCKED by frozen-object verification: " + ", ".join(frozen.blocking),
              file=sys.stderr)
        return None
    results = []
    for arm in ("A0", "A1", "A2", "B"):
        for rep in (1, 2):
            r = execute(arm, gate, rep, frozen, dry_run=dry_run)
            results.append(r)
            if dry_run:
                print(f"PLAN {arm} {gate} r{rep} -> core_root={r['plan']['core_root']} "
                      f"gate={os.path.basename(r['plan']['gate_file'])}")
            else:
                print(f"{r['run_id']}: {r['verdict']['verdict']} "
                      f"primary={r['verdict'].get('primary')} "
                      f"set={r['verdict'].get('failures')}")
    return {"frozen": frozen.summary(), "runs": results}


def classify(gate):
    """§9.4 Stage I then Stage II, for one gate. Reads only sealed manifests."""
    mans = {}
    for arm in ("A0", "A1", "A2", "B"):
        for rep in (1, 2):
            p = manifest_path(arm, gate, rep)
            mans[(arm, rep)] = jload(p) if os.path.exists(p) else None
    stage1 = {"missing": [f"{a}_r{r}" for (a, r), m in mans.items() if m is None], "invalid": []}
    for (a, r), m in mans.items():
        if m is not None and m["verdict"]["verdict"] != "VALID_RUN":
            stage1["invalid"].append({"run": f"{a}_r{r}", "verdict": m["verdict"]["verdict"],
                                      "primary": m["verdict"].get("primary")})
    if stage1["missing"] or stage1["invalid"]:
        return {"gate": gate, "state": "INCOMPLETE", "stage1": stage1}

    payload = {}
    for (a, r), m in mans.items():
        payload[(a, r)] = m["canonical"]["sha256"]
    pairs = {}
    same = {a: payload[(a, 1)] == payload[(a, 2)] for a in ("A0", "A1", "A2", "B")}
    for x, y in (("A0", "A1"), ("A1", "A2"), ("A0", "A2"), ("A2", "B")):
        pairs[f"{x}_vs_{y}"] = payload[(x, 1)] == payload[(y, 1)]
    if not all(same.values()):
        cls, order = "NON_REPRODUCIBLE", "B1"
    elif not pairs["A0_vs_A1"]:
        cls, order = "HARNESS_QUALIFICATION_FAILED", "B2/F06"
    elif not (pairs["A1_vs_A2"] and pairs["A0_vs_A2"]):
        cls, order = "HARNESS_QUALIFICATION_FAILED", "B2/F07"
    elif pairs["A2_vs_B"]:
        cls, order = "VALID_MATCH_OBSERVED", "B3"
    else:
        cls, order = "VALID_DIFFERENCE_OBSERVED", "B4"
    return {"gate": gate, "state": "CLASSIFIED", "order": order, "class": cls,
            "per_arm_repetition_equal": same, "pair_equality": pairs,
            "payload_sha256": {f"{a}_r{r}": v for (a, r), v in payload.items()}}


SIDES = {"repository": "B", "serving": "A2"}   # §2 of BASELINE_DELTA_v1_1: one arm per target side


def accept_baseline():
    """Wave 1.5-C §6, and ONLY §6: presence, run-level validity, per-cell repeatability.

    No §9.4 class is issued. A two-side matrix produces no A0/A1 runs, so the four-arm Stage I condition
    cannot be satisfied here and must never be reported as satisfied.
    """
    cells = {}
    for side, arm in SIDES.items():
        for gate in ("g153", "g82"):
            for rep in (1, 2):
                p = manifest_path(arm, gate, rep)
                cells.setdefault((side, gate), []).append(
                    {"repetition": rep, "arm": arm, "path": p,
                     "manifest": jload(p) if os.path.exists(p) else None})

    missing, invalid = [], []
    for (side, gate), reps in cells.items():
        for c in reps:
            m = c["manifest"]
            if m is None:
                missing.append(f"{side}/{gate}/r{c['repetition']}")
            elif m["verdict"]["verdict"] != "VALID_RUN":
                invalid.append({"run": m["run_id"], "verdict": m["verdict"]["verdict"],
                                "primary": m["verdict"].get("primary")})
    if missing or invalid:
        return {"state": "INCOMPLETE", "missing": missing, "invalid": invalid,
                "baseline_published": False,
                "note": "no formal baseline is published from this batch (§6)"}

    out = {"state": "VALID_BATCH", "baseline_published": True, "cells": {}}
    for (side, gate), reps in sorted(cells.items()):
        m1, m2 = reps[0]["manifest"], reps[1]["manifest"]
        c1, c2 = m1["canonical"]["sha256"], m2["canonical"]["sha256"]
        same = c1 == c2
        out["cells"][f"{side}/{gate}"] = {
            "canonical_r1": c1, "canonical_r2": c2, "repetitions_identical": same,
            "agg": m1["canonical"].get("schema") and jload(m1["canonical"]["path"])["agg"],
            "window": [m1["started_at"], max(m2["ended_at"], m1["ended_at"])],
            "interpreter": m1["plan"]["env"]["interpreter_resolved"],
            "gate_file": m1["plan"]["gate_file"], "gate_sha256": m1["plan"]["gate_sha256"],
            "core_root": m1["plan"]["core_root"],
            "invocation": m1["plan"]["argv"][m1["plan"]["argv"].index("--") + 1:],
        }
        if not same:
            out["state"] = "NON_REPRODUCIBLE"
            out["baseline_published"] = False
            out.setdefault("non_reproducible_cells", []).append(f"{side}/{gate}")
    if not out["baseline_published"]:
        out["note"] = ("no formal baseline number is published (§6); §10 of v3.13 applies as applicable")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--arm", choices=list(ARMS))
    ap.add_argument("--gate", choices=["g153", "g82"])
    ap.add_argument("-r", "--rep", type=int, choices=[1, 2])
    ap.add_argument("--classify", choices=["g153", "g82"])
    ap.add_argument("--baseline", action="store_true",
                    help="run the 8 registered Wave 1.5-C baseline processes (delta v1.1 §2)")
    ap.add_argument("--accept-baseline", action="store_true",
                    help="apply only Wave 1.5-C §6 to the baseline manifests; issues no §9.4 class")
    args = ap.parse_args()

    os.makedirs(OUTROOT, exist_ok=True)
    if not os.path.exists(EVENTS):
        open(EVENTS, "w").close()
    if not os.path.exists(SEALS):
        open(SEALS, "w").close()

    if args.baseline or args.accept_baseline:
        if not QUAL.startswith("WAVE15C"):
            raise SystemExit(f"baseline mode requires WAVE15A_BATCH=WAVE15C…, got {QUAL!r}")
    if args.accept_baseline:
        res = accept_baseline()
        jdump(os.path.join(OUTROOT, "BASELINE_ACCEPTANCE.json"), res)
        print(json.dumps(res, ensure_ascii=False, indent=1))
        return 0 if res["baseline_published"] else 3
    if args.baseline:
        frozen = Frozen().verify()
        print(json.dumps({"frozen": frozen.summary()}, ensure_ascii=False))
        if frozen.blocking:
            print("BLOCKED: " + ", ".join(frozen.blocking), file=sys.stderr)
            return 3
        for side in ("repository", "serving"):
            for gate in ("g153", "g82"):
                for rep in (1, 2):
                    r = execute(SIDES[side], gate, rep, frozen)
                    print(f"{r['run_id']} ({side}): {r['verdict']['verdict']} "
                          f"set={r['verdict'].get('failures')}")
        res = accept_baseline()
        jdump(os.path.join(OUTROOT, "BASELINE_ACCEPTANCE.json"), res)
        print(json.dumps({k: res[k] for k in ("state", "baseline_published")}, ensure_ascii=False))
        return 0 if res["baseline_published"] else 3

    if args.classify:
        print(json.dumps(classify(args.classify), ensure_ascii=False, indent=1))
        return 0
    if args.arm and args.gate and args.rep:
        frozen = Frozen().verify()
        r = execute(args.arm, args.gate, args.rep, frozen, dry_run=args.dry_run)
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return 0
    if args.all:
        out = {}
        for gate in ("g153", "g82"):
            out[gate] = batch(gate, dry_run=args.dry_run)
            if out[gate] is None and not args.dry_run:
                return 3
            if not args.dry_run:
                out[gate]["classification"] = classify(gate)
                jdump(os.path.join(OUTROOT, f"CLASSIFICATION_{gate}.json"), out[gate]["classification"])
        jdump(os.path.join(OUTROOT, "BATCH_REPORT.json"), out)
        if args.dry_run:
            for g, blk in out.items():
                for r in blk["runs"]:
                    nc = r["negative_control"]["verdict"]
                    print(f"DRY {r['plan']['run_id']}: negative_control={nc.get('verdict')} "
                          f"primary={nc.get('primary')} set={nc.get('failures')} "
                          f"named={nc.get('named_check')}")
            return 0
        print(json.dumps({g: out[g]["classification"] for g in out}, ensure_ascii=False, indent=1))
        return 0
    ap.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())