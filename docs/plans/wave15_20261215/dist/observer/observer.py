#!/usr/bin/env python3
"""Observation harness for Wave 1.5-A qualification runs.

Implements PREREG_WAVE15A_v3_1.md §6. Runs ONE gate in THIS process so that sys.modules is
observable, writes the pre-run baseline before the gate starts, registers the P2 handler before
the gate runs (so atexit LIFO puts it after the gate's own cleanup), takes P1 when runpy returns,
and writes an identity record.

    python3 observer.py --arm A0 --gate g153 --out <dir> --gate-file <path> [--core-root P] \
        -- <gate args...>

Exit codes: 0 observation record written; 3 pre-run refusal (F08/F05 before scoring);
            4 both observation points missing (F05); 5 gate itself exited non-zero (F10).

The observer must not import any protected module. It imports only stdlib plus json/hashlib/runpy.
"""
import argparse
import atexit
import hashlib
import json
import os
import runpy
import sys
import traceback

PROTECTED_NAMES = {"eyekb_core", "eyekb_states", "eyekb_tree_matrix", "tree_matrix_helper"}
SERVING = "/mnt/D/EyeKB/mcp_server"
REPO = "/home/ubuntu/EYEKB_REPO/mcp_server"

PRE, P1, P2 = {}, {}, {}


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def scan_modules():
    """name -> resolved file for every protected module currently in sys.modules."""
    out = {}
    for name, mod in list(sys.modules.items()):
        if name.split(".")[0] not in PROTECTED_NAMES:
            continue
        f = getattr(mod, "__file__", None)
        if not f:
            continue
        real = os.path.realpath(f)
        out[name] = {"file": real, "sha256": sha(f) if os.path.exists(f) else None}
    return out


def side_of(path):
    if path.startswith(os.path.realpath(SERVING)) or path.startswith(SERVING):
        return "serving"
    if path.startswith(os.path.realpath(REPO)) or path.startswith(REPO):
        return "repo"
    return "other"


def classify(pre, p1, p2, target_side):
    """Report classes per prereg §6.3; never merge same-side movement into mixed loading."""
    classes = []
    for label, snap in (("P1", p1), ("P2", p2)):
        if not snap.get("modules"):
            classes.append({"class": "EVIDENCE_MISSING", "at": label})
    seen = {}
    for label, snap in (("P1", p1), ("P2", p2)):
        for name, rec in (snap.get("modules") or {}).items():
            s = side_of(rec["file"])
            seen.setdefault(name, []).append((label, s, rec["sha256"]))
            if s not in (target_side,):
                classes.append({"class": "OTHER_SIDE_OBSERVED", "at": label,
                                "module": name, "file": rec["file"], "side": s})
    for name, records in seen.items():
        shas = {r[2] for r in records}
        if len(shas) > 1:
            classes.append({"class": "IDENTITY_REPLACED", "module": name,
                            "observed": [{"at": r[0], "sha256": r[2]} for r in records]})
    base = set((pre.get("modules") or {}))
    for label, snap in (("P1", p1), ("P2", p2)):
        now = set((snap.get("modules") or {}))
        for name in sorted(now - base):
            if not any(c.get("module") == name and c["class"] != "SAME_SIDE_SET_CHANGED"
                       for c in classes):
                classes.append({"class": "SAME_SIDE_SET_CHANGED", "at": label, "module": name,
                                "note": "same-side appearance; fails under the conservative rule, "
                                        "is not evidence of mixed loading"})
    return classes


def write(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def main(argv):
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("--arm", required=True)
    ap.add_argument("--gate", required=True, choices=["g153", "g82"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--gate-file", required=True)
    ap.add_argument("--core-root", default=None)
    ap.add_argument("--qualification-id", default="WAVE15A")
    ap.add_argument("--run-id", default=None)
    ap.add_argument("--inputs", nargs="*", default=[])
    known, rest = ap.parse_known_args(argv[1:])
    if rest and rest[0] == "--":
        rest = rest[1:]

    os.makedirs(known.out, exist_ok=True)
    run_id = known.run_id or f"{known.qualification_id}_{known.arm}_{known.gate}_{os.getpid()}"
    record = {"qualification_id": known.qualification_id, "run_id": run_id,
              "arm": known.arm, "gate": known.gate,
              "gate_file": os.path.abspath(known.gate_file),
              "gate_file_sha256": sha(known.gate_file),
              "core_root_passed": known.core_root,
              "target_side": "serving" if known.core_root in (None, SERVING) else
                             ("repo" if known.core_root == REPO else "other"),
              "gate_argv": rest}

    # ---- pre-run refusals (F08) -------------------------------------------------
    refusals = []
    root_env = os.environ.get("EYEKB_GATE_CORE_ROOT")
    if root_env is not None and root_env == "":
        refusals.append("EYEKB_GATE_CORE_ROOT is set to empty string (F08): "
                        "sys.path.insert(0,'') would put cwd first in the search path")
    if root_env is not None and known.core_root is None:
        refusals.append("EYEKB_GATE_CORE_ROOT is set in the environment but this arm passes none")
    for name in PROTECTED_NAMES:
        if os.path.exists(os.path.join(os.getcwd(), name + ".py")):
            refusals.append(f"cwd contains {name}.py - cwd shadowing (F08)")
    if refusals:
        record["refusals"] = refusals
        record["verdict"] = "INVALID_RUN"
        write(os.path.join(known.out, "identity.json"), record)
        for r in refusals:
            print(f"REFUSE {r}", file=sys.stderr)
        return 3

    # ---- pre-run baseline (F05 if a protected module is already loaded) ----------
    PRE.update({
        "when": "before runpy",
        "modules": scan_modules(),
        "sys_path": list(sys.path),
        "cwd": os.getcwd(),
        "environ_subset": {k: v for k, v in os.environ.items()
                           if k in ("PYTHONPATH", "PYTHONHOME", "PYTHONHASHSEED",
                                    "PYTHONSTARTUP", "PYTHONNOUSERSITE", "EYEKB_GATE_CORE_ROOT")
                           or k.startswith("EYEKB_")},
        "interpreter": sys.executable,
        "version": sys.version,
    })
    write(os.path.join(known.out, "pre.json"), PRE)
    if PRE["modules"]:
        record["pre_run_protected_modules"] = PRE["modules"]
        record["verdict"] = "INVALID_RUN"
        record["failure"] = "F05 - a protected module was already loaded before the run; " \
                            "identity would not be attributable"
        write(os.path.join(known.out, "identity.json"), record)
        print("REFUSE F05: protected module present before runpy", file=sys.stderr)
        return 3

    # ---- input hashes (F08) ------------------------------------------------------
    before = {p: sha(p) for p in known.inputs if os.path.exists(p)}
    record["inputs_before"] = before

    # ---- P2 registered BEFORE the gate (atexit is LIFO -> runs after gate cleanup) -
    def p2():
        P2.update({"when": "atexit", "modules": scan_modules(), "cwd": os.getcwd(),
                   "sys_path": list(sys.path)})
        write(os.path.join(known.out, "p2.json"), P2)

    atexit.register(p2)

    # ---- run the gate ------------------------------------------------------------
    sys.argv = [known.gate_file] + rest
    exit_state = "returned"
    gate_exc = None
    try:
        runpy.run_path(known.gate_file, run_name="__main__")
    except SystemExit as e:
        exit_state = f"SystemExit({e.code})"
        if e.code not in (0, None):
            gate_exc = f"SystemExit({e.code})"
    except BaseException:
        exit_state = "exception"
        gate_exc = traceback.format_exc(limit=6)

    # ---- P1 ----------------------------------------------------------------------
    P1.update({"when": "runpy returned" if exit_state == "returned" else f"after {exit_state}",
               "modules": scan_modules(), "cwd": os.getcwd(), "sys_path": list(sys.path)})
    write(os.path.join(known.out, "p1.json"), P1)

    record["exit_state"] = exit_state
    if gate_exc:
        record["gate_error"] = gate_exc

    after = {p: sha(p) for p in known.inputs if os.path.exists(p)}
    record["inputs_after"] = after
    changed = [p for p in before if after.get(p) != before[p]]
    record["inputs_changed"] = changed

    # ---- classifications ---------------------------------------------------------
    if PRE["modules"] or not P1.get("modules"):
        pass
    record["observation_classes"] = classify(PRE, P1, P2, record["target_side"])

    failures = []
    cls = [c["class"] for c in record["observation_classes"]]
    if "OTHER_SIDE_OBSERVED" in cls:
        failures.append("F04 other-side module observed")
    if "IDENTITY_REPLACED" in cls:
        failures.append("F04 protected module identity replaced")
    if "SAME_SIDE_SET_CHANGED" in cls:
        failures.append("F04 same-side set changed (conservative rule)")
    if "EVIDENCE_MISSING" in cls or not P1.get("modules"):
        failures.append("F05 observation point produced no record")
    if changed:
        failures.append("F08 scoring input changed during the run: " + ", ".join(changed))
    if gate_exc:
        failures.append("F10 gate did not complete: " + str(gate_exc).strip().splitlines()[-1])
    record["failures"] = failures
    record["verdict"] = "INVALID_RUN" if failures else "VALID_RUN"
    write(os.path.join(known.out, "identity.json"), record)

    print(json.dumps({"run_id": run_id, "verdict": record["verdict"],
                      "exit_state": exit_state, "classes": sorted(set(cls)),
                      "failures": failures}, ensure_ascii=False))
    if failures and "F10" in " ".join(failures):
        return 5
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))