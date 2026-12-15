#!/usr/bin/env python3
"""Wave 1.5-A observer, v3.3 semantics.

Implements the three-set protection model of preregistration §5.1:

  S1  on-disk protected inventory — every Python source file present in either registered
      directory scope at freeze time, with SHA-256. Verified by re-hash at P1/P2 and by a
      directory-member comparison. Drives F01.
  S2  runtime path protection scope — any module whose resolved path lies under either
      registered directory, whatever its name. Drives source/identity observation.
  S3  name-shadowing check set — a short registered list of names with target-import
      semantics. Drives F04 NAME_SHADOWING and the pre-run baseline.

v3.2 collapsed these into one set, which made the pre-run baseline key on inventory
basenames. That set contains __main__ and __init__, and runpy.run_path(run_name="__main__")
replaces sys.modules["__main__"] with the gate under test — so a name-keyed baseline would
refuse every run, or after P1 flag the gate itself. The model here cannot do that: the
baseline asserts on S3 only.

Every set is read from --frozen, never hardcoded, so a change of scope is a change of one
JSON file and not a change of this program.

Observation points are P1 (runpy.run_path returned) and P2 (observer's atexit handler, which
runs after the gate's later-registered handlers). The executed-file identity is captured
BEFORE the call, because run_path restores sys.argv[0] on return and a P1 read could hash the
observer instead of the gate.
"""

import argparse
import atexit
import hashlib
import json
import os
import runpy
import sys
import traceback

SERVING_DEFAULT = "/mnt/D/EyeKB/mcp_server"
REPO_DEFAULT = "/home/ubuntu/EYEKB_REPO/mcp_server"

# v3.2 behaviour kept as a fallback ONLY for synthetic testing without a frozen file.
# §6.2 forbids the pre-run baseline from using S1 basenames; a real run always passes --frozen.
S3_FALLBACK = {"eyekb_core", "eyekb_states", "eyekb_tree_matrix", "tree_matrix_helper"}

PRE, P1, P2 = {}, {}, {}


# ------------------------------------------------------------------ inventory

def load_inventory(path):
    """Read the frozen inventory. Every scope decision comes from this object."""
    inv = json.load(open(path, encoding="utf-8"))
    scopes = inv.get("scopes") or {"serving": SERVING_DEFAULT, "repository": REPO_DEFAULT}
    scopes = {k: os.path.realpath(v) for k, v in scopes.items()}
    s3 = set(inv.get("s3_names") or S3_FALLBACK)
    entries = inv.get("s1_inventory") or []
    by_realpath = {}
    for e in entries:
        rp = os.path.realpath(e["abspath"])
        by_realpath[rp] = {"side": e.get("side"), "relpath": e.get("relpath"), "sha256": e.get("sha256")}
    members = {side: set() for side in scopes}
    for rp, e in by_realpath.items():
        for side, root in scopes.items():
            if os.path.dirname(rp) == root:
                members[side].add(os.path.basename(rp))
    return {"scopes": scopes, "s3_names": s3, "by_realpath": by_realpath,
            "declared_members": members, "n_inventory": len(entries)}


# ------------------------------------------------------------------ helpers

def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def scope_of(path, scopes):
    """Which registered scope a resolved path lies in, or 'other'."""
    real = os.path.realpath(path)
    for side, root in scopes.items():
        if os.path.dirname(real) == root or real.startswith(root + os.sep):
            return side
    return "other"


def scan_modules(inv):
    """S2 ∪ S3: every module resolving under a scope, plus every S3 name wherever it resolves."""
    out = {}
    for name, mod in list(sys.modules.items()):
        f = getattr(mod, "__file__", None)
        top = name.split(".")[0]
        rec = {"file": os.path.realpath(f) if f else None,
               "in_s3": top in inv["s3_names"],
               "side": scope_of(f, inv["scopes"]) if f else "other",
               "sha256": (sha(f) if f and os.path.exists(f) else None)}
        if not (rec["in_s3"] or rec["side"] != "other"):
            continue
        out[name] = rec
    return out


def baseline_protected(inv):
    """S3 only. §6.2: the pre-run baseline must not use S1 basenames or S1 membership."""
    hit = {}
    for name, mod in list(sys.modules.items()):
        if name.split(".")[0] not in inv["s3_names"]:
            continue
        f = getattr(mod, "__file__", None)
        hit[name] = {"file": os.path.realpath(f) if f else None}
    return hit


def rehash_inventory(inv):
    """S1: recompute every frozen hash, and compare directory members of the registered type."""
    rows = []
    for rp, e in sorted(inv["by_realpath"].items()):
        if not os.path.exists(rp):
            rows.append({"file": rp, "side": e.get("side"), "status": "MISSING",
                         "frozen": e.get("sha256")})
            continue
        now = sha(rp)
        rows.append({"file": rp, "side": e.get("side"),
                     "status": "MATCH" if now == e.get("sha256") else "CHANGED",
                     "frozen": e.get("sha256"), "now": now})

    added, missing = {}, {}
    for side, root in inv["scopes"].items():
        try:
            present = {f for f in os.listdir(root)
                       if f.endswith(".py") and os.path.isfile(os.path.join(root, f))}
        except OSError as exc:
            added[side] = {"error": str(exc)}
            continue
        declared = inv["declared_members"].get(side) or set()
        if declared:
            added[side] = sorted(present - declared)
            missing[side] = sorted(declared - present)
    return {"rehash": rows, "members_added": added, "members_missing": missing}


# ------------------------------------------------------------------ classification

def classify(pre, p1, p2, target_side, inv, s1):
    """Report classes of §6.3. Never merges same-side movement into mixed loading."""
    classes = []
    for label, snap in (("P1", p1), ("P2", p2)):
        # "no protected module observed" and "no observation record" are different facts.
        # Only the second is F11. An empty module map from a snapshot that was actually
        # taken is a legitimate observation of absence.
        if not snap.get("observed"):
            classes.append({"class": "EVIDENCE_MISSING", "at": label})

    seen = {}
    for label, snap in (("P1", p1), ("P2", p2)):
        for name, rec in (snap.get("modules") or {}).items():
            seen.setdefault(name, []).append((label, rec))
            if rec["side"] in ("serving", "repository") and rec["side"] != target_side:
                classes.append({"class": "OTHER_SIDE_OBSERVED", "at": label, "module": name,
                                "file": rec["file"], "side": rec["side"]})
            elif rec["side"] == "other" and rec["in_s3"]:
                classes.append({"class": "NAME_SHADOWING", "at": label, "module": name,
                                "file": rec["file"]})
            if rec["side"] in ("serving", "repository"):
                entry = inv["by_realpath"].get(rec["file"])
                if entry is None:
                    classes.append({"class": "UNFROZEN_SOURCE", "at": label, "module": name,
                                    "file": rec["file"],
                                    "note": "resolves inside a registered scope but is not in S1"})
                elif rec["sha256"] and entry.get("sha256") and rec["sha256"] != entry["sha256"]:
                    classes.append({"class": "INVENTORY_FILE_CHANGED", "at": label, "module": name,
                                    "file": rec["file"], "frozen": entry["sha256"],
                                    "now": rec["sha256"]})

    for name, records in seen.items():
        shas = {r["sha256"] for _, r in records if r["sha256"]}
        if len(shas) > 1:
            classes.append({"class": "IDENTITY_REPLACED", "module": name,
                            "observed": [{"at": a, "sha256": r["sha256"]} for a, r in records]})

    # Fact 13 is defined over **P1↔P2**, not over the pre-run baseline. The pre-run baseline is taken
    # before runpy and therefore cannot contain the gate's own core imports: comparing against it
    # makes every conforming run report a same-side appearance and fail. The comparison below is the
    # one the registered fact describes -- the set as observed at P1 against the set as observed at P2.
    # A point whose record is absent has no prerequisite for this check; its absence is fact 18/19 and
    # is not converted into a set change here.
    if p1.get("observed") and p2.get("observed"):
        set1 = set(p1.get("modules") or {})
        set2 = set(p2.get("modules") or {})
        for name in sorted(set1 ^ set2):
            if any(c.get("module") == name for c in classes):
                continue
            classes.append({"class": "SAME_SIDE_SET_CHANGED", "at": "P1->P2", "module": name,
                            "present_at": "P1" if name in set1 else "P2",
                            "note": "same-side set changed between P1 and P2; fails under the "
                                    "conservative rule, is not evidence of mixed loading"})

    for row in s1["rehash"]:
        if row["status"] != "MATCH":
            classes.append({"class": "INVENTORY_FILE_CHANGED", "scope": "S1", "file": row["file"],
                            "status": row["status"], "frozen": row.get("frozen"),
                            "now": row.get("now")})
    for side, extra in (s1["members_added"] or {}).items():
        if isinstance(extra, dict):
            classes.append({"class": "SCOPE_UNREADABLE", "side": side, "detail": extra})
        elif extra:
            classes.append({"class": "UNFROZEN_SOURCE", "scope": "S1-member", "side": side,
                            "files": extra,
                            "note": "Python source present in the scope but absent from S1"})
    for side, gone in (s1["members_missing"] or {}).items():
        if gone:
            classes.append({"class": "INVENTORY_FILE_CHANGED", "scope": "S1-member", "side": side,
                            "files": gone, "status": "MISSING"})
    return classes


# ------------------------------------------------------------------ io

def write(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w") as fh:
        json.dump(obj, fh, indent=1, ensure_ascii=False)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)


# ------------------------------------------------------------------ main

def main(argv):
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("--arm", required=True)
    ap.add_argument("--gate", required=True, choices=["g153", "g82"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--gate-file", required=True)
    ap.add_argument("--frozen", default=None)
    ap.add_argument("--core-root", default=None)
    ap.add_argument("--qualification-id", default="WAVE15A")
    ap.add_argument("--run-id", default=None)
    ap.add_argument("--inputs", nargs="*", default=[])
    known, rest = ap.parse_known_args(argv[1:])
    if rest and rest[0] == "--":
        rest = rest[1:]

    inv = load_inventory(known.frozen) if known.frozen else {
        "scopes": {"serving": os.path.realpath(SERVING_DEFAULT),
                   "repository": os.path.realpath(REPO_DEFAULT)},
        "s3_names": set(S3_FALLBACK), "by_realpath": {},
        "declared_members": {"serving": set(), "repository": set()}, "n_inventory": 0}

    os.makedirs(known.out, exist_ok=True)
    run_id = known.run_id or f"{known.qualification_id}_{known.arm}_{known.gate}_{os.getpid()}"

    # gate identity, captured BEFORE run_path ever sees it (§6.4.1)
    gate_passed = os.path.abspath(known.gate_file)
    record = {"qualification_id": known.qualification_id, "run_id": run_id,
              "arm": known.arm, "gate": known.gate,
              "gate_path_declared": gate_passed,
              "gate_path_passed": gate_passed,
              "gate_sha256": sha(gate_passed) if os.path.exists(gate_passed) else None,
              "core_root_passed": known.core_root,
              "target_side": ("serving" if known.core_root in (None, inv["scopes"]["serving"])
                              else ("repository" if known.core_root == inv["scopes"]["repository"]
                                    else "other")),
              "inventory_source": known.frozen, "n_inventory": inv["n_inventory"],
              "s3_names": sorted(inv["s3_names"]),
              "gate_argv": rest}

    # ---- pre-run refusals (F08) -------------------------------------------------
    refusals = []
    root_env = os.environ.get("EYEKB_GATE_CORE_ROOT")
    if root_env is not None and root_env == "":
        refusals.append("EYEKB_GATE_CORE_ROOT is set to empty string (F08): "
                        "sys.path.insert(0,'') would put cwd first in the search path")
    if root_env is not None and known.core_root is None:
        refusals.append("EYEKB_GATE_CORE_ROOT is set in the environment but this arm passes none")
    for name in sorted(inv["s3_names"]):
        if os.path.exists(os.path.join(os.getcwd(), name + ".py")):
            refusals.append(f"cwd contains {name}.py - cwd shadowing (F08)")
    if refusals:
        record["refusals"] = refusals
        record["verdict"] = "INVALID_RUN"
        write(os.path.join(known.out, "identity.json"), record)
        for r in refusals:
            print(f"REFUSE {r}", file=sys.stderr)
        return 3

    # ---- pre-run baseline: S3 ONLY (§6.2) ---------------------------------------
    PRE.update({"when": "before runpy", "observed": True,
                "baseline_scope": "S3 only - S1 basenames are deliberately not used here",
                "s3_modules_present": baseline_protected(inv),
                "modules": scan_modules(inv),
                "sys_path": list(sys.path), "cwd": os.getcwd(),
                "environ_subset": {k: v for k, v in os.environ.items()
                                   if k in ("PYTHONPATH", "PYTHONHOME", "PYTHONHASHSEED",
                                            "PYTHONSTARTUP", "PYTHONNOUSERSITE",
                                            "EYEKB_GATE_CORE_ROOT")
                                   or k.startswith("EYEKB_")},
                "interpreter": sys.executable, "version": sys.version})
    write(os.path.join(known.out, "pre.json"), PRE)
    if PRE["s3_modules_present"]:
        record["pre_run_protected_modules"] = PRE["s3_modules_present"]
        record["verdict"] = "INVALID_RUN"
        record["failure"] = ("F05 - an S3 module was already loaded before the run; "
                             "identity would not be attributable")
        write(os.path.join(known.out, "identity.json"), record)
        print("REFUSE F05: S3 module present before runpy", file=sys.stderr)
        return 3

    # ---- S1 integrity at run start ----------------------------------------------
    s1_before = rehash_inventory(inv)
    write(os.path.join(known.out, "s1_before.json"), s1_before)

    before = {p: sha(p) for p in known.inputs if os.path.exists(p)}
    record["inputs_before"] = before

    # ---- P2 must be registered BEFORE the gate (§6.1) ---------------------------
    # atexit is LIFO, so registering now means the gate's own handlers (registered later,
    # inside run_path) run first and P2 runs after them. Registering after run_path would
    # invert that order -- the observer would snapshot before the gate's cleanup and call it
    # "P2". Finalisation happens in the same handler, after the P2 snapshot is on disk.
    exit_state = "not_started"
    gate_exc = None

    def finalize():
        """Runs at P2, after the P2 snapshot is on disk. The only place a final verdict exists."""
        s1_after = rehash_inventory(inv)
        write(os.path.join(known.out, "s1_after.json"), s1_after)

        after = {p: sha(p) for p in known.inputs if os.path.exists(p)}
        record["inputs_after"] = after
        changed = [p for p in before if after.get(p) != before[p]]
        record["inputs_changed"] = changed
        record["s1_integrity"] = {
            "changed_or_missing": [r for r in s1_after["rehash"] if r["status"] != "MATCH"],
            "members_added": s1_after["members_added"],
            "members_missing": s1_after["members_missing"],
        }
        record["observation_classes"] = classify(PRE, P1, P2, record["target_side"], inv, s1_after)
        cls = [c["class"] for c in record["observation_classes"]]

        failures = []
        if "OTHER_SIDE_OBSERVED" in cls:
            failures.append("F04 OTHER_SIDE_OBSERVED")
        if "NAME_SHADOWING" in cls:
            failures.append("F04 NAME_SHADOWING")
        if "IDENTITY_REPLACED" in cls:
            failures.append("F04 IDENTITY_REPLACED")
        if "SAME_SIDE_SET_CHANGED" in cls:
            failures.append("F04 SAME_SIDE_SET_CHANGED (conservative rule)")
        if "UNFROZEN_SOURCE" in cls:
            failures.append("F01 an un-frozen protected source exists")
        if "INVENTORY_FILE_CHANGED" in cls:
            failures.append("F01 protected source inventory integrity failure (on-disk)")
        if "SCOPE_UNREADABLE" in cls:
            failures.append("F05 a registered scope could not be enumerated")
        if "EVIDENCE_MISSING" in cls:
            failures.append("F11 observation point produced no record (OBSERVATION_MISSING)")
        if changed:
            failures.append("F08 scoring input changed during the run: " + ", ".join(changed))
        if gate_exc:
            # F10 carries a reason code so an infrastructure failure is not read as tampering
            # at the one place this design cannot prove order-independence (§9.4).
            if "query_marker" in str(gate_exc):
                record["reason_code"] = "SCORING_EXCEPTION"
                failures.append("F10 the gate aborted inside the scoring call (SCORING_EXCEPTION)")
            else:
                record["reason_code"] = "ITEM_SET_MISMATCH"
                failures.append("F10 the gate aborted outside the scoring call")

        record["failures"] = failures
        record["phase"] = "FINAL"
        record["verdict"] = "INVALID_RUN" if failures else "VALID_RUN"
        write(os.path.join(known.out, "identity.json"), record)
        print(json.dumps({"run_id": run_id, "verdict": record["verdict"],
                          "exit_state": exit_state, "classes": sorted(set(cls)),
                          "reason_code": record.get("reason_code"),
                          "failures": failures}, ensure_ascii=False))

    def p2_and_finalize():
        P2.update({"when": "atexit", "observed": True, "modules": scan_modules(inv),
                   "cwd": os.getcwd(), "sys_path": list(sys.path)})
        write(os.path.join(known.out, "p2.json"), P2)
        finalize()

    atexit.register(p2_and_finalize)

    # ---- run the gate -----------------------------------------------------------
    sys.argv = [gate_passed] + rest
    try:
        runpy.run_path(gate_passed, run_name="__main__")
    except SystemExit as e:
        exit_state = f"SystemExit({e.code})"
        if e.code not in (0, None):
            gate_exc = f"SystemExit({e.code})"
    except BaseException:
        exit_state = "exception"
        gate_exc = traceback.format_exc(limit=8)
    if exit_state == "not_started":
        exit_state = "returned"

    # ---- P1 ---------------------------------------------------------------------
    P1.update({"when": "runpy returned" if exit_state == "returned" else f"after {exit_state}",
               "observed": True, "modules": scan_modules(inv), "cwd": os.getcwd(),
               "sys_path": list(sys.path)})
    write(os.path.join(known.out, "p1.json"), P1)

    record["exit_state"] = exit_state
    if gate_exc:
        record["gate_error"] = gate_exc
    record["inputs_after_p1"] = {p: sha(p) for p in known.inputs if os.path.exists(p)}

    # P2 has not happened yet. A verdict computed here would either invent P2 or declare it
    # missing, so the record states what is true: P1 observed, finalisation pending. A process
    # that dies before exit leaves this file in PENDING_P2, which is a fact the controller can
    # read (§5.2) and which no later step is allowed to overwrite with a guess.
    record["phase"] = "P1_OBSERVED"
    record["verdict"] = "PENDING_P2"
    record["pending_reason"] = "P2 is taken by the atexit handler and has not run yet"
    write(os.path.join(known.out, "identity.json"), record)

    if gate_exc and "query_marker" in str(gate_exc):
        return 5
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))