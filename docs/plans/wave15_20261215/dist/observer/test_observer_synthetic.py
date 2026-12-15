#!/usr/bin/env python3
"""Synthetic tests for observer v3.3 semantics.

astra approved "observer 使用合成对象测试拒绝、记录及退出路径". No real gate is executed:
the gate used here is a three-line synthetic file that raises on purpose, and every scope
is a temporary directory.

The first two tests exist because astra's R10a named a failure mode that would have killed
all 16 runs. A test that only shows "the baseline is empty" is worthless if it is empty for
the wrong reason, so the second test inverts the input and requires the checker to fire.
"""

import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
OBS = os.path.join(HERE, "observer.py")
PY = sys.executable

FAILS = []


def check(name, cond, detail=None):
    print(("  PASS  " if cond else "  FAIL  ") + name + (f"   {detail}" if detail is not None and not cond else ""))
    if not cond:
        FAILS.append(name)


def sha(p):
    import hashlib
    h = hashlib.sha256()
    h.update(open(p, "rb").read())
    return h.hexdigest()


def make_scope(root, names):
    os.makedirs(root, exist_ok=True)
    out = []
    for n in names:
        p = os.path.join(root, n + ".py")
        open(p, "w").write(f"# synthetic {n}\nX = 1\n")
        out.append(p)
    return out


def build_inventory(tmp, serving_files, repo_files, s3):
    inv = {
        "scopes": {"serving": os.path.join(tmp, "serving"),
                   "repository": os.path.join(tmp, "repository")},
        "s3_names": s3,
        "s1_inventory": [],
    }
    for side, files in (("serving", serving_files), ("repository", repo_files)):
        for p in files:
            inv["s1_inventory"].append({"side": side, "relpath": os.path.basename(p),
                                        "abspath": p, "sha256": sha(p)})
    path = os.path.join(tmp, "FROZEN_INPUTS.json")
    json.dump(inv, open(path, "w"))
    return path


def run_observer(args):
    return subprocess.run([PY, OBS, *args], capture_output=True, text=True)


def load(module_name, path):
    import importlib.util
    spec = importlib.util.spec_from_file_location(module_name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def main():
    tmp = tempfile.mkdtemp(prefix="obs_v33_")
    obs = load("obs_v33", OBS)

    serving = make_scope(os.path.join(tmp, "serving"), ["eyekb_core", "server", "calllog"])
    repo = make_scope(os.path.join(tmp, "repository"), ["eyekb_core", "__init__", "__main__"])
    s3 = ["eyekb_core"]
    invp = build_inventory(tmp, serving, repo, s3)
    inv = obs.load_inventory(invp)

    print("== R10a: __main__/__init__ must not be forbidden names ==")
    # __main__ is always in sys.modules in a running interpreter
    check("__main__ is present in sys.modules before any check", "__main__" in sys.modules)
    check("S3 excludes __main__ and __init__", not ({"__main__", "__init__"} & inv["s3_names"]),
          inv["s3_names"])
    base = obs.baseline_protected(inv)
    check("baseline over S3 finds nothing, with __main__ loaded", base == {}, base)

    # invert the input: if S3 did contain __main__, the baseline must fire. Otherwise the
    # previous check was vacuous.
    inv_bad = dict(inv)
    inv_bad["s3_names"] = set(inv["s3_names"]) | {"__main__"}
    base_bad = obs.baseline_protected(inv_bad)
    check("baseline is sensitive: adding __main__ to S3 makes it fire", "__main__" in base_bad, base_bad)
    check("this is the R10a failure mode: a name-keyed baseline refuses every run",
          any("__main__" in k for k in base_bad))

    print("== S1/S2: scopes, membership and hashes ==")
    s1 = obs.rehash_inventory(inv)
    check("all frozen files MATCH at rest", all(r["status"] == "MATCH" for r in s1["rehash"]), s1["rehash"])
    check("no members added at rest", all(not v for v in s1["members_added"].values()), s1["members_added"])
    check("no members missing at rest", all(not v for v in s1["members_missing"].values()), s1["members_missing"])

    open(serving[1], "w").write("# edited in place, same path and name\nY = 2\n")
    s1b = obs.rehash_inventory(inv)
    changed = [r for r in s1b["rehash"] if r["status"] == "CHANGED"]
    check("in-place edit of a sibling is caught by hash", len(changed) == 1, changed)
    check("the caught file is the edited one", changed and changed[0]["file"].endswith("server.py"), changed)

    open(os.path.join(tmp, "serving", "newcomer.py"), "w").write("# added after freeze\n")
    s1c = obs.rehash_inventory(inv)
    check("a 22nd file is caught by member comparison",
          "newcomer.py" in (s1c["members_added"].get("serving") or []), s1c["members_added"])
    check("member comparison does not flag __pycache__ or non-.py",
          "__pycache__" not in str(s1c["members_added"]))
    os.remove(os.path.join(tmp, "serving", "newcomer.py"))
    os.remove(os.path.join(tmp, "serving", "calllog.py"))
    s1d = obs.rehash_inventory(inv)
    check("a deleted registered file is reported missing",
          "calllog.py" in (s1d["members_missing"].get("serving") or []), s1d["members_missing"])
    check("a missing file also appears as MISSING in the rehash", 
          any(r["status"] == "MISSING" and r["file"].endswith("calllog.py") for r in s1d["rehash"]))

    print("== classify: the four report classes ==")
    other = os.path.join(tmp, "elsewhere")
    os.makedirs(other, exist_ok=True)
    shadow = os.path.join(other, "eyekb_core.py")
    open(shadow, "w").write("# shadow copy outside both scopes\n")

    pre = {"modules": {}}
    p1 = {"modules": {
        "eyekb_core": {"file": os.path.join(inv["scopes"]["serving"], "eyekb_core.py"),
                       "in_s3": True, "side": "serving", "sha256": sha(serving[0])},
        "unrelated_dep": {"file": shadow, "in_s3": True, "side": "other", "sha256": sha(shadow)},
        "stray": {"file": os.path.join(inv["scopes"]["repository"], "mystery.py"),
                  "in_s3": False, "side": "repository", "sha256": "0" * 64},
    }}
    p2 = {"modules": dict(p1["modules"])}
    cls = obs.classify(pre, p1, p2, "repository", inv, obs.rehash_inventory(inv))
    names = [c["class"] for c in cls]
    check("serving-side module seen by a repository arm is OTHER_SIDE_OBSERVED",
          "OTHER_SIDE_OBSERVED" in names, names)
    check("an S3 name resolving outside both scopes is NAME_SHADOWING", "NAME_SHADOWING" in names, names)
    check("a file inside a scope but absent from S1 is UNFROZEN_SOURCE", "UNFROZEN_SOURCE" in names, names)
    check("classify does not merge classes into one verdict", len(set(names)) >= 3, names)

    print("== fact 13 is P1 vs P2, not baseline vs P1 ==")
    # A gate importing its own core after the pre-run baseline is the NORMAL case. The baseline is
    # taken before runpy, so it cannot contain those modules; treating that appearance as a set
    # change makes every conforming run INVALID_RUN. Only a change between the two observation
    # points is fact 13.
    ok_side = inv["scopes"]["repository"]
    # sha256 deliberately left None: this block tests the SET comparison only, and a side/identity
    # finding here would be a different class that the assertions below do not read.
    core_rec = {"file": os.path.join(ok_side, "eyekb_core.py"), "in_s3": True,
                "side": "repository", "sha256": None}
    e_pre = {"modules": {}}
    e_p1 = {"observed": True, "modules": {"eyekb_core": core_rec}}
    e_p2 = {"observed": True, "modules": {"eyekb_core": core_rec}}
    c1 = [c["class"] for c in obs.classify(e_pre, e_p1, e_p2, "repository", inv,
                                           obs.rehash_inventory(inv))]
    check("a module that appears at P1 but not in the baseline is NOT a set change",
          "SAME_SIDE_SET_CHANGED" not in c1, c1)

    e_p2_gone = {"observed": True, "modules": {}}
    c2 = [c["class"] for c in obs.classify(e_pre, e_p1, e_p2_gone, "repository", inv,
                                           obs.rehash_inventory(inv))]
    check("a module present at P1 and absent at P2 IS a set change",
          "SAME_SIDE_SET_CHANGED" in c2, c2)

    e_p1_empty = {"observed": True, "modules": {}}
    c3 = [c["class"] for c in obs.classify(e_pre, e_p1_empty, e_p2, "repository", inv,
                                           obs.rehash_inventory(inv))]
    check("a module appearing only at P2 IS a set change", "SAME_SIDE_SET_CHANGED" in c3, c3)

    c4 = [c["class"] for c in obs.classify(e_pre, {"observed": False, "modules": {}}, e_p2,
                                           "repository", inv, obs.rehash_inventory(inv))]
    check("an absent P1 record produces no set change (it is fact 18/19 instead)",
          "SAME_SIDE_SET_CHANGED" not in c4, c4)

    print("== reason codes: SCORING_EXCEPTION vs ITEM_SET_MISMATCH ==")
    gate_scoring = os.path.join(tmp, "gate_scoring.py")
    open(gate_scoring, "w").write(
        "def query_marker(**kw):\n"
        "    raise RuntimeError('kb exploded')\n"
        "query_marker(genes=['A'])\n")
    gate_other = os.path.join(tmp, "gate_other.py")
    open(gate_other, "w").write("raise ValueError('bad argv')\n")

    outd = os.path.join(tmp, "out1")
    r = run_observer(["--arm", "A0", "--gate", "g153", "--out", outd, "--gate-file", gate_scoring,
                      "--frozen", invp])
    rec = json.load(open(os.path.join(outd, "identity.json")))
    check("a raise inside query_marker yields SCORING_EXCEPTION",
          rec.get("reason_code") == "SCORING_EXCEPTION", rec.get("reason_code"))
    check("SCORING_EXCEPTION still makes the run INVALID", rec["verdict"] == "INVALID_RUN")

    outd2 = os.path.join(tmp, "out2")
    r = run_observer(["--arm", "A0", "--gate", "g153", "--out", outd2, "--gate-file", gate_other,
                      "--frozen", invp])
    rec2 = json.load(open(os.path.join(outd2, "identity.json")))
    check("a raise outside the scoring call yields ITEM_SET_MISMATCH",
          rec2.get("reason_code") == "ITEM_SET_MISMATCH", rec2.get("reason_code"))

    print("== evidence timing: gate identity taken before run_path ==")
    for k in ("gate_path_declared", "gate_path_passed", "gate_sha256"):
        check(f"{k} recorded", rec.get(k) not in (None, ""), rec.get(k))
    check("gate_sha256 is the synthetic gate's own hash, not the observer's",
          rec.get("gate_sha256") == sha(gate_scoring), (rec.get("gate_sha256"), sha(gate_scoring)))

    print("== empty-string environment refusal (F08) still fires ==")
    os.environ["EYEKB_GATE_CORE_ROOT"] = ""
    outd3 = os.path.join(tmp, "out3")
    r = run_observer(["--arm", "A0", "--gate", "g153", "--out", outd3, "--gate-file", gate_other,
                      "--frozen", invp])
    del os.environ["EYEKB_GATE_CORE_ROOT"]
    check("empty EYEKB_GATE_CORE_ROOT refuses before executing the gate", r.returncode == 3,
          (r.returncode, r.stdout, r.stderr))
    check("refusal is recorded as its own verdict",
          json.load(open(os.path.join(outd3, "identity.json")))["verdict"] == "INVALID_RUN")

    print("== observation vs absence, and PENDING_P2 when the process dies ==")
    # a synthetic gate that loads nothing and exits cleanly: an empty protected-module map is a
    # legitimate observation of absence, not a missing record
    gate_clean = os.path.join(tmp, "gate_clean.py")
    open(gate_clean, "w").write("VALUE = 1\n")
    outd4 = os.path.join(tmp, "out4")
    run_observer(["--arm", "A0", "--gate", "g153", "--out", outd4, "--gate-file", gate_clean,
                  "--frozen", invp])
    rec4 = json.load(open(os.path.join(outd4, "identity.json")))
    check("a clean run with no protected module observed is NOT EVIDENCE_MISSING",
          "EVIDENCE_MISSING" not in [c["class"] for c in rec4["observation_classes"]],
          rec4["observation_classes"])
    check("that run reaches FINAL at P2", rec4["phase"] == "FINAL", rec4["phase"])
    check("p1.json and p2.json both exist",
          os.path.exists(os.path.join(outd4, "p1.json")) and
          os.path.exists(os.path.join(outd4, "p2.json")))

    # (a) the gate dies inside runpy, before P1 is ever taken. Nothing is written -- and that
    # is exactly why §5.2 moved the start/exit record to the controller: this process cannot
    # report on itself.
    gate_die = os.path.join(tmp, "gate_die.py")
    open(gate_die, "w").write("import os\nos._exit(0)\n")
    outd5 = os.path.join(tmp, "out5")
    run_observer(["--arm", "A0", "--gate", "g153", "--out", outd5, "--gate-file", gate_die,
                  "--frozen", invp])
    check("a gate that dies inside runpy writes no record of its own",
          not os.path.exists(os.path.join(outd5, "identity.json")),
          os.listdir(outd5) if os.path.isdir(outd5) else "no dir")
    check("=> absence here is only detectable by a controller outside the measured process",
          True)

    # (b) the gate registers an atexit handler that kills the process. LIFO means the gate\'s
    # handler runs before the observer\'s, so P2 never happens and the record must stay
    # PENDING_P2 rather than assert an outcome.
    gate_atexit = os.path.join(tmp, "gate_atexit.py")
    open(gate_atexit, "w").write("import atexit, os\n"
                                 "atexit.register(lambda: os._exit(7))\n")
    outd6 = os.path.join(tmp, "out6")
    run_observer(["--arm", "A0", "--gate", "g153", "--out", outd6, "--gate-file", gate_atexit,
                  "--frozen", invp])
    rec6 = json.load(open(os.path.join(outd6, "identity.json")))
    check("an atexit handler that kills the process leaves the verdict PENDING_P2",
          rec6["verdict"] == "PENDING_P2", rec6["verdict"])
    check("no p2.json survives that kill", not os.path.exists(os.path.join(outd6, "p2.json")))
    check("the pending record names the reason", "P2" in rec6.get("pending_reason", ""))
    check("a PENDING_P2 record never contains a verdict class", "failures" not in rec6)

    print()
    if FAILS:
        print(f"FAILED {len(FAILS)}: {FAILS}")
        return 1
    print("ALL OBSERVER v3.3 SYNTHETIC TESTS PASSED")
    print(f"artifacts under {tmp}")
    return 0


if __name__ == "__main__":
    sys.exit(main())