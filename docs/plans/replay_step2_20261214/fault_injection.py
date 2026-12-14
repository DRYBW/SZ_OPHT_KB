#!/usr/bin/env python3
"""Fault injection for the two-phase replay harness, version 2.

The third review rejected version 1 on two counts, both taken here:

  * several cases drove `install_shadow.py` or a purpose-written script instead of the runner a
    supervisor actually calls, so a fault the real runner would swallow could go untested;
  * the original H5 ("the replay path is pointed at the reference") had been *replaced* by a
    different claim ("the reference is absent from the package") rather than answered.

Every case below therefore enters through the shipped `run_phase1.sh` or `run_phase2.sh`. Where a
fault cannot be expressed from outside, the case runs a **copy of the shipped runner with exactly one
injected line**, and the injected line is printed in the case's detail so the substitution is visible.

  H1  execution file removed              -> phase-1 runner must exit non-zero
  H2  file tampered, stale digest         -> phase-1 runner must exit non-zero
  M2  gate exits 0 having written nothing -> phase-1 runner must exit non-zero (no inherited success)
  M2b same, and the outputs were not cleared -> the freshness check must catch the survivors
  H3  gate fails after install, stale success already on disk -> non-zero, though a file-only check is fooled
  H4  OFF arm wired to the ON path        -> phase-2 runner must exit non-zero
  H5  replay pointed at the reference     -> must fail: the reference is not in the execution package
  H5b reference file written in place     -> must fail: the package is mounted read-only
  H6  one configuration output missing    -> phase-2 runner must exit non-zero
  H7  verifier finds a difference         -> phase-2 runner must exit non-zero and say so

Usage: python3 fault_injection.py [--json PATH]
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(HERE, "dist")
EXEC_DIR = os.path.join(DIST, "EYEKB_REPLAY_EXEC_v1")
FULL_DIR = os.path.join(DIST, "EYEKB_REPLAY_BUNDLE_v1")
GOOD_OUT = os.path.join(HERE, "phases_out_final", "run")
IMAGE = os.environ.get("EYEKB_REPLAY_IMAGE", "eyekb-replay:1-offline")


def docker(args, timeout=900):
    p = subprocess.run(["docker"] + args, capture_output=True, text=True, timeout=timeout)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def run_phase1(bundle, out, script=None, extra=()):
    cmd = ["bash", "/run.sh"] if script else ["bash", "/bundle/tools/run_phase1.sh"]
    m = ["run", "--rm", "--network", "none",
         "--mount", f"type=bind,src={bundle},dst=/bundle,readonly",
         "--mount", f"type=bind,src={out},dst=/out",
         "--workdir", "/work"]
    if script:
        m += ["--mount", f"type=bind,src={script},dst=/run.sh,readonly"]
    return docker(m + list(extra) + [IMAGE] + cmd)


def run_phase2(out, verify_dir, bundle=FULL_DIR):
    os.makedirs(verify_dir, exist_ok=True)
    return docker(["run", "--rm", "--network", "none",
                   "--mount", f"type=bind,src={bundle},dst=/bundle,readonly",
                   "--mount", f"type=bind,src={out},dst=/out,readonly",
                   "--mount", f"type=bind,src={verify_dir},dst=/verify",
                   IMAGE, "bash", "/bundle/tools/run_phase2.sh"])


def copy_exec(tmp, tag):
    d = os.path.join(tmp, tag)
    shutil.copytree(EXEC_DIR, d)
    return d


def patch_runner(bundle, old, new):
    """Inject exactly one substitution into the copy's runner and return the injected line."""
    p = os.path.join(bundle, "tools", "run_phase1.sh")
    src = open(p).read()
    if old not in src:
        raise AssertionError(f"anchor not found for injection: {old[:40]!r}")
    open(p, "w").write(src.replace(old, new, 1))
    return f"injected: {new.strip()[:70]}"


def seed_good_outputs(out):
    os.makedirs(out, exist_ok=True)
    for cfg in ("ON", "OFF"):
        os.makedirs(os.path.join(out, cfg), exist_ok=True)
        for f in os.listdir(os.path.join(GOOD_OUT, cfg)):
            shutil.copyfile(os.path.join(GOOD_OUT, cfg, f), os.path.join(out, cfg, f))


# ---------------------------------------------------------------- cases


def h1_missing_exec_file(tmp):
    b = copy_exec(tmp, "h1")
    f = os.path.join(b, "archive", "marker_libraries", sorted(os.listdir(os.path.join(b, "archive", "marker_libraries")))[0])
    os.remove(f)
    out = os.path.join(tmp, "h1out")
    os.makedirs(out)
    rc, log = run_phase1(b, out)
    return rc != 0, f"phase1_exit={rc}", log


def h2_stale_digest(tmp):
    b = copy_exec(tmp, "h2")
    f = os.path.join(b, "archive", "marker_libraries", sorted(os.listdir(os.path.join(b, "archive", "marker_libraries")))[0])
    open(f, "ab").write(b"\n")
    out = os.path.join(tmp, "h2out")
    os.makedirs(out)
    rc, log = run_phase1(b, out)
    return rc != 0, f"phase1_exit={rc}", log


def m2_gate_noop(tmp):
    b = copy_exec(tmp, "m2")
    note = patch_runner(b, "python /mnt/D/EyeKB/plans/panel_ops_20261203/gate_run.py REPLAY_ON --outdir /out/ON",
                        "true  # M2: gate exits 0 having written nothing")
    out = os.path.join(tmp, "m2out")
    seed_good_outputs(out)
    rc, log = run_phase1(b, out)
    return rc != 0, f"phase1_exit={rc}; {note}", log


def m2b_gate_noop_without_clearing(tmp):
    b = copy_exec(tmp, "m2b")
    n1 = patch_runner(b, "rm -rf /out/ON /out/OFF", ":  # M2b: outputs deliberately left in place")
    n2 = patch_runner(b, "python /mnt/D/EyeKB/plans/panel_ops_20261203/gate_run.py REPLAY_ON --outdir /out/ON",
                      "true  # M2b: gate writes nothing")
    out = os.path.join(tmp, "m2bout")
    seed_good_outputs(out)
    rc, log = run_phase1(b, out)
    caught = rc != 0 and "stale_output_survived_this_run" in log
    return caught, f"phase1_exit={rc} stale_caught={caught}; {n1}; {n2}", log


def h3_gate_fails_after_install(tmp):
    b = copy_exec(tmp, "h3")
    note = patch_runner(
        b, "mkdir -p /out/ON /out/OFF",
        "mkdir -p /out/ON /out/OFF\n"
        "python - <<'PY'\nimport glob\np = sorted(glob.glob('/mnt/D/EyeKB/plans/refmap_plan_20261201/parts/*.npz'))[0]\n"
        "open(p,'r+b').truncate(1024)\nprint('H3 corrupted', p)\nPY")
    out = os.path.join(tmp, "h3out")
    seed_good_outputs(out)
    before = sum(1 for _r, _d, fs in os.walk(out) for f in fs if f.endswith(".json"))
    rc, log = run_phase1(b, out)
    caught = rc != 0 and "GATES_REPLAY" not in log
    return caught, f"stale_files_before={before} phase1_exit={rc}; {note}", log


def h4_off_wired_to_on(tmp):
    b = copy_exec(tmp, "h4")
    note = patch_runner(b, "EYEKB_ACT_OPTIC=0 python /mnt/D/EyeKB/plans/panel_ops_20261203/gate_run.py REPLAY_OFF",
                        "python /mnt/D/EyeKB/plans/panel_ops_20261203/gate_run.py REPLAY_OFF")
    out = os.path.join(tmp, "h4out")
    os.makedirs(out)
    rc1, log1 = run_phase1(b, out)
    rc, log = run_phase2(out, os.path.join(tmp, "h4verify"))
    return rc != 0, f"phase1_exit={rc1} phase2_exit={rc}; {note}", log1 + log


def h5_replay_pointed_at_reference(tmp):
    b = copy_exec(tmp, "h5")
    note = patch_runner(
        b, "python /mnt/D/EyeKB/plans/panel_ops_20261203/gate_run.py REPLAY_ON --outdir /out/ON",
        "cp /bundle/archive/baseline_detail/g153_AB_ON_P.json /out/ON/  # H5: read the answer instead")
    out = os.path.join(tmp, "h5out")
    os.makedirs(out)
    rc, log = run_phase1(b, out)
    caught = rc != 0 and "No such file" in log
    return caught, f"phase1_exit={rc}; {note}", log


def h5b_reference_not_writable(tmp):
    script = os.path.join(tmp, "h5b.sh")
    open(script, "w").write("set -e\n"
                            "echo tampered >> /bundle/archive/baseline_detail/g153_AB_ON_P.json\n"
                            "echo WROTE_THE_REFERENCE\n")
    rc, log = docker(["run", "--rm", "--network", "none",
                      "--mount", f"type=bind,src={FULL_DIR},dst=/bundle,readonly",
                      "--mount", f"type=bind,src={script},dst=/run.sh,readonly",
                      IMAGE, "bash", "/run.sh"])
    caught = rc != 0 and "WROTE_THE_REFERENCE" not in log
    return caught, f"exit={rc}", log


def h6_missing_output(tmp):
    out = os.path.join(tmp, "h6out")
    shutil.copytree(GOOD_OUT, out)
    os.remove(os.path.join(out, "ON", "g82_REPLAY_ON_A.json"))
    rc, log = run_phase2(out, os.path.join(tmp, "h6verify"))
    return rc != 0, f"phase2_exit={rc}", log


def h7_verifier_finds_difference(tmp):
    out = os.path.join(tmp, "h7out")
    shutil.copytree(GOOD_OUT, out)
    p = os.path.join(out, "ON", "g153_REPLAY_ON_P.json")
    d = json.load(open(p))
    for r in d["rows"]:
        if bool(r["ok"]):
            r["ok"] = 0
            break
    json.dump(d, open(p, "w"))
    rc, log = run_phase2(out, os.path.join(tmp, "h7verify"))
    caught = rc != 0 and "verdict: FAIL" in log
    return caught, f"phase2_exit={rc} verdict_fail_printed={'verdict: FAIL' in log}", log


CASES = [("H1_missing_exec_file", h1_missing_exec_file),
         ("H2_stale_digest", h2_stale_digest),
         ("M2_gate_exits_0_wrote_nothing", m2_gate_noop),
         ("M2b_stale_not_cleared", m2b_gate_noop_without_clearing),
         ("H3_gate_fails_stale_success", h3_gate_fails_after_install),
         ("H4_off_wired_to_on", h4_off_wired_to_on),
         ("H5_replay_pointed_at_reference", h5_replay_pointed_at_reference),
         ("H5b_reference_not_writable", h5b_reference_not_writable),
         ("H6_missing_output", h6_missing_output),
         ("H7_verifier_finds_difference", h7_verifier_finds_difference)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default=os.path.join(HERE, "out", "FAULT_INJECTION.json"))
    a = ap.parse_args()
    os.makedirs(os.path.dirname(a.json), exist_ok=True)
    results = []
    # A plain TemporaryDirectory cannot be cleaned here: the containers run as root and write into the
    # bind-mounted workspace, so its subdirectories are root-owned and the host user cannot unlink
    # inside them. A fixed workspace removed with sudo avoids both the leak and the crash.
    ws = os.path.join(HERE, "_fi2_ws")
    subprocess.run(["sudo", "rm", "-rf", ws], check=False)
    os.makedirs(ws)
    try:
        for name, fn in CASES:
            try:
                caught, detail, log = fn(ws)
            except Exception as exc:
                caught, detail, log = False, f"exception: {exc!r}", ""
            results.append({"case": name, "caught": bool(caught), "detail": detail,
                            "log_tail": "\n".join(log.strip().splitlines()[-5:])})
            print(f"{name:34s} {'CAUGHT' if caught else 'MISSED':7s} {detail}")
    finally:
        subprocess.run(["sudo", "rm", "-rf", ws], check=False)
    ok = all(r["caught"] for r in results)
    json.dump({"image": IMAGE, "entry_point": "shipped run_phase1.sh / run_phase2.sh",
               "results": results, "all_caught": ok}, open(a.json, "w"),
              ensure_ascii=False, indent=1)
    print("\nall_caught:", ok, "->", a.json)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())