#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R13 KB-EVALMAP-LAND · step 5: re-score the external volume A4 with landed EVAL_MAPPING_v1.0.

post-hoc single column only. Does NOT touch the frozen main table, the frozen truth map
(LABEL_MAP_A4_v1.tsv), the production alignment file, the candidate set or the tree artifacts.

Implements 02_EVAL_MAPPING_SPEC_v0.1.md §4 verbatim:
  relation vocab (per prediction-vs-truth pair)
      abstain | unmappable | same_cl | subsumed_we_coarser | subsumed_we_finer | mismatch
  guard (§4.3, two parallel parameters, written into the table)
      root blocklist {CL:0000000, CL:0000255} -> subsumed_blocked_root (not counted in wide)
      HOP_CAP = 2                            -> subsumed_deep (not counted in wide)
      parallel readout: pure is_a without cap / blocklist (audit column, never the main track)
  wide (main track)  = same_cl + (guarded) subsumed   over N=18 / N=22,042
  strict (parallel)  = same_cl                        (并列, 不承重, 不判阴性)
  frozen score.py layer convention is replicated: cluster-level present = bool(raw candidate name),
  cell-level present = bool(pred_cl)  (score.py:226) — so both readings stay row-by-row comparable.

Self-check (must PASS before any new number is written):
  recomputing with the FROZEN map (production alignment, kept_separate still empty) reproduces
  PER_CLUSTER.tsv {arm}_verdict for 4 arms x 18 clusters and FIVE_CATEGORY.tsv counts exactly.

口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。
"""
import collections
import csv
import hashlib
import json
import os
import sys

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = "/mnt/D/EyeKB/plans/p0_4_external_run"
OBO = "/mnt/D/OcularKB/ocularkb/rag/ontology/cl-base.obo"
UNIFIED = "/mnt/D/EyeKB/kb/markers/markers_cl_alignment_v2_unified.json"
EVALMAP = f"{OUT}/markers_cl_eval_mapping_v1.0.tsv"
ONT_VER = "cl/releases/2026-06-08|cl-base.obo|c6274fb65cdf740b983a06b74cb678814249d7f8e580c2ec9de54bf204a2b1c7"
BLOCKLIST = {"CL:0000000", "CL:0000255"}
HOP_CAP = 2
ARMS = ["kb", "tree_cnv2", "baseline", "tree_cnv3"]
ARM_ROLE = {"kb": "primary_kb_arm", "tree_cnv2": "primary_tree_arm",
            "baseline": "fair_marker_baseline", "tree_cnv3": "diagnostic_only_out_of_domain"}

sys.path.insert(0, "/mnt/D/EyeKB/plans/oss_check_20261019/scorer_guard_20261020")
from cl_cl_audit import load_cl  # noqa: E402

TERMS = load_cl(OBO)
MEMO = {}


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def ancestors(t):
    if t in MEMO:
        return MEMO[t]
    seen, st = set(), list(TERMS.get(t, {}).get("parents", []))
    while st:
        p = st.pop()
        if p in seen or p not in TERMS:
            continue
        seen.add(p)
        st.extend(TERMS[p].get("parents", []))
    MEMO[t] = seen
    return seen


def hops(a, target, maxd=12):
    """shortest is_a distance a -> ... -> target (walking up parents)."""
    if a == target:
        return 0
    seen = {a}
    q = collections.deque([(a, 0)])
    while q:
        cur, d = q.popleft()
        if d >= maxd:
            continue
        for p in TERMS.get(cur, {}).get("parents", []):
            if p == target:
                return d + 1
            if p in TERMS and p not in seen:
                seen.add(p)
                q.append((p, d + 1))
    return None


def rel_frozen(tcl, pcl, present):
    """frozen score.py rel(t,p,present) — used only for the self-check."""
    if not present:
        return "abstain"
    if not tcl or not pcl:
        return "unmappable"
    if tcl == pcl:
        return "same_cl"
    if tcl in ancestors(pcl) or pcl in ancestors(tcl):
        return "subsumed"
    return "mismatch"


def rel_v1(tcl, pcl, present):
    """spec §4.1 relation with direction + §4.3 guard. returns (relation, hops, direction)."""
    if not present:
        return "abstain", None, ""
    if not tcl or not pcl:
        return "unmappable", None, ""
    if tcl == pcl:
        return "same_cl", 0, ""
    tc, pc = ancestors(tcl), ancestors(pcl)
    if pcl in tc:                      # pred is ancestor of truth -> we predicted coarser
        h = hops(tcl, pcl)
        d = "we_coarser"
    elif tcl in pc:                    # truth is ancestor of pred -> we predicted finer
        h = hops(pcl, tcl)
        d = "we_finer"
    else:
        return "mismatch", None, ""
    if pcl in BLOCKLIST or tcl in BLOCKLIST:
        return "subsumed_blocked_root", h, d
    if h is None or h > HOP_CAP:
        return "subsumed_deep", h, d
    return "subsumed", h, d


def pct(a, b):
    return round(100.0 * a / b, 2) if b else float("nan")


def main():
    pc = list(csv.DictReader(open(f"{RUN}/08_score/PER_CLUSTER.tsv", encoding="utf-8"), delimiter="\t"))
    fc = list(csv.DictReader(open(f"{RUN}/08_score/FIVE_CATEGORY.tsv", encoding="utf-8"), delimiter="\t"))
    lm = list(csv.DictReader(open(f"{RUN}/08_score/LABEL_MAP_A4_v1.tsv", encoding="utf-8"), delimiter="\t"))
    lmap = {r["label"]: (r["cl_id"] or "") for r in lm}
    truth = list(csv.DictReader(open(f"{RUN}/03_blind/A4/truth_per_cell.tsv", encoding="utf-8"), delimiter="\t"))
    cc = list(csv.DictReader(open(f"{RUN}/08_score/cell_cluster.tsv", encoding="utf-8"), delimiter="\t"))

    # ---- landed eval mapping
    emap_rows = list(csv.DictReader(open(EVALMAP, encoding="utf-8"), delimiter="\t"))
    EV = {r["production_label_key"]: (r["evaluation_cl_id"] or "").strip() for r in emap_rows}
    EMAP_SHA = sha(EVALMAP)
    assert len(EV) == 91 and all(r["ontology_version"] == ONT_VER for r in emap_rows)
    assert all(v == "" or v in TERMS for v in EV.values())

    # ---- frozen production label -> cl_id (79 labels in unified alignment; kept_separate has none)
    align = json.load(open(UNIFIED, encoding="utf-8"))["labels"]
    PROD_MAP = {k: (v.get("cl_id") or "") for k, v in align.items()}

    cl_of_cell = {r["cell_id"]: r["cluster"] for r in cc}
    cells = []
    for r in truth:
        cid = r["cell_id"]
        if cid not in cl_of_cell:
            continue
        cells.append(dict(cell_id=cid, cluster=cl_of_cell[cid],
                          truth_cl=lmap.get(r["author_label"], ""), author_label=r["author_label"]))
    assert len(cells) == len(truth) == 22042

    def pred_pair(arm, r, use_v1):
        if arm == "kb":
            rawname = r["kb_top_candidate_raw"]
            if not rawname:
                return False, ""
            if use_v1:
                return True, EV.get(rawname, "")
            return True, r["kb_pred_cl"]          # frozen stored column (verbatim)
        if arm == "baseline":
            rawname = r["baseline_top1"]
            if rawname in ("", "abstain"):
                return False, ""
            if use_v1:
                return True, EV.get(rawname, "")
            return True, r["baseline_pred_cl"]    # frozen stored column (verbatim)
        leaf = r[f"{arm}_leaf"]
        if not leaf:
            return False, ""
        return True, r[f"{arm}_pred_cl"]   # tree arms predict CL ids directly (same relation rules)

    def compute(use_v1):
        res = {}
        for arm in ARMS:
            # cluster level: present = bool(raw candidate) (frozen convention)
            vcl = []
            for r in pc:
                pres, pcl = pred_pair(arm, r, use_v1)
                vcl.append(rel_v1(r["truth_cl"], pcl, pres) if use_v1
                           else (rel_frozen(r["truth_cl"], pcl, pres), None, ""))
            # cell level: present = bool(pred_cl) (frozen score.py:226)
            pmap = {r["cluster"]: pred_pair(arm, r, use_v1)[1] for r in pc}
            vcell = []
            for c in cells:
                pcl = pmap[c["cluster"]]
                vcell.append(rel_v1(c["truth_cl"], pcl, bool(pcl)) if use_v1
                             else (rel_frozen(c["truth_cl"], pcl, bool(pcl)), None, ""))
            res[arm] = dict(cluster=vcl, cell=vcell)
        return res

    frz = compute(False)
    v1 = compute(True)

    # ---------------- self-check against frozen stored readings
    for arm in ARMS:
        for i, r in enumerate(pc):
            got = frz[arm]["cluster"][i][0]
            assert got == r[f"{arm}_verdict"], (arm, r["cluster"], got, r[f"{arm}_verdict"])

    def counts(vlist):
        c = collections.Counter(x[0] for x in vlist)
        c["wide_guarded"] = c.get("same_cl", 0) + c.get("subsumed", 0)
        c["wide_pure_isa"] = (c.get("same_cl", 0) + c.get("subsumed", 0)
                              + c.get("subsumed_blocked_root", 0) + c.get("subsumed_deep", 0))
        return c

    for row in fc:
        arm, w = row["arm"], row["weight"]
        c = counts(frz[arm][w])
        for k in ("same_cl", "subsumed", "mismatch", "abstain", "unmappable"):
            assert int(row[f"n_{k}"]) == c.get(k, 0), (arm, w, k, row[f"n_{k}"], c.get(k, 0))
        assert int(row["wide_n"]) == c["wide_guarded"]
        assert int(row["strict_n"]) == c["same_cl"]
    print("[rescore] self-check PASS: frozen recompute == PER_CLUSTER verdicts == FIVE_CATEGORY counts "
          "(4 arms x 18 clusters; cluster & cell weights)")

    # ---------------- labels whose evaluation_cl_id differs from the frozen production cl_id (same file)
    touched = []
    for r in emap_rows:
        if (r["evaluation_cl_id"] or "") != (r["production_cl_id"] or ""):
            touched.append({
                "production_label_key": r["production_label_key"],
                "production_cl_id": r["production_cl_id"],
                "evaluation_cl_id": r["evaluation_cl_id"],
                "mapping_status": r["mapping_status"],
                "reviewer_status": r["reviewer_status"],
            })

    # ---------------- write readings table
    hdr = ["arm", "arm_role", "weight", "denom", "reading_id", "eval_map_version", "eval_map_sha256",
           "n_same_cl", "n_subsumed", "n_subsumed_we_coarser", "n_subsumed_we_finer",
           "n_subsumed_blocked_root", "n_subsumed_deep", "n_mismatch", "n_abstain", "n_unmappable",
           "wide_n", "wide_pct", "strict_n", "strict_pct", "coverage_pct",
           "pure_isa_wide_n", "pure_isa_wide_pct",
           "delta_wide_n_vs_frozen", "delta_wide_pct_pts_vs_frozen",
           "changed_clusters", "is_main_track", "post_hoc", "note"]
    rows = []
    changed_map, changed_cells = {}, {}
    for arm in ARMS:
        ch = [pc[i]["cluster"] for i in range(len(pc))
              if frz[arm]["cluster"][i][0] != v1[arm]["cluster"][i][0]]
        changed_map[arm] = ch
        changed_cells[arm] = sum(1 for a, b in zip(frz[arm]["cell"], v1[arm]["cell"]) if a[0] != b[0])
        for w in ("cluster", "cell"):
            denom = 18 if w == "cluster" else len(cells)
            fz = frz[arm][w]
            nw = v1[arm][w]
            fzc, nwc = counts(fz), counts(nw)
            fc_same = fzc.get("same_cl", 0) + fzc.get("subsumed", 0)
            for rid, c, is_main in (("FROZEN_MAIN", fzc, True), ("POSTHOC_EVALMAP_V1", nwc, False)):
                dirs = collections.Counter(x[2] for x in (fz if is_main else nw) if x[0] == "subsumed")
                rows.append([
                    arm, ARM_ROLE[arm], w, denom, rid,
                    "production_alignment_v1.3 (frozen)" if is_main else "markers_cl_eval_mapping_v1.0",
                    "" if is_main else EMAP_SHA,
                    c.get("same_cl", 0), c.get("subsumed", 0),
                    dirs.get("we_coarser", 0), dirs.get("we_finer", 0),
                    c.get("subsumed_blocked_root", 0), c.get("subsumed_deep", 0),
                    c.get("mismatch", 0), c.get("abstain", 0), c.get("unmappable", 0),
                    c["wide_guarded"], pct(c["wide_guarded"], denom),
                    c.get("same_cl", 0), pct(c.get("same_cl", 0), denom),
                    pct(denom - c.get("abstain", 0) - c.get("unmappable", 0), denom),
                    c["wide_pure_isa"], pct(c["wide_pure_isa"], denom),
                    0 if is_main else c["wide_guarded"] - fc_same,
                    0.0 if is_main else round(pct(c["wide_guarded"], denom) - pct(fc_same, denom), 2),
                    ",".join(ch) if (not is_main and w == "cluster") else "",
                    changed_cells[arm] if (not is_main and w == "cell") else "",
                    "YES" if is_main else "NO",
                    "NO" if is_main else "YES",
                    ("冻结主表读数，永久保留；本卡不改" if is_main else
                     "评估映射修订的 post-hoc 探索性读数（检查 A4 错误案例之后的再分析，"
                     "不构成独立外部验证；不进主表；宽=主轨，严格档只作并列）"),
                ])
    hdr = hdr[:26] + ["changed_labelled_cells"] + hdr[26:]
    with open(f"{OUT}/05_A4_POSTHOC_EVALMAP_V1_READINGS.tsv", "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f, delimiter="\t", lineterminator="\n")
        wr.writerow(hdr)
        wr.writerows(rows)

    # ---------------- guard hop check for every v1 subsumed pair
    with open(f"{OUT}/06_GUARD_HOP_CHECK_V1.tsv", "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f, delimiter="\t", lineterminator="\n")
        wr.writerow(["arm", "weight", "cluster_or_label", "truth_cl", "pred_cl", "relation",
                     "direction", "isa_hops", "in_root_blocklist", "guard_rule_PASS",
                     f"hop_cap={HOP_CAP}", "blocklist=CL:0000000;CL:0000255"])
        for arm in ARMS:
            for i, r in enumerate(pc):
                rel, h, d = v1[arm]["cluster"][i]
                if rel.startswith("subsumed"):
                    pres, pcl = pred_pair(arm, r, True)
                    wr.writerow([arm, "cluster", r["cluster"], r["truth_cl"], pcl, rel, d,
                                 "" if h is None else h,
                                 "YES" if (pcl in BLOCKLIST or r["truth_cl"] in BLOCKLIST) else "NO",
                                 "PASS" if rel == "subsumed" else "BLOCKED"])
                pres, pcl = pred_pair(arm, r, True)
                pmap_cell_rel = None
            # cell-level subsumed pairs are the same cluster-level pairs (pred is constant per cluster)

    # ---------------- touched labels + changed clusters
    with open(f"{OUT}/07_EVALMAP_TOUCHED_LABELS.tsv", "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f, delimiter="\t", lineterminator="\n")
        wr.writerow(["production_label_key", "production_cl_id", "evaluation_cl_id",
                     "mapping_status", "reviewer_status"])
        for t in touched:
            wr.writerow([t["production_label_key"], t["production_cl_id"], t["evaluation_cl_id"],
                         t["mapping_status"], t["reviewer_status"]])

    summary = {"eval_map_sha256": EMAP_SHA, "touched_labels": touched,
               "changed_clusters": changed_map,
               "readings": [dict(zip(hdr, r)) for r in rows]}
    json.dump(summary, open(f"{OUT}/checks/rescore_v1.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    for arm in ARMS:
        for w in ("cluster", "cell"):
            D = {}
            for r in rows:
                if r[0] == arm and r[2] == w:
                    D[r[4]] = dict(zip(hdr, r))
            fs, ns = D["FROZEN_MAIN"], D["POSTHOC_EVALMAP_V1"]
            print(f"[rescore] {arm:10s} {w:7s} frozen {fs['wide_pct']:>6}% ({fs['wide_n']}/{fs['denom']})"
                  f" -> v1 {ns['wide_pct']:>6}% ({ns['wide_n']}/{ns['denom']})"
                  f" | strict {fs['strict_pct']}% -> {ns['strict_pct']}%"
                  f" | pure_isa {ns['pure_isa_wide_pct']}%"
                  f" | changed={ns['changed_clusters'] or ns['changed_labelled_cells']}")
    print("[rescore] touched labels (eval != production):", len(touched),
          [t["production_label_key"] + "->" + t["evaluation_cl_id"] for t in touched])
    print("[rescore] DONE")


if __name__ == "__main__":
    main()
