# EVIDCH_FIX — progress snapshot (written before gateway reload; card t_05e9bfb0)

State at 2026-12-23 ~18:30 (local):
- repo (EYEKB_REPO) changes done + gates run (post/run_gates_POST.log: gates=12 failed=4, same 4 pre-existing).
- rebuild: post/rebuild3.log STABLE; registry LINK_REGISTRY_v2.jsonl (189 rows: 108 marker + 81 textbook, 4690 citations, 0 empty chunk).
- gates: post/LINKAGE_GATE_{A,B,C,D}.json (A/B/D PASS rc=0, C reverse test FAIL rc=1 C01 MISSING_ENTRY).
- explanations: work/p1_explain_PRE.json vs p1_explain_POST.json (empty snippets 340 -> 0).
- P-2: work/p2_snapshot_PRE.json vs POST (41/41 + 86/86 identical), post/P2_GENE_SUMMARY.json (13 -> 69).
- live synced (03_sync_live.sh, verify 0) + two missing wiki pages copied from repo (rollback/PRE_LIVE_NEW_FILES.txt).
- live validate_linkage.py PASS (locator 3490/3490 on v3.1).
- NEXT: reload gateway (`systemctl --user restart hermes-gateway.service`), probe live (work/probe_live_evidch.py), git commit+push in EYEKB_REPO, write REPORT, MANIFEST, kanban_complete.
