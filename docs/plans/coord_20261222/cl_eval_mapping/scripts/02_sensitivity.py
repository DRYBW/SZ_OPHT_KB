#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R11 KB-CL-EVALMAP · 只读敏感性脚本 #2（post-hoc、非主轨；不改任何冻结件）

读：/mnt/D/EyeKB/plans/p0_4_external_run/08_score/{PER_CLUSTER,FIVE_CATEGORY,LABEL_MAP_A4_v1,CANDIDATE_SET}.tsv
   /mnt/D/EyeKB/plans/p0_4_external_run/03_blind/A4/truth_per_cell.tsv
   /mnt/D/EyeKB/plans/p0_4_external_run/08_score/cell_cluster.tsv
   /mnt/D/EyeKB/kb/markers/markers_cl_alignment_v2_unified.json
   /mnt/D/OcularKB/ocularkb/rag/ontology/cl-base.obo（冻结 CL 版本）
写：05_SENSITIVITY_A4_READONLY.tsv（本卡交付目录）

做什么：
  A. 先按冻结对齐件复算一遍（必须逐值等于 PER_CLUSTER 的存储 verdict + FIVE_CATEGORY 计数）→ 复算器自证。
  B. 再把「评测映射」对 kept_separate 项的解耦结果代入（production label 'conjunctival epithelial cell' →
     evaluation_cl_id CL:1000432），其余一切不变，重算四臂五类计数（cluster / cell 两种权重）。
  C. 用同一套 is_a 关系做「过宽祖先守卫」检验：数 subsumed 对的 is_a 跳数、检查根级术语阻断名单是否命中。
所有新读数 = post-hoc / 探索性 / 非主轨（is_main_track=NO）。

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
sys.path.insert(0, "/mnt/D/EyeKB/plans/oss_check_20261019/scorer_guard_20261020")
from cl_cl_audit import load_cl  # noqa: E402

TERMS = load_cl(OBO)
MEMO = {}
ARMS = ["kb", "tree_cnv2", "baseline", "tree_cnv3"]
ARM_ROLE = {"kb": "primary_kb_arm", "tree_cnv2": "primary_tree_arm",
            "baseline": "fair_marker_baseline", "tree_cnv3": "diagnostic_only_out_of_domain"}
# 评测映射（设计件，本卡不落盘）：kept_separate 项按独立审定解析到其观测到的规范 CL 术语
EVAL_MAP = {"conjunctival epithelial cell": "CL:1000432"}
BLOCKLIST = {"CL:0000000", "CL:0000255"}   # 过宽祖先守卫：cell / eukaryotic cell
HOP_CAP = 2                                 # 守卫：is_a 路径跳数上限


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
    """is_a 最短跳数；a -> ... -> target（沿 parents）。"""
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


def judge(tcl, pcl, present):
    """与冻结 score.py 的 rel(tcl,pcl,present) 逐字等价。"""
    if not present:
        return "abstain"
    if not tcl or not pcl:
        return "unmappable"
    if tcl == pcl:
        return "same_cl"
    if tcl in ancestors(pcl) or pcl in ancestors(tcl):
        return "subsumed"
    return "mismatch"


def subdir(tcl, pcl, v):
    if v != "subsumed":
        return ""
    if tcl in ancestors(pcl):
        return "we_finer"
    if pcl in ancestors(tcl):
        return "we_coarser"
    return "unknown"


def pct(a, b):
    return round(100.0 * a / b, 2) if b else float("nan")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    pc = list(csv.DictReader(open(f"{RUN}/08_score/PER_CLUSTER.tsv", encoding="utf-8"), delimiter="\t"))
    fc = list(csv.DictReader(open(f"{RUN}/08_score/FIVE_CATEGORY.tsv", encoding="utf-8"), delimiter="\t"))
    lm = list(csv.DictReader(open(f"{RUN}/08_score/LABEL_MAP_A4_v1.tsv", encoding="utf-8"), delimiter="\t"))
    lmap = {r["label"]: (r["cl_id"] or "") for r in lm}
    truth = list(csv.DictReader(open(f"{RUN}/03_blind/A4/truth_per_cell.tsv", encoding="utf-8"), delimiter="\t"))
    cc = list(csv.DictReader(open(f"{RUN}/08_score/cell_cluster.tsv", encoding="utf-8"), delimiter="\t"))
    align = json.load(open(UNIFIED, encoding="utf-8"))["labels"]

    # ---------------- cell frame（与冻结 score.py 同构：join on cell_id）
    cl_of_cell = {r["cell_id"]: r["cluster"] for r in cc}
    cl_tot = collections.Counter(cl_of_cell.values())
    cells = []
    for r in truth:
        cid = r["cell_id"]
        if cid not in cl_of_cell:
            continue
        cells.append(dict(cell_id=cid, cluster=cl_of_cell[cid],
                          truth_cl=lmap.get(r["author_label"], ""),
                          author_label=r["author_label"], donor=r["donor"]))
    assert len(cells) == len(truth) == 22042, (len(cells), len(truth))

    raw = {r["cluster"]: r for r in pc}

    def pred_pair(arm, r, use_eval_map):
        """返回 (raw_label_or_None, pcl)：冻结口径 vs 新评测映射口径。"""
        if arm == "kb":
            rawname = r["kb_top_candidate_raw"]
            if not rawname:
                return False, ""
            plain = rawname.split("::")[-1]
            if use_eval_map and r["kb_align_status"] == "kept_separate":
                return True, EVAL_MAP.get(plain, "")
            return True, r["kb_pred_cl"]
        if arm == "baseline":
            rawname = r["baseline_top1"]
            if rawname in ("", "abstain"):
                return False, ""
            plain = rawname.split("::")[-1]
            if use_eval_map and r["baseline_align_status"] == "kept_separate":
                return True, EVAL_MAP.get(plain, "")
            return True, r["baseline_pred_cl"]
        # tree arms: 预测直接是 CL id（leaf→CL 冻结件）；label 侧无需 mapping 查找
        leaf = r[f"{arm}_leaf"]
        if not leaf:
            return False, ""
        return True, r[f"{arm}_pred_cl"]

    def compute(use_eval_map):
        """冻结 score.py 的层间口径差异必须逐字复刻：
        cluster 级 present = bool(raw candidate 名)；cell 级 present = bool(pred_cl)（见 score.py:226）。"""
        res = {}
        for arm in ARMS:
            vc = [judge(r["truth_cl"], pred_pair(arm, r, use_eval_map)[1], pred_pair(arm, r, use_eval_map)[0])
                  for r in pc]
            c = collections.Counter(vc)
            # cell level（present = bool(pred_cl)，与 score.py 的 rel(t, p, bool(p)) 逐字一致）
            pmap = {}
            for r in pc:
                pmap[r["cluster"]] = pred_pair(arm, r, use_eval_map)[1]
            vcell = [judge(cel["truth_cl"], pmap[cel["cluster"]], bool(pmap[cel["cluster"]])) for cel in cells]
            ccnt = collections.Counter(vcell)
            res[arm] = dict(cluster=c, cell=ccnt, vcell=vc)
        return res

    frozen = compute(False)
    newmap = compute(True)

    # ---------------- 自证：冻结复算 == 盘上冻结读数
    for arm in ARMS:
        for i, r in enumerate(pc):
            assert frozen[arm]["vcell"][i] == r[f"{arm}_verdict"], (arm, r["cluster"], "cluster verdict mismatch")
    for row in fc:
        arm, w = row["arm"], row["weight"]
        c = frozen[arm][w]
        for v in ("same_cl", "subsumed", "mismatch", "abstain", "unmappable"):
            assert int(row[f"n_{v}"]) == c.get(v, 0), (arm, w, v, row[f"n_{v}"], c.get(v, 0))
        assert int(row["wide_n"]) == c.get("same_cl", 0) + c.get("subsumed", 0)
        assert int(row["strict_n"]) == c.get("same_cl", 0)
    print("[sensitivity] self-check PASS: frozen recompute == PER_CLUSTER verdicts == FIVE_CATEGORY counts")

    # ---------------- 受影响面
    changed = {}
    for arm in ARMS:
        ch = [r["cluster"] for i, r in enumerate(pc) if frozen[arm]["vcell"][i] != newmap[arm]["vcell"][i]]
        changed[arm] = ch
    nchg_cells = {}
    for arm in ARMS:
        pmap = {r["cluster"]: pred_pair(arm, r, True)[1] for r in pc}
        pmap0 = {r["cluster"]: pred_pair(arm, r, False)[1] for r in pc}
        n = 0
        for cel in cells:
            a = judge(cel["truth_cl"], pmap0[cel["cluster"]], bool(pmap0[cel["cluster"]]))
            b = judge(cel["truth_cl"], pmap[cel["cluster"]], bool(pmap[cel["cluster"]]))
            if a != b:
                n += 1
        nchg_cells[arm] = n

    # ---------------- 守卫检验：subsumed 对的 is_a 跳数 / 阻断名单
    guard_rows = []
    for arm in ARMS:
        for i, r in enumerate(pc):
            v = newmap[arm]["vcell"][i]
            if v != "subsumed":
                continue
            pres, pcl = pred_pair(arm, r, True)
            tcl = r["truth_cl"]
            h = None
            if pcl in ancestors(tcl):
                h = hops(tcl, pcl)       # truth -> pred（pred 更粗）
            elif tcl in ancestors(pcl):
                h = hops(pcl, tcl)       # pred -> truth（pred 更细）
            guard_rows.append([arm, r["cluster"], tcl, pcl, subdir(tcl, pcl, v), h,
                               "YES" if (pcl in BLOCKLIST or tcl in BLOCKLIST) else "NO",
                               "PASS" if (h is not None and h <= HOP_CAP and
                                          pcl not in BLOCKLIST and tcl not in BLOCKLIST) else "FAIL"])

    # ---------------- 写表
    rows = []
    for arm in ARMS:
        for w, key in (("cluster", "cluster"), ("cell", "cell")):
            denom = 18 if w == "cluster" else len(cells)
            fz = frozen[arm][key]
            nm = newmap[arm][key]
            for rid, lab, c, is_main in (
                ("FROZEN_MAIN", "frozen main track (reference; unchanged)", fz, "YES"),
                ("POSTHOC_EVALMAP", "post-hoc only: eval mapping resolves kept_separate -> CL:1000432", nm, "NO"),
            ):
                same = c.get("same_cl", 0)
                sub = c.get("subsumed", 0)
                is_main_b = (is_main == "YES")
                rows.append([
                    arm, ARM_ROLE[arm], w, rid, lab, denom,
                    same, sub, c.get("mismatch", 0), c.get("abstain", 0), c.get("unmappable", 0),
                    same + sub, pct(same + sub, denom), same, pct(same, denom),
                    pct(denom - c.get("abstain", 0) - c.get("unmappable", 0), denom),
                    (same + sub) - (frozen[arm][key].get("same_cl", 0) + frozen[arm][key].get("subsumed", 0))
                    if not is_main_b else 0,
                    round(pct(same + sub, denom) - pct(frozen[arm][key].get("same_cl", 0) +
                                                       frozen[arm][key].get("subsumed", 0), denom), 2)
                    if not is_main_b else 0.0,
                    ",".join(changed[arm]) if (not is_main_b and w == "cluster") else "",
                    nchg_cells[arm] if (not is_main_b and w == "cell") else "",
                    is_main,
                    "NO" if is_main_b else "YES",
                    ("冻结主表读数，永久保留；本卡不改" if is_main_b else
                     "探索性 post-hoc 敏感性读数（检查 A4 错误案例之后的再分析，非独立外部验证；不进主表）"),
                ])
    hdr = ["arm", "arm_role", "weight", "reading_id", "reading_label", "denom",
           "n_same_cl", "n_subsumed", "n_mismatch", "n_abstain", "n_unmappable",
           "wide_n", "wide_pct", "strict_n", "strict_pct", "coverage_pct",
           "delta_wide_n_vs_frozen", "delta_wide_pct_pts_vs_frozen",
           "changed_clusters", "changed_labelled_cells",
           "is_main_track", "post_hoc", "note"]
    with open(f"{OUT}/05_SENSITIVITY_A4_READONLY.tsv", "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f, delimiter="\t", lineterminator="\n")
        wr.writerow(hdr)
        wr.writerows(rows)

    with open(f"{OUT}/05b_GUARD_HOP_CHECK.tsv", "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f, delimiter="\t", lineterminator="\n")
        wr.writerow(["arm", "cluster", "truth_cl", "pred_cl", "direction", "isa_hops",
                     "in_root_blocklist", "guard_rule_PASS", f"hop_cap={HOP_CAP}",
                     "blocklist=CL:0000000;CL:0000255"])
        wr.writerows(guard_rows)

    # ---------------- 控制台摘要
    for arm in ARMS:
        for w, key in (("cluster", "cluster"), ("cell", "cell")):
            denom = 18 if w == "cluster" else len(cells)
            fz, nm = frozen[arm][key], newmap[arm][key]
            print(f"[{arm:10s} {w:8s}] frozen wide {fz.get('same_cl',0)+fz.get('subsumed',0)}/{denom}"
                  f" = {pct(fz.get('same_cl',0)+fz.get('subsumed',0), denom)}%"
                  f" -> posthoc {nm.get('same_cl',0)+nm.get('subsumed',0)}/{denom}"
                  f" = {pct(nm.get('same_cl',0)+nm.get('subsumed',0), denom)}%"
                  f" | changed_clusters={changed[arm] if w=='cluster' else ''}")
    print("[sensitivity] guard rows:", len(guard_rows),
          "ALL PASS:", all(g[-1] == "PASS" for g in guard_rows) if guard_rows else "n/a")
    print("[sensitivity] source sha: PER_CLUSTER", sha(f"{RUN}/08_score/PER_CLUSTER.tsv"),
          "| truth_per_cell", sha(f"{RUN}/03_blind/A4/truth_per_cell.tsv"),
          "| obo", sha(OBO))
    print("[sensitivity] DONE")


if __name__ == "__main__":
    main()
