#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R11 KB-CL-EVALMAP · 只读清点脚本 #1（零写入源件；只写本卡交付目录）

产出：
  01_KEPT_SEPARATE_UNIFIED.tsv          —— markers_cl_alignment_v2_unified.json 的 kept_separate 条目（alignment 语义）
  01_KEPT_SEPARATE_OTHER_SENSE_INCREMENT.tsv —— increment 库 entries 的 cl_status=kept_separate（库条目语义，另一回事）
  01_INVENTORY_COUNTS.tsv               —— 状态分布 / 候选集受影响面 / A4 命中面
  01_A4_AFFECTED_CLUSTERS.tsv           —— A4 卷里 top-candidate 落在 kept_separate 上的簇
  04_CANDIDATE_UNIVERSE_WORKLIST.tsv    —— 全候选集 91 行的只读工作底册（盲评安全版：不含 A4 命中列）

口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。
"""
import csv
import hashlib
import json
import os
import collections

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KB = "/mnt/D/EyeKB/kb/markers"
RUN = "/mnt/D/EyeKB/plans/p0_4_external_run"
UNIFIED = f"{KB}/markers_cl_alignment_v2_unified.json"
V1 = f"{KB}/markers_cl_alignment_v1.json"
INC = [f"{KB}/markers_v11_lensiris_increment.json",
       f"{KB}/markers_v12_holefill_increment.json",
       f"{KB}/markers_v13_onfibro_increment.json"]
CAND = f"{RUN}/08_score/CANDIDATE_SET.tsv"
PC = f"{RUN}/08_score/PER_CLUSTER.tsv"


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def w(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f, delimiter="\t", lineterminator="\n")
        wr.writerow(header)
        for r in rows:
            wr.writerow(r)


def main():
    d = json.load(open(UNIFIED, encoding="utf-8"))
    labs = d["labels"]
    status = collections.Counter(v.get("status") for v in labs.values())

    # ---- 1) kept_separate（alignment 语义：status=kept_separate / merge_decision=keep_separate）
    rows = []
    for k, v in labs.items():
        if v.get("status") == "kept_separate":
            rows.append([
                "labels", k, v.get("status"), v.get("cl_id") or "",
                v.get("cl_id_observed") or "", v.get("cl_label") or "",
                v.get("qualifier") or "", v.get("merge_decision") or "",
                ",".join(v.get("libraries") or []), v.get("reason") or "",
                os.path.basename(UNIFIED), sha(UNIFIED),
            ])
    ov = d.get("overlap_decisions") or []
    for o in ov:
        if o.get("decision") == "keep_separate":
            rows.append([
                "overlap_decisions", o.get("cl_id"), "keep_separate", "",
                o.get("cl_id"), "", "parent term", "keep_separate",
                "", "parent_of=" + (o.get("parent_of") or "") + "; rationale=" + (o.get("rationale") or ""),
                os.path.basename(UNIFIED), sha(UNIFIED),
            ])
    w(f"{OUT}/01_KEPT_SEPARATE_UNIFIED.tsv",
      ["container", "key_or_cl_id", "status", "cl_id", "cl_id_observed", "cl_label",
       "qualifier", "merge_decision", "libraries", "reason_or_note", "source_file", "source_sha256"],
      rows)

    # ---- 2) 另一语义：increment 库 entries 的 cl_status=kept_separate（库条目级；不在 unified 对齐表内）
    rows2 = []
    for p in INC:
        dd = json.load(open(p, encoding="utf-8"))
        for i, e in enumerate(dd.get("entries", [])):
            if e.get("cl_status") == "kept_separate":
                rows2.append([
                    os.path.basename(p), dd.get("library_id", ""), dd.get("version", ""),
                    i, e.get("class_name", ""), e.get("cl_id", ""), e.get("cl_label", ""),
                    "kept_separate", (e.get("cl_overlap_note") or "")[:600],
                    "in_unified_alignment_labels=NO", sha(p),
                ])
    w(f"{OUT}/01_KEPT_SEPARATE_OTHER_SENSE_INCREMENT.tsv",
      ["source_file", "library_id", "version", "entry_index", "class_name", "cl_id", "cl_label",
       "cl_status", "cl_overlap_note", "note", "source_sha256"],
      rows2)

    # ---- 3) 候选集 / A4 影响面
    cand = list(csv.DictReader(open(CAND, encoding="utf-8"), delimiter="\t"))
    pc = list(csv.DictReader(open(PC, encoding="utf-8"), delimiter="\t"))
    unif_keys = set(labs.keys())

    work = []
    cnt = collections.Counter()
    for i, r in enumerate(cand, 1):
        name = r["class_name"]
        plain = name.split("::")[-1]
        rec = labs.get(plain) or labs.get(name)
        if rec is None:
            st, cl, obs = "NOT_IN_UNIFIED_ALIGNMENT", "", ""
        else:
            st = rec.get("status") or ""
            cl = rec.get("cl_id") or ""
            obs = rec.get("cl_id_observed") or ""
        cnt[st] += 1
        work.append([i, name, plain, os.path.basename(r["source_lib"]), r["n_markers"],
                     "YES" if rec is not None else "NO", st, cl, obs, "YES"])
    w(f"{OUT}/04_CANDIDATE_UNIVERSE_WORKLIST.tsv",
      ["candidate_row", "class_name_as_in_CANDIDATE_SET", "plain_label_key", "source_library_file",
       "n_markers", "in_unified_alignment", "prod_alignment_status", "prod_cl_id",
       "cl_id_observed_in_alignment", "in_scope_for_eval_mapping"],
      work)

    # A4 受影响簇
    aff = []
    for r in pc:
        for arm, rawcol, stcol in (("kb", "kb_top_candidate", "kb_align_status"),
                                   ("baseline", "baseline_top1", "baseline_align_status")):
            if r.get(stcol) == "kept_separate":
                aff.append([arm, r["cluster"], r["n_cells"], r[rawcol],
                            r["truth_cl"], r["modal_author_label"], stcol])
    w(f"{OUT}/01_A4_AFFECTED_CLUSTERS.tsv",
      ["arm", "cluster", "n_labelled_cells", "top_candidate_label", "truth_cl",
       "modal_author_label", "align_status_col"],
      aff)

    # 计数表
    counts = []
    counts.append(["unified_alignment", "labels_total", len(labs), os.path.basename(UNIFIED)])
    for k, v in sorted(status.items()):
        counts.append(["unified_alignment", f"labels_status_{k}", v, os.path.basename(UNIFIED)])
    counts.append(["unified_alignment", "overlap_decisions_total", len(ov), os.path.basename(UNIFIED)])
    counts.append(["unified_alignment", "overlap_decisions_keep_separate",
                   sum(1 for o in ov if o.get("decision") == "keep_separate"), os.path.basename(UNIFIED)])
    counts.append(["unified_alignment", "labels_kept_separate",
                   status.get("kept_separate", 0), os.path.basename(UNIFIED)])
    counts.append(["unified_alignment", "labels_cl_id_null_total",
                   sum(1 for v in labs.values() if not v.get("cl_id")), os.path.basename(UNIFIED)])
    counts.append(["candidate_set", "candidate_rows_total", len(cand), os.path.basename(CAND)])
    for k, v in sorted(cnt.items()):
        counts.append(["candidate_set", f"candidate_rows_{k}", v, os.path.basename(CAND)])
    for arm in ("kb", "baseline", "tree_cnv2"):
        col = {"kb": "kb_align_status", "baseline": "baseline_align_status"}.get(arm)
        if col:
            n = sum(1 for r in pc if r.get(col) == "kept_separate")
            cells = sum(int(r["n_cells"]) for r in pc if r.get(col) == "kept_separate")
            counts.append(["a4_scoring", f"{arm}_clusters_top_candidate_kept_separate", n, os.path.basename(PC)])
            counts.append(["a4_scoring", f"{arm}_labelled_cells_in_those_clusters", cells, os.path.basename(PC)])
        else:
            counts.append(["a4_scoring", f"{arm}_clusters_top_candidate_kept_separate", 0,
                           os.path.basename(PC) + " (tree arm predicts CL ids directly; no label lookup)"])
    counts.append(["a4_scoring", "total_labelled_cells", sum(int(r["n_cells"]) for r in pc), os.path.basename(PC)])
    w(f"{OUT}/01_INVENTORY_COUNTS.tsv", ["scope", "item", "value", "source_file"], counts)

    print("[inventory] unified status:", dict(status))
    print("[inventory] kept_separate label rows:", status.get("kept_separate", 0))
    print("[inventory] candidate status:", dict(cnt))
    print("[inventory] affected clusters:", len(aff),
          "kb:", sum(1 for a in aff if a[0] == "kb"),
          "baseline:", sum(1 for a in aff if a[0] == "baseline"))
    print("[inventory] DONE")


if __name__ == "__main__":
    main()
