#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""alias_replay.py — static tissue-lookup replay over the frozen WAVE15C paired raw.json.

Purpose (Wave 2-A, FREEZE-03): emit the frozen historical row sets as composite-key lists
with a fixed ordering and serialisation, plus a registered digest per set.

Everything here is DERIVED from artifacts already on disk:
  * paired raw.json   out/WAVE15C/WAVE15C_{A2,B}_g{153,82}_r{1,2}/raw.json
  * crosswalk files   <tree>/kb/baselines/_tissue_class_crosswalk_v1.json   (serving, repository)
  * the alias map     parsed out of the serving eyekb_core.py source (never hand-typed)

The lookup rule being replayed is the one the gates actually call:
    key = str(tissue).strip().casefold().replace(" ", "_")
    serving side:     key = _TISSUE_ALIAS.get(key, key)      (eyekb_core.py:809-813, default on)
    repository side:  no alias step                          (eyekb_core.py:862, 883)
    resolution        = key in crosswalk["tissues"]

No gate is launched; no score is computed here. The scores are read from the frozen raw.json.
"""
from __future__ import annotations

import ast
import hashlib
import json
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
PLAN = os.path.dirname(HERE)
OUT = os.path.join(PLAN, "out", "WAVE15C")
REPO = os.path.abspath(os.path.join(PLAN, "..", "..", ".."))
SERVING = "/mnt/D/EyeKB"

SERVING_CORE = os.path.join(SERVING, "mcp_server", "eyekb_core.py")
REPO_CORE = os.path.join(REPO, "mcp_server", "eyekb_core.py")
CW_REL = os.path.join("kb", "baselines", "_tissue_class_crosswalk_v1.json")

GATES = ("g153", "g82")


# ---------------------------------------------------------------- inputs

def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def parse_alias_map(core_path):
    """Read _TISSUE_ALIAS out of the serving core by AST, so the map is never transcribed by hand."""
    tree = ast.parse(open(core_path, encoding="utf-8").read(), filename=core_path)
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and t.id == "_TISSUE_ALIAS":
                    return dict(ast.literal_eval(node.value))
    raise SystemExit("FATAL: _TISSUE_ALIAS not found in %s" % core_path)


def load_cw(root):
    return json.load(open(os.path.join(root, CW_REL), encoding="utf-8"))


def tissue_keys(cw):
    return set((cw.get("tissues") or {}).keys())


def norm(tissue):
    return str(tissue or "").strip().casefold().replace(" ", "_")


def load_raw(gate, arm, rep):
    p = os.path.join(OUT, "WAVE15C_%s_%s_r%d" % (arm, gate, rep), "raw.json")
    return p, json.load(open(p, encoding="utf-8"))


# ---------------------------------------------------------------- sets

def composite_key(gate):
    """Composite key per gate, derived from the row schema actually present in that gate's raw.json.

    GATE153 rows carry (study, ct); GATE82 rows carry (probe, cluster). Both are verified unique
    inside their gate before any set is emitted — the key is not assumed, it is checked.
    """
    if gate == "g153":
        return lambda r: "%s|%s" % (r.get("study"), r.get("ct"))
    if gate == "g82":
        return lambda r: "%s|%s" % (r.get("probe"), r.get("cluster"))
    raise SystemExit("FATAL: no composite key defined for gate %r" % gate)


def classify(r, alias, cw_keys_repo, cw_keys_serving):
    """Return (kind, k_raw, k_alias, hit_raw_repo, hit_alias_repo, hit_serving)."""
    k_raw = norm(r.get("tissue"))
    k_alias = alias.get(k_raw, k_raw)
    hit_raw_repo = k_raw in cw_keys_repo
    hit_alias_repo = k_alias in cw_keys_repo
    hit_serving = k_alias in cw_keys_serving
    if k_alias != k_raw:
        # alias code fires on this row
        kind = "code_only" if hit_alias_repo else ("code_and_data" if hit_serving else "unresolved")
    else:
        # alias code does not fire; only crosswalk content can change anything
        kind = "data_only" if (hit_serving and not hit_raw_repo) else "no_change"
    return kind, k_raw, k_alias, hit_raw_repo, hit_alias_repo, hit_serving


def serialise(keys):
    """Fixed serialisation: one composite key per line, sorted, LF, trailing newline."""
    return "".join(k + "\n" for k in sorted(keys))


def digest(keys):
    return hashlib.sha256(serialise(keys).encode("utf-8")).hexdigest()


def main():
    alias = parse_alias_map(SERVING_CORE)
    cw_s = load_cw(SERVING)
    cw_r = load_cw(REPO)
    keys_s, keys_r = tissue_keys(cw_s), tissue_keys(cw_r)
    only_serving = sorted(keys_s - keys_r)
    only_repo = sorted(keys_r - keys_s)

    report = {
        "generated_by": "tools/alias_replay.py",
        "derived": True,
        "inputs": {
            "serving_core": SERVING_CORE, "serving_core_sha256": sha256_file(SERVING_CORE),
            "repository_core": REPO_CORE, "repository_core_sha256": sha256_file(REPO_CORE),
            "crosswalk_serving": os.path.join(SERVING, CW_REL),
            "crosswalk_serving_sha256": sha256_file(os.path.join(SERVING, CW_REL)),
            "crosswalk_repository": os.path.join(REPO, CW_REL),
            "crosswalk_repository_sha256": sha256_file(os.path.join(REPO, CW_REL)),
        },
        "alias_map": alias,
        "crosswalk_keys": {
            "serving_only": only_serving,
            "repository_only": only_repo,
            "n_serving": len(keys_s), "n_repository": len(keys_r),
        },
        "serialisation": "one composite key 'study|ct' per line, sorted ascending, LF, trailing newline",
        "gates": {},
    }

    for gate in GATES:
        pA1, A1 = load_raw(gate, "A2", 1)
        pA2, A2 = load_raw(gate, "A2", 2)
        pB1, B1 = load_raw(gate, "B", 1)
        pB2, B2 = load_raw(gate, "B", 2)
        # repetition identity, per cell
        rep_same = {
            "A2": [dict(a) for a in A1["rows"]] == [dict(a) for a in A2["rows"]],
            "B": [dict(b) for b in B1["rows"]] == [dict(b) for b in B2["rows"]],
        }
        A = A1["rows"]
        B = B1["rows"]
        if len(A) != len(B):
            raise SystemExit("FATAL %s: row count differs A=%d B=%d" % (gate, len(A), len(B)))

        # composite-key uniqueness
        rk = composite_key(gate)
        ka = [rk(r) for r in A]
        kb = [rk(r) for r in B]
        dup_a = [k for k, c in Counter(ka).items() if c > 1]
        dup_b = [k for k, c in Counter(kb).items() if c > 1]
        if dup_a or dup_b:
            raise SystemExit("FATAL %s: composite key (study,ct) not unique: A=%s B=%s"
                             % (gate, dup_a[:3], dup_b[:3]))
        if sorted(ka) != sorted(kb):
            raise SystemExit("FATAL %s: the two sides do not describe the same row set" % gate)

        sets = {k: set() for k in ("D", "E", "H00", "H01", "H10", "H11", "P_15C",
                                   "D_code_only", "D_data_only", "D_code_and_data")}
        tissue_detail = {}
        for ra, rb in zip(A, B):
            k = rk(ra)
            if k != rk(rb):
                raise SystemExit("FATAL %s: row order diverged at %s" % (gate, k))
            # D: lookup resolution differs between the two sides
            kind, k_raw, k_alias, hr, ha, hs = classify(rb, alias, keys_r, keys_s)
            if hs != hr:
                sets["D"].add(k)
                if kind in ("code_only", "data_only", "code_and_data"):
                    sets["D_" + kind].add(k)
                tissue_detail.setdefault(k_raw, Counter())[kind] += 1
            # E: correctness discordant
            if bool(ra["ok"]) != bool(rb["ok"]):
                sets["E"].add(k)
            # H: joint correctness
            if ra["ok"] and rb["ok"]:
                sets["H11"].add(k)
            elif ra["ok"]:
                sets["H01"].add(k)
            elif rb["ok"]:
                sets["H10"].add(k)
            else:
                sets["H00"].add(k)
            # P_15C: prediction text changed, verdict did not
            if str(ra["pred"]) != str(rb["pred"]) and bool(ra["ok"]) == bool(rb["ok"]):
                sets["P_15C"].add(k)

        d = sets["D"]
        sets["D_int_E"] = d & sets["E"]
        sets["E_minus_D"] = sets["E"] - d
        sets["D_minus_E"] = d - sets["E"]

        report["gates"][gate] = {
            "raw_inputs": {p: sha256_file(p) for p in (pA1, pA2, pB1, pB2)},
            "n_rows": len(A),
            "repetition_identical": rep_same,
            "scores": {
                # GATE153 reports correct/total; GATE82 reports n/acc. Read what each file carries,
                # and recompute the correct count from the rows so both gates use one definition.
                "serving_A2": {"correct": sum(1 for r in A if r["ok"]), "total": len(A),
                               "as_reported": {k: A1.get(k) for k in ("correct", "total", "n", "acc")}},
                "repository_B": {"correct": sum(1 for r in B if r["ok"]), "total": len(B),
                                 "as_reported": {k: B1.get(k) for k in ("correct", "total", "n", "acc")}},
            },
            "counts": {k: len(v) for k, v in sorted(sets.items())},
            "digests": {k: digest(v) for k, v in sorted(sets.items())},
            "tissue_breakdown_of_D": {t: dict(c) for t, c in sorted(tissue_detail.items())},
        }
        # emit the lists
        outdir = os.path.join(PLAN, "frozen", "rowsets_wave2a")
        os.makedirs(outdir, exist_ok=True)
        for name, s in sorted(sets.items()):
            with open(os.path.join(outdir, "%s.%s.txt" % (gate, name)), "w", encoding="utf-8") as f:
                f.write(serialise(s))

    with open(os.path.join(PLAN, "frozen", "ROWSETS_WAVE2A.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2, sort_keys=True)
    print(json.dumps({g: report["gates"][g]["counts"] for g in GATES}, indent=1, sort_keys=True))
    print("crosswalk serving-only keys:", only_serving)
    print("crosswalk repository-only keys:", only_repo)


if __name__ == "__main__":
    main()