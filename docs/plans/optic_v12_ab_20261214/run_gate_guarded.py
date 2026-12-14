#!/usr/bin/env python3
"""Run the 153/82 gates with the evaluation object pinned and proved.

Motivation (2026-12-14, twice in one day): a gate number is only worth what its target is worth.
Two ways this went wrong today -- an EYEKB_ACT_OPTIC left over in a shell made two "arms" identical,
and the standalone GATE153 entry point was mistaken for the harness the baseline was recorded with.
Both are caught by this wrapper and by nothing else.

What it does:
  1. probes, in a child process with the arm's exact environment, which core file was actually
     imported, its SHA-256, and which marker libraries were actually loaded (`_load_marker_dbs`);
  2. refuses to run if that identity does not match --expect-core-sha256 (when given);
  3. records every EYEKB_* variable in effect, because the switch state is part of the measurement;
  4. runs gate_run.py and re-checks the core digest afterwards (a mid-run swap is a failed run);
  5. writes one run record: identity, environment, timing, and the resulting gate numbers.

Usage:
  run_gate_guarded.py <tag> [--expect-core-sha256 H] [--archive DIR] [--outdir DIR]
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
MIRROR = "/mnt/D/EyeKB"
CORE = os.path.join(MIRROR, "mcp_server", "eyekb_core.py")
GATE_RUN = os.path.join(MIRROR, "plans/panel_ops_20261203/gate_run.py")

PROBE = r"""
import hashlib, json, sys
sys.path.insert(0, "%(core_dir)s")
import eyekb_core as kb
names = [n for n, _p, _d in kb._load_marker_dbs("all")]
paid = [(n, p) for n, p, _d in kb._load_marker_dbs("all")]
def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()
print(json.dumps({
    "module_file": kb.__file__,
    "module_sha256": sha(kb.__file__),
    "loaded_libraries": names,
    "loaded_library_files": {n: sha(p) for n, p in paid},
}, ensure_ascii=False))
"""


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def probe(env):
    code = PROBE % {"core_dir": os.path.join(MIRROR, "mcp_server")}
    r = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit("identity probe failed:\n" + r.stderr[-1500:])
    return json.loads(r.stdout.strip().splitlines()[-1])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tag")
    ap.add_argument("--expect-core-sha256", default=None)
    ap.add_argument("--outdir", default=os.path.join(HERE, "out"))
    ap.add_argument("--archive", default=os.path.join(MIRROR, "plans/core_fork_inventory_20261214/FROZEN_ARCHIVE"))
    a = ap.parse_args()
    os.makedirs(a.outdir, exist_ok=True)

    env = dict(os.environ)
    switches = {k: v for k, v in env.items() if k.startswith("EYEKB_")}
    before = sha256(CORE)

    ident = probe(env)
    if a.expect_core_sha256 and ident["module_sha256"] != a.expect_core_sha256:
        print(json.dumps({"status": "REFUSED", "reason": "core identity mismatch",
                          "expected": a.expect_core_sha256, "actual": ident["module_sha256"]}, indent=1))
        return 2
    print("core loaded :", ident["module_file"])
    print("core sha256 :", ident["module_sha256"])
    print("libraries   :", ident["loaded_libraries"])
    print("switches    :", switches or "(none)")

    t0 = time.time()
    r = subprocess.run([sys.executable, GATE_RUN, a.tag, "--outdir", a.outdir],
                       env=env, capture_output=True, text=True)
    elapsed = round(time.time() - t0, 1)
    after = sha256(CORE)
    if r.returncode or before != after:
        print(json.dumps({"status": "FAILED", "rc": r.returncode, "core_changed_mid_run": before != after,
                          "stderr": r.stderr[-1200:]}, indent=1))
        return 3

    gates = json.load(open(os.path.join(a.outdir, f"GATES_{a.tag}.json")))
    record = {
        "tag": a.tag,
        "created": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "evaluation_object": ident,
        "core_sha256_before": before,
        "core_sha256_after": after,
        "core_unchanged_during_run": before == after,
        "expected_core_sha256": a.expect_core_sha256,
        "identity_gate": "PASS" if (not a.expect_core_sha256 or ident["module_sha256"] == a.expect_core_sha256) else "FAIL",
        "switches_in_effect": switches,
        "python": sys.version.split()[0],
        "elapsed_seconds": elapsed,
        "gates": {arm: {"153": f'{v["g153"]["correct"]}/{v["g153"]["total"]}',
                        "82": f'{v["g82"]["correct"]}/{v["g82"]["total"]}'}
                  for arm, v in gates["arms"].items()},
        "raw": os.path.join(a.outdir, f"GATES_{a.tag}.json"),
    }
    outp = os.path.join(a.outdir, f"RUNRECORD_{a.tag}.json")
    json.dump(record, open(outp, "w"), ensure_ascii=False, indent=1)

    if os.path.isdir(a.archive):
        os.makedirs(os.path.join(a.archive, "runrecords"), exist_ok=True)
        json.dump(record, open(os.path.join(a.archive, "runrecords", f"RUNRECORD_{a.tag}.json"), "w"),
                  ensure_ascii=False, indent=1)

    print(f"[{a.tag}] arm P 153 {record['gates']['P']['153']}  82 {record['gates']['P']['82']}"
          f"  |  arm A 153 {record['gates']['A']['153']}  82 {record['gates']['A']['82']}  ({elapsed}s)")
    print("identity gate:", record["identity_gate"], "->", outp)
    return 0


if __name__ == "__main__":
    sys.exit(main())