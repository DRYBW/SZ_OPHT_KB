#!/usr/bin/env python3
"""Fault injection for the two-phase replay harness.

The reviewer's precondition for using this harness to approve behaviour-changing migrations is that it
must fail loudly under known faults, not only pass under the happy path. Each case below injects one
fault and asserts on the *exit status* of the entry point a supervisor would actually call.

H1  missing execution file          -> install_shadow.py must exit non-zero
H2  tampered file, stale digest     -> install_shadow.py must exit non-zero
H3  gate exits non-zero but leaves   -> the phase-1 runner must exit non-zero, even though a checker
    a stale successful output           that only looks for output files would be fooled
H4  OFF wired to the ON path        -> verify.py must exit non-zero (byte and row mismatch on OFF)
H5  gate tries to read a reference  -> must fail: the reference is absent from the execution package
H6  missing configuration output    -> verify.py must exit non-zero
H7  comparator failure swallowed    -> verify.py must exit non-zero and the shell wrapper must propagate it

Usage: python3 fault_injection.py [--json out.json]
Exit code 0 only if every injected fault was caught.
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
GOOD_OUT = os.path.join(HERE, "phases_out", "run")
IMAGE = os.environ.get("EYEKB_REPLAY_IMAGE", "eyekb-replay:1-offline")


def docker(args, timeout=900):
    p = subprocess.run(["docker"] + args, capture_output=True, text=True, timeout=timeout)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def copy_bundle(src, dst):
    shutil.copytree(src, dst)
    return dst


def first_exec_file(bundle, bucket, suffix):
    d = os.path.join(bundle, "archive", bucket)
    for n in sorted(os.listdir(d)):
        if n.endswith(suffix):
            return os.path.join(d, n)
    raise SystemExit(f"no {suffix} under {d}")


def install_rc(bundle):
    rc, log = docker(["run", "--rm", "--network", "none",
                      "--mount", f"type=bind,src={bundle},dst=/bundle,readonly",
                      IMAGE, "python", "/bundle/tools/install_shadow.py",
                      "--bundle", "/bundle", "--target", "/mnt/D/EyeKB"])
    return rc, log


def verify_rc(out_dir, bundle):
    rc, log = docker(["run", "--rm", "--network", "none",
                      "--mount", f"type=bind,src={bundle},dst=/bundle,readonly",
                      "--mount", f"type=bind,src={out_dir},dst=/out,readonly",
                      IMAGE, "python", "/bundle/tools/verify.py",
                      "--out", "/out", "--bundle", "/bundle", "--json", "/tmp/v.json"])
    return rc, log


def h1_missing_execution_file(tmp):
    b = copy_bundle(EXEC_DIR, os.path.join(tmp, "h1"))
    os.remove(first_exec_file(b, "marker_libraries", ".json"))
    rc, log = install_rc(b)
    return rc != 0, f"install exit={rc}", log


def h2_stale_digest(tmp):
    b = copy_bundle(EXEC_DIR, os.path.join(tmp, "h2"))
    f = first_exec_file(b, "marker_libraries", ".json")
    with open(f, "ab") as fh:
        fh.write(b"\n")
    rc, log = install_rc(b)
    return rc != 0, f"install exit={rc}", log


def h3_nonzero_gate_stale_output(tmp):
    """Pre-populate a successful output, break an installed input, run the gate, require non-zero."""
    b = copy_bundle(EXEC_DIR, os.path.join(tmp, "h3b"))
    out = os.path.join(tmp, "h3out")
    os.makedirs(out)
    for f in os.listdir(GOOD_OUT):
        if f.endswith(".json"):
            shutil.copyfile(os.path.join(GOOD_OUT, f), os.path.join(out, f))
    for cfg in ("ON", "OFF"):
        os.makedirs(os.path.join(out, cfg), exist_ok=True)
        for f in os.listdir(os.path.join(GOOD_OUT, cfg)):
            shutil.copyfile(os.path.join(GOOD_OUT, cfg, f), os.path.join(out, cfg, f))
    # A supervisor that only checks "are there output files?" is fooled already:
    naive_ok = sum(1 for _r, _d, fs in os.walk(out) for f in fs if f.endswith(".json")) >= 2
    script = os.path.join(tmp, "h3_runner.sh")
    open(script, "w").write(
        "set -euo pipefail\n"
        "python /bundle/tools/install_shadow.py --bundle /bundle --target /mnt/D/EyeKB\n"
        "python - <<'PY'\n"
        "import glob\n"
        "p = sorted(glob.glob('/mnt/D/EyeKB/plans/refmap_plan_20261201/parts/*.npz'))[0]\n"
        "open(p, 'r+b').truncate(1024)\n"
        "print('corrupted', p)\n"
        "PY\n"
        "python /mnt/D/EyeKB/plans/panel_ops_20261203/gate_run.py REPLAY_ON --outdir /out/ON\n"
        "echo GATE_RETURNED_ZERO_BUT_SHOULD_NOT\n")
    rc, log = docker(["run", "--rm", "--network", "none",
                      "--mount", f"type=bind,src={b},dst=/bundle,readonly",
                      "--mount", f"type=bind,src={out},dst=/out",
                      "--mount", f"type=bind,src={script},dst=/run.sh,readonly",
                      "--workdir", "/work",
                      IMAGE, "bash", "/run.sh"])
    caught = rc != 0 and "GATE_RETURNED_ZERO_BUT_SHOULD_NOT" not in log
    return caught, f"stale_outputs_present={naive_ok} runner_exit={rc}", log


def h4_off_wired_to_on(tmp):
    out = os.path.join(tmp, "h4out")
    os.makedirs(out)
    for cfg in ("ON", "OFF"):
        os.makedirs(os.path.join(out, cfg))
        for f in os.listdir(os.path.join(GOOD_OUT, cfg)):
            shutil.copyfile(os.path.join(GOOD_OUT, cfg, f), os.path.join(out, cfg, f))
    # The fault: the OFF arm silently ran the ON path.
    for f in os.listdir(os.path.join(out, "ON")):
        if f.startswith("g153_REPLAY_ON_"):
            arm = f.split("_")[-1]
            shutil.copyfile(os.path.join(out, "ON", f),
                            os.path.join(out, "OFF", f"g153_REPLAY_OFF_{arm}"))
        if f.startswith("g82_REPLAY_ON_"):
            arm = f.split("_")[-1]
            shutil.copyfile(os.path.join(out, "ON", f),
                            os.path.join(out, "OFF", f"g82_REPLAY_OFF_{arm}"))
    rc, log = verify_rc(out, FULL_DIR)
    return rc != 0, f"verify exit={rc}", log


def h5_read_the_reference(tmp):
    b = copy_bundle(EXEC_DIR, os.path.join(tmp, "h5"))
    present = any(os.path.exists(os.path.join(b, "archive", bk))
                  for bk in ("results", "baseline_detail"))
    script = os.path.join(tmp, "h5_runner.sh")
    open(script, "w").write(
        "set -euo pipefail\n"
        "python /bundle/tools/install_shadow.py --bundle /bundle --target /mnt/D/EyeKB\n"
        "for d in /bundle/archive/results /bundle/archive/baseline_detail; do\n"
        "  echo \"$d $( [ -e $d ] && echo present || echo ABSENT )\"\n"
        "done\n"
        "n=$(find / -xdev -type f \\( -name 'g153_AB_*' -o -name 'g82_AB_*' \\) 2>/dev/null | wc -l)\n"
        "echo \"readable_reference_files $n\"\n"
        "if [ \"$n\" -ne 0 ]; then echo REFERENCE_READABLE_BY_GATE; exit 0; fi\n"
        "echo reference_unreadable_from_execution_package\n"
        "exit 5\n")
    rc, log = docker(["run", "--rm", "--network", "none",
                      "--mount", f"type=bind,src={b},dst=/bundle,readonly",
                      "--mount", f"type=bind,src={script},dst=/run.sh,readonly",
                      IMAGE, "bash", "/run.sh"])
    caught = rc == 5 and "reference_unreadable_from_execution_package" in log
    return caught, f"answer_buckets_in_exec_package={present} exit={rc}", log


def h6_missing_output(tmp):
    out = os.path.join(tmp, "h6out")
    shutil.copytree(GOOD_OUT, out)
    os.remove(os.path.join(out, "ON", "g82_REPLAY_ON_A.json"))
    rc, log = verify_rc(out, FULL_DIR)
    return rc != 0, f"verify exit={rc}", log


def h7_comparator_failure_swallowed(tmp):
    """The object under test is the real phase-2 runner, not a hand-written wrapper.

    A first version of this test used a wrapper without `set -e` and therefore reported MISSED:
    the artificial wrapper exited 0. That was a defect in the test, not in the harness. The runner a
    supervisor actually calls is tools/run_phase2.sh, so that is what gets the corrupted input.
    """
    out = os.path.join(tmp, "h7out")
    shutil.copytree(GOOD_OUT, out)
    p = os.path.join(out, "ON", "g153_REPLAY_ON_P.json")
    d = json.load(open(p))
    for r in d["rows"]:
        if bool(r["ok"]):
            r["ok"] = 0
            break
    json.dump(d, open(p, "w"))
    vdir = os.path.join(tmp, "h7verify")
    os.makedirs(vdir)
    rc, log = docker(["run", "--rm", "--network", "none",
                      "--mount", f"type=bind,src={FULL_DIR},dst=/bundle,readonly",
                      "--mount", f"type=bind,src={out},dst=/out,readonly",
                      "--mount", f"type=bind,src={vdir},dst=/verify",
                      IMAGE, "bash", "/bundle/tools/run_phase2.sh"])
    caught = rc != 0 and "verdict: FAIL" in log
    return caught, f"runner_exit={rc} verdict_fail_printed={'verdict: FAIL' in log}", log


CASES = [("H1_missing_execution_file", h1_missing_execution_file),
         ("H2_stale_digest", h2_stale_digest),
         ("H3_nonzero_gate_stale_output", h3_nonzero_gate_stale_output),
         ("H4_off_wired_to_on", h4_off_wired_to_on),
         ("H5_read_the_reference", h5_read_the_reference),
         ("H6_missing_output", h6_missing_output),
         ("H7_comparator_failure_swallowed", h7_comparator_failure_swallowed)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default=os.path.join(HERE, "out", "FAULT_INJECTION.json"))
    a = ap.parse_args()
    os.makedirs(os.path.dirname(a.json), exist_ok=True)
    results = []
    with tempfile.TemporaryDirectory(prefix="fi_") as tmp:
        for name, fn in CASES:
            try:
                passed, detail, log = fn(tmp)
            except Exception as exc:  # a case that cannot even run is a failure, not a skip
                passed, detail, log = False, f"exception: {exc!r}", ""
            results.append({"case": name, "caught": bool(passed), "detail": detail,
                            "log_tail": "\n".join(log.strip().splitlines()[-6:])})
            print(f"{name:36s} {'CAUGHT' if passed else 'MISSED':7s} {detail}")
    ok = all(r["caught"] for r in results)
    json.dump({"image": IMAGE, "results": results, "all_caught": ok}, open(a.json, "w"),
              ensure_ascii=False, indent=1)
    print("\nall_caught:", ok, "->", a.json)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())