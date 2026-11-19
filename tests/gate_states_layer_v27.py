#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""gate_states_layer_v27.py

Repo-side guard for the shipped disease-state layer.

The CHOROID project runs a stricter gate over the live copy. What the repository
needs to guarantee is narrower and different: anyone who clones this repo must get
a state layer that (a) loads, (b) matches its own sha sidecar, (c) keeps the
published 34 entries untouched, and (d) exposes the judged layer with the
single-paper marking present.

Checks
  1. the module's default library path exists
  2. that file matches its .sha256 sidecar
  3. disease_states is canonically identical to the v2.6 copy in this repo
  4. judged_candidates exists and every gene carries a tier matching its paper count
  5. the query surface returns judged_evidence for a disease that lives only there
  6. the query marks the layer as a pointer and forbids identity use

Exit 0 only when all pass.
"""

import hashlib
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "mcp_server"))

MARKERS = REPO / "kb" / "markers"


def canon(o):
    return hashlib.sha256(
        json.dumps(o, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    fails = []
    try:
        import eyekb_states as S
    except Exception as e:
        print("FAIL  cannot import eyekb_states: %r" % (e,))
        return 1

    lib_path = Path(S.STATES_FILE_V2)
    if not lib_path.is_absolute():
        lib_path = (REPO / "mcp_server" / lib_path).resolve()
    if not Path(S.STATES_FILE_V2).exists():
        fails.append("default library missing: %s" % S.STATES_FILE_V2)

    # 2. sha sidecar
    side = Path(str(S.STATES_FILE_V2) + ".sha256")
    if not side.exists():
        fails.append("sha sidecar missing: %s" % side.name)
    else:
        want = side.read_text().split()[0].strip()
        got = sha256_file(Path(S.STATES_FILE_V2))
        if want != got:
            fails.append("sha sidecar mismatch: sidecar %s vs file %s" % (want[:16], got[:16]))

    cur = json.loads(Path(S.STATES_FILE_V2).read_text(encoding="utf-8"))
    prev_path = MARKERS / "markers_states_v2.6_disease.json"
    if not prev_path.exists():
        fails.append("v2.6 copy missing from the repo - cannot prove the 34 entries did not move")
    else:
        prev = json.loads(prev_path.read_text(encoding="utf-8"))
        # 3. published entries untouched
        if canon(cur.get("disease_states")) != canon(prev.get("disease_states")):
            fails.append("disease_states differs from the vendored v2.6 copy")
        if canon(cur.get("gene_index")) != canon(prev.get("gene_index")):
            fails.append("gene_index differs from the vendored v2.6 copy")

    # 4. judged layer marking
    judged = cur.get("judged_candidates") or []
    if not judged:
        fails.append("judged_candidates missing or empty")
    n_single = n_dual = 0
    for c in judged:
        for g in c.get("genes", []):
            n = g.get("n_independent_papers") or 0
            want = "dual_paper_judged" if n >= 2 else "single_paper_unreplicated"
            if g.get("evidence_tier") != want:
                fails.append("%s/%s: tier %r but %d papers"
                             % (c.get("candidate_id"), g.get("symbol"),
                                g.get("evidence_tier"), n))
            n_single += 1 if n == 1 else 0
            n_dual += 1 if n >= 2 else 0

    # 5 + 6. query surface
    r = S.query_disease_state(disease="optic neuritis", state="astrocyte_reactivity")
    je = r.get("judged_evidence")
    if not je:
        fails.append("query returned no judged_evidence for a disease that exists only there")
    else:
        if je.get("layer_role") != "literature_pointer_only":
            fails.append("judged layer role is %r" % je.get("layer_role"))
        if not je.get("not_part_of_published_denominator"):
            fails.append("judged layer is not flagged as outside the published denominator")
        if not je.get("not_usable_for_identity_assignment"):
            fails.append("judged layer is not flagged as unusable for identity assignment")
        for c in je.get("candidates", []):
            if "tier_label" not in c:
                fails.append("%s: no tier_label in query output" % c.get("candidate_id"))

    print("library %s  disease_states %d  judged %d candidates  %d dual / %d single"
          % (Path(S.STATES_FILE_V2).name, len(cur.get("disease_states", [])),
             len(judged), n_dual, n_single))
    if fails:
        print("\nFAIL  %d problem(s):" % len(fails))
        for f in fails[:15]:
            print("  -", f)
        return 1
    print("\nVERDICT shipped layer loads, matches its digest, and marks %d single-paper genes"
          % n_single)
    print("PASS  states layer is shippable")
    return 0


if __name__ == "__main__":
    sys.exit(main())