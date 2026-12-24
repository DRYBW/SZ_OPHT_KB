#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R13 KB-EVALMAP-LAND · step 2: build the blind review package (盲评包).

Writes blind_pack/ (a self-contained, A4-score-free package) and then computes its
MANIFEST_BLIND_PACK.sha256 BEFORE any reviewer is dispatched.  The package hash is
recorded first (blind_pack_OPENED_FIRST.txt) — per 03_ADJUDICATION_PLAN §2.2 "先记哈希再开看".

Blind safety (03_ADJUDICATION_PLAN §1): the package contains NO A4 per-cluster verdicts,
NO FIVE_CATEGORY counts, NO sensitivity readings, NO cluster numbers, NO "which rows were
predicted on A4".  Only: the 91-row candidate worklist, the 10-row A4 truth-side label table,
the unified-alignment records for the 79 labels, the rule excerpts, the 0.1 schema,
the CL term index, blank vote templates.

口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。
"""
import csv
import hashlib
import json
import os
import re
import shutil
import sys
import time

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PREV = "/mnt/D/EyeKB/plans/coord_20261222/cl_eval_mapping"
RUN = "/mnt/D/EyeKB/plans/p0_4_external_run"
OBO = "/mnt/D/OcularKB/ocularkb/rag/ontology/cl-base.obo"
UNIFIED = "/mnt/D/EyeKB/kb/markers/markers_cl_alignment_v2_unified.json"
PACK = os.path.join(OUT, "blind_pack")

sys.path.insert(0, "/mnt/D/EyeKB/plans/oss_check_20261019/scorer_guard_20261020")
from cl_cl_audit import load_cl, norm  # noqa: E402

ONTOLOGY_VERSION = ("cl/releases/2026-06-08|cl-base.obo|"
                    "c6274fb65cdf740b983a06b74cb678814249d7f8e580c2ec9de54bf204a2b1c7")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


# ---------------------------------------------------------------- spec excerpt
def build_spec_excerpt():
    """Verbatim §3 (columns), §4 (scoring relation, rule text only), §6 (known boundaries).
    Dropped: any sentence quoting A4 cluster counts / A4 readings (blind-safety)."""
    src = open(f"{PREV}/02_EVAL_MAPPING_SPEC_v0.1.md", encoding="utf-8").read().splitlines()
    # take line ranges by section headers
    def sect(start_pat, end_pat):
        out, on = [], False
        for ln in src:
            if re.match(start_pat, ln):
                on = True
            elif on and re.match(end_pat, ln):
                break
            if on:
                out.append(ln)
        return out

    s3 = sect(r"^## 3\. ", r"^## 4\. ")
    s4 = sect(r"^## 4\. ", r"^## 5\. ")
    s6 = sect(r"^## 6\. ", r"^## 7\. ")
    # blind-safety trims inside §4: drop the sentences that quote A4 cluster outcomes
    trimmed = []
    for ln in s4:
        if "A4 当前 4 个" in ln or "把已有 `epithelial cell` 判定的 3 个簇" in ln:
            continue
        if "A4 上出现的" in ln or "对 A4 现有读数" in ln:
            continue
        if ln.startswith("树的") or "树臂在 A4 上" in ln or "基线臂会随映射件变化" in ln:
            continue
        trimmed.append(ln)
    head = [
        "# 02_EVAL_MAPPING_SPEC 摘录（盲评用）",
        "",
        "本件为 `/mnt/D/EyeKB/plans/coord_20261222/cl_eval_mapping/02_EVAL_MAPPING_SPEC_v0.1.md` 的节选（§3、§4、§6）。",
        "**已删去的句子**：任何引用 A4 卷簇号/得分/A4 读数影响的句子（盲法要求）。规则本体逐字保留。",
        "唯一权威定义以 `02_EVAL_MAPPING_SPEC_v0.1.md §4` 为准；这里给的是同一段文字，仅作盲评包内引用。",
        "",
    ]
    return "\n".join(head + s3 + trimmed + s6)


def build_plan_excerpt():
    src = open(f"{PREV}/03_ADJUDICATION_PLAN_v0.1.md", encoding="utf-8").read().splitlines()

    def sect(start_pat, end_pat):
        out, on = [], False
        for ln in src:
            if re.match(start_pat, ln):
                on = True
            elif on and re.match(end_pat, ln):
                break
            if on:
                out.append(ln)
        return out

    s2 = sect(r"^## 2\. ", r"^## 3\. ")
    s3 = sect(r"^## 3\. ", r"^## 4\. ")
    s4 = sect(r"^## 4\. ", r"^## 5\. ")
    s6 = sect(r"^## 6\. ", r"^## 7\. ")
    head = [
        "# 03_ADJUDICATION_PLAN 摘录（盲评用）",
        "",
        "本件为 `/mnt/D/EyeKB/plans/coord_20261222/cl_eval_mapping/03_ADJUDICATION_PLAN_v0.1.md` 的 §2/§3/§4/§6 节选。",
        "审定者必读：§3 单票判法、§4 票型与一致判定。",
        "",
    ]
    return "\n".join(head + s2 + s3 + s4 + s6)


BLIND_README = """# 盲评包（blind review package）· R13 KB-EVALMAP-LAND

口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

## 你在这干什么

你是**独立审定者**（reviewer）。你要对下面两类条目**各自独立地**回答同一个问题：

> 在**当前冻结的 CL 版本**（`cl/releases/2026-06-08`，`cl-base.obo`，见下）与本包 `04_SPEC_EXCERPT.md` §4 的规则下，
> 这个**生产标签**有没有**可接受的规范概念（CL 术语）**？有 → 给出 CL 号；没有 → 留空。

1. **候选侧 91 行**（`01_CANDIDATE_WORKLIST.tsv`）：生产候选集的每个 `production_label_key`
   → 你的 `evaluation_cl_id`。
2. **真值侧 10 行**（`02_TRUTH_SIDE_LABELS_A4.tsv`）：外部卷 A4 的作者标签 10 个
   → 同样给 `evaluation_cl_id`（这 10 个标签来自 A4 卷的作者注释词表；现存的 `cl_id` 只是"现行真值映射"的
   参考值，你可以确认也可以否决，判法规则与候选侧**完全相同**）。

## 你能读什么（白名单，只读）

- 本包全部文件：`01_CANDIDATE_WORKLIST.tsv`、`02_TRUTH_SIDE_LABELS_A4.tsv`、`03_ALIGNMENT_RECORDS.tsv`、
  `04_SPEC_EXCERPT.md`、`05_ADJUDICATION_RULES_EXCERPT.md`、`06_SCHEMA_v0.1.json`、`07_CL_TERMS_INDEX.tsv`、
  `templates/`。
- 冻结 OBO（只读）：`/mnt/D/OcularKB/ocularkb/rag/ontology/cl-base.obo`
  （sha256 `c6274fb65cdf740b983a06b74cb678814249d7f8e580c2ec9de54bf204a2b1c7`；
  3335 个非废弃 term；可查 `name:` / `synonym:` / `is_a:` 父链）。
- 本包 `07_CL_TERMS_INDEX.tsv` 是上面 OBO 的机械抽取（`cl_id / name / synonyms / parents`），可用来做精确匹配。
  默认以 OBO 原件为准；索引只作检索便利。

## 你不能读（盲法红线）

**禁止**打开/检索任何含 A4 卷评测结果的文件，例如（不限于）：
`/mnt/D/EyeKB/plans/p0_4_external_run/08_score/*`、`.../09_report/*`、
`/mnt/D/EyeKB/plans/coord_20261222/cl_eval_mapping/00_README.md` 与 `05_*`、
`/mnt/D/EyeKB/plans/coord_20261222/evalmap_land/` 下除 `blind_pack/` 之外的一切文件、
以及任何名字含 `PER_CLUSTER` / `FIVE_CATEGORY` / `SENSITIVITY` 的文件。

理由：审定必须**不知道各条对 A4 得分的影响**（`05_ADJUDICATION_RULES_EXCERPT.md §2`）。

## 判法（受控词表，写死）

每行必须给：`evaluation_cl_id`（CL 号或空串）、`derivation_rule`、`mapping_evidence`、`adjudication_note_id`、`reviewer_id`。

`derivation_rule` ∈ {`identity_carry`, `name_exact`, `synonym_exact`, `parent_term_review`, `none`}：

- `identity_carry`：表里已给的 `prod_cl_id`（生产对齐件当前给出的 CL 号）非空；你在冻结 OBO 里复核该号可解析，
  且其 preferred name 或某条 synonym 与该标签**语义相符**（大小写/复数/常见缩写按你的判断）→ 沿用该号。
- `name_exact`：标签字符串（去库前缀后）逐字等于候选标签的 preferred name（大小写/复数按常规归一）→ 给出该 CL 号。
- `synonym_exact`：标签逐字等于冻结 OBO 的某条 EXACT synonym → 给出该 CL 号（仅作「标签→CL 号」取证，**不得**用于判父子）。
- `parent_term_review`：生产层为了保分层而 withhold 键的行（`prod_alignment_status=kept_separate`）：
  判该标签**自身概念**是否对应某一规范 CL 术语；是 → 给出该 CL 号。
  **不得**用「它是三个 layer 标签的父，所以给更粗的术语」这种推理（外审否掉的方向）；
  要判的是「这个标签自己对应哪个 CL 概念」。
- `none`：冻结版本下没有可接受的规范概念 → `evaluation_cl_id` 留空。

**禁用的依据**（`04_SPEC_EXCERPT.md §4.2` 一致）：
CL accession 数字前缀、名称/字符串相似（不算证据链的替代）、同义词命中当层级、共享祖先、
`part_of`/`has_part`/`develops_from`/`overlaps` 等非 `is_a` 边、**任何 A4 结果/簇号/得分**。
你也**不得**因为"某个生产标签已有一个 CL 号"就无条件沿用——必须复核该号仍可解析且与标签相符。

`mapping_evidence` 每行**非空**，形如：
`<证据类型> | source: cl-base.obo(2026-06-08) <cl_id> <name> | syn:"<syn>" | <评审记录号>`。
`adjudication_note_id` 用 `RV-<你的 reviewer_id>-<行号>`（候选行号用 `candidate_row`；真值行用 `T01..T10`）。
`reviewer_id` = 你被指派的名字（见任务）。

## 你要交的两个文件（TSV，制表符分隔，带表头，**UTF-8 无 BOM**）

写入本包 `votes/` 目录，文件名必须与你被指派的名字一致：

- `votes/votes_candidates_<你的 reviewer_id>.tsv` —— 表头：
  `production_label_key	evaluation_cl_id	derivation_rule	mapping_evidence	adjudication_note_id	reviewer_id`
  必须**恰好 91 行数据**，`production_label_key` 取 `01_CANDIDATE_WORKLIST.tsv` 的
  **`class_name_as_in_CANDIDATE_SET` 列**（91 个唯一键；不要用会重复的 `plain_label_key`）。
- `votes/votes_truth_<你的 reviewer_id>.tsv` —— 同表头列，但第一列写
  `02_TRUTH_SIDE_LABELS_A4.tsv` 的 `label`（10 个）；**恰好 10 行数据**。

另外写一份 `votes/attestation_<你的 reviewer_id>.md`：一句话声明 + 你实际打开过的文件路径清单
（例如「我只读了 blind_pack 内文件与 cl-base.obo；未读任何 A4 评分文件」）。

## 独立性

- 不要读取任何其他人的票表（`votes/` 下除你自己两个文件以外的任何文件）。
- 不要修改本包内除 `votes/` 下你自己的三个文件之外的任何文件。
- 若某行的证据你认为不足以定案，仍然要投票（留空 + `derivation_rule=none` 也是一种投票）；**不要留空行、不要写 pending**。

## 提示（不改变判法，只是工程便利）

- `06_SCHEMA_v0.1.json` 是列定义与受控词表的机器可读版。
- 79 行 `prod_alignment_status=mapped`：可先批量做「`prod_cl_id` 是否在 OBO 可解析 + name/syn 是否相符」的机械核对，
  相符的走 `identity_carry`；**不相符的（缩写、复形、复合名、layer 标签等）请逐条自己判**，不要放行成 identity。
- 12 行需要实质性判断：`no_match` 2 行、`kept_separate` 1 行、`NOT_IN_UNIFIED_ALIGNMENT` 9 行
  （`03_ALIGNMENT_RECORDS.tsv` 只有那 79 个在统一对齐件里的标签的记录；9 个无记录是正常的）。
- 9 个 `NOT_IN_UNIFIED_ALIGNMENT` 行**同样必须逐行投票**，不许跳过。
"""


def main():
    os.makedirs(f"{PACK}/votes", exist_ok=True)
    os.makedirs(f"{PACK}/templates", exist_ok=True)

    # 01 candidate worklist (copy)
    shutil.copyfile(f"{PREV}/04_CANDIDATE_UNIVERSE_WORKLIST.tsv",
                    f"{PACK}/01_CANDIDATE_WORKLIST.tsv")
    wl = list(csv.DictReader(open(f"{PACK}/01_CANDIDATE_WORKLIST.tsv", encoding="utf-8"),
                             delimiter="\t"))
    assert len(wl) == 91
    assert len({r["class_name_as_in_CANDIDATE_SET"] for r in wl}) == 91

    # 02 truth-side labels (10 rows from LABEL_MAP_A4_v1.tsv, with truth-row id)
    lm = list(csv.DictReader(open(f"{RUN}/08_score/LABEL_MAP_A4_v1.tsv", encoding="utf-8"),
                             delimiter="\t"))
    assert len(lm) == 10
    with open(f"{PACK}/02_TRUTH_SIDE_LABELS_A4.tsv", "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f, delimiter="\t", lineterminator="\n")
        wr.writerow(["truth_row"] + list(lm[0].keys()))
        for i, r in enumerate(lm, 1):
            wr.writerow([f"T{i:02d}"] + [r[k] for k in lm[0].keys()])

    # 03 unified alignment records (79 labels) — allowed input per plan §1
    lab = json.load(open(UNIFIED, encoding="utf-8"))["labels"]
    with open(f"{PACK}/03_ALIGNMENT_RECORDS.tsv", "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f, delimiter="\t", lineterminator="\n")
        wr.writerow(["plain_label_key", "status", "cl_id", "cl_label", "reason", "qualifier",
                     "libraries", "merge_decision", "cl_id_observed"])
        for k, v in lab.items():
            wr.writerow([k, v.get("status") or "", v.get("cl_id") or "", v.get("cl_label") or "",
                         v.get("reason") or "", v.get("qualifier") or "",
                         ",".join(v.get("libraries") or []), v.get("merge_decision") or "",
                         v.get("cl_id_observed") or ""])

    # 04/05 rule excerpts
    open(f"{PACK}/04_SPEC_EXCERPT.md", "w", encoding="utf-8").write(build_spec_excerpt())
    open(f"{PACK}/05_ADJUDICATION_RULES_EXCERPT.md", "w", encoding="utf-8").write(build_plan_excerpt())
    shutil.copyfile(f"{PREV}/02b_EVAL_MAPPING_SCHEMA_v0.1.json", f"{PACK}/06_SCHEMA_v0.1.json")

    # 07 CL term index (mechanical extract of the frozen OBO)
    terms = load_cl(OBO)
    with open(f"{PACK}/07_CL_TERMS_INDEX.tsv", "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f, delimiter="\t", lineterminator="\n")
        wr.writerow(["cl_id", "name", "synonyms", "parents"])
        for cid, c in sorted(terms.items()):
            wr.writerow([cid, c["name"] or "", "|".join(c["syn"]), "|".join(c["parents"])])

    # templates
    hdr = ["production_label_key", "evaluation_cl_id", "derivation_rule", "mapping_evidence",
           "adjudication_note_id", "reviewer_id"]
    with open(f"{PACK}/templates/votes_candidates_TEMPLATE.tsv", "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f, delimiter="\t", lineterminator="\n")
        wr.writerow(hdr)
        for r in wl:
            wr.writerow([r["class_name_as_in_CANDIDATE_SET"], "", "", "", "", ""])
    with open(f"{PACK}/templates/votes_truth_TEMPLATE.tsv", "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f, delimiter="\t", lineterminator="\n")
        wr.writerow(hdr)
        for r in lm:
            wr.writerow([r["label"], "", "", "", "", ""])

    open(f"{PACK}/README_blind_pack.md", "w", encoding="utf-8").write(BLIND_README)

    # ---------- freeze the package: MANIFEST + package hash, recorded BEFORE any reviewer opens it
    man = os.path.join(PACK, "MANIFEST_BLIND_PACK.sha256")
    if os.path.exists(man):
        os.remove(man)
    entries = []
    for root, dirs, files in os.walk(PACK):
        dirs.sort()
        for fn in sorted(files):
            p = os.path.join(root, fn)
            if p == man:
                continue
            entries.append(f"{sha(p)}  {os.path.relpath(p, PACK)}")
    with open(man, "w", encoding="utf-8") as f:
        f.write("# blind package frozen before reviewer dispatch; cwd = blind_pack/\n")
        f.write("# votes/ is empty at freeze time; reviewer outputs are NOT covered by this manifest\n")
        for e in entries:
            f.write(e + "\n")
    pack_hash = sha(man)
    with open(os.path.join(OUT, "checks", "blind_pack_hash.txt"), "w", encoding="utf-8") as f:
        f.write(f"frozen_at            : {time.strftime('%Y-%m-%dT%H:%M:%S%z')}\n")
        f.write(f"manifest_file        : blind_pack/MANIFEST_BLIND_PACK.sha256\n")
        f.write(f"manifest_sha256      : {pack_hash}\n")
        f.write(f"manifest_entries     : {len(entries)}\n")
        f.write(f"ontology_version     : {ONTOLOGY_VERSION}\n")
        f.write("note                 : hash recorded BEFORE any reviewer was dispatched (plan §2.2)\n")
    print(f"[blind_pack] built {len(entries)} files; manifest sha256 = {pack_hash}")


if __name__ == "__main__":
    main()
