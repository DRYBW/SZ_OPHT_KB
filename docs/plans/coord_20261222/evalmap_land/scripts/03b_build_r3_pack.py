#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R13 KB-EVALMAP-LAND · step 3b: package the anonymised disagreement request for the third
(anonymous) adjudicator R3, and record its hash before dispatch.

R3 sees: row_id, label, library, option A / option B (CL id or "no acceptable mapping"), and the
two evidence strings **scrubbed of reviewer identities** (RV-XX). It does NOT see who voted what.

口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。
"""
import hashlib
import os
import shutil
import time

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R3 = os.path.join(OUT, "r3_pack")

README = """# R3 匿名裁定包 · R13 KB-EVALMAP-LAND

口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

## 你是谁 / 你在干什么

你是**第三名匿名裁定者（R3）**。两名初审审定者对下面 3 行给出了不同结论（每行的两个方案已匿名化为
**option A** 与 **option B**，你看不到任何审定者身份）。请逐行裁定：在**冻结 CL 版本**
（`cl/releases/2026-06-08`，`/mnt/D/OcularKB/ocularkb/rag/ontology/cl-base.obo`，
sha256 `c6274fb65cdf740b983a06b74cb678814249d7f8e580c2ec9de54bf204a2b1c7`）与
`blind_pack/04_SPEC_EXCERPT.md §4` 的规则下，这一行应当取哪个 `evaluation_cl_id`。

## 你只能选这五个结果（写死）

| decision 值 | 含义 | chosen_cl_id |
|---|---|---|
| `equals_A` | 采纳 option A | A 的 CL 号（若 A 是"无可接受映射"则用 `no_acceptable_mapping`） |
| `equals_B` | 采纳 option B | B 的 CL 号 |
| `third_cl_id` | 两案都不对，你给第三号 | 你给的 CL 号（必须能在冻结 OBO 解析） |
| `no_acceptable_mapping` | 冻结版本下无可接受规范概念 | 留空 |
| `unresolved` | 你无法裁出结论（例如认为必须升级 CL 版本才可能定） | 留空 |

**不能选"再讨论"**。`unresolved` 只在确实裁不出时用；它会让该行在评分时按 unmappable 处理（fail-closed）。

## 判定规则（与初审同一套）

- 只看**标签自身概念**对应哪个 CL 术语；**不得**用「它是别的标签的父、所以给更粗的术语」这类推理。
- 禁止依据：CL accession 数字前缀、名称/字符串相似、同义词命中当层级、共享祖先、
  `part_of`/`has_part`/`develops_from`/`overlaps` 等非 `is_a` 边、任何 A4 卷的簇号/得分/命中信息。
- **禁止读取**任何 A4 评测结果文件（`/mnt/D/EyeKB/plans/p0_4_external_run/08_score/*`、`09_report/*`、
  `coord_20261222/cl_eval_mapping/00_README.md` 与 `05_*`、`evalmap_land/` 下除 `blind_pack/` 与 `r3_pack/`
  之外的一切文件）；也不要读 `blind_pack/votes/` 下任何文件。
- 允许读：本 `r3_pack/` 内全部文件 + `blind_pack/README_blind_pack.md`、`blind_pack/04_SPEC_EXCERPT.md`、
  `blind_pack/05_ADJUDICATION_RULES_EXCERPT.md`、`blind_pack/06_SCHEMA_v0.1.json`、
  `blind_pack/07_CL_TERMS_INDEX.tsv`、以及只读 OBO 本体文件。

## 你要交的文件（TSV，UTF-8 无 BOM，制表符分隔，带表头）

`/mnt/D/EyeKB/plans/coord_20261222/evalmap_land/r3_pack/r3_decisions.tsv`

列（**正好 3 行数据**，row_id = D01/D02/D03，顺序不限但三行都要有）：

`row_id	production_label_key	decision	chosen_cl_id	r3_evidence	adjudicator_id`

- `adjudicator_id` 全填 `R3`。
- `r3_evidence` 每行**非空**：写明你在冻结 OBO 里查到了什么（术语名 / 同义词 / 语义判断），以及为什么选它。
- 若选 `third_cl_id`，`chosen_cl_id` 必须能在冻结 OBO 解析。

另写 `r3_pack/attestation_R3.md`：声明 + 你实际打开过的文件路径清单 + 一行「未读任何 A4 评分文件、未读初审票表」。

## 关键提醒（不改变规则）

这是一个"**解剖结构/血管段名 vs 细胞类型术语**"的分歧，逐行判：
该生产标签的**细胞身份**是否唯一确定到冻结版本里的某个规范 CL 术语。
判"无可接受规范概念映射"是允许的结论；判"可取某个较粗的细胞类型术语"也是允许的结论。
请只依据 OBO 事实（术语 preferred name、EXACT synonym、`is_a` 父链）与**标签自身**的语义，
不要借助任何 A4 卷的评测信息。
"""

TPL = ("row_id\tproduction_label_key\tdecision\tchosen_cl_id\tr3_evidence\tadjudicator_id\n"
       "D01\tartery_choroid\t\t\t\t\n"
       "D02\tchoriocapillaris\t\t\t\t\n"
       "D03\tvein_choroid\t\t\t\t\n")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    os.makedirs(R3, exist_ok=True)
    shutil.copyfile(f"{OUT}/checks/R3_REQUEST_candidates.tsv", f"{R3}/R3_REQUEST_candidates.tsv")
    open(f"{R3}/README_R3.md", "w", encoding="utf-8").write(README)
    open(f"{R3}/R3_DECISION_TEMPLATE.tsv", "w", encoding="utf-8").write(TPL)
    man = f"{R3}/MANIFEST_R3.sha256"
    if os.path.exists(man):
        os.remove(man)
    entries = []
    for fn in sorted(os.listdir(R3)):
        p = os.path.join(R3, fn)
        if p == man or os.path.isdir(p):
            continue
        entries.append(f"{sha(p)}  {fn}")
    open(man, "w", encoding="utf-8").write(
        "# R3 package frozen before dispatch (cwd = r3_pack/)\n" + "\n".join(entries) + "\n")
    h = sha(man)
    with open(f"{OUT}/checks/r3_pack_hash.txt", "w", encoding="utf-8") as f:
        f.write(f"frozen_at        : {time.strftime('%Y-%m-%dT%H:%M:%S%z')}\n")
        f.write(f"manifest_entries : {len(entries)}\n")
        f.write(f"manifest_sha256  : {h}\n")
    print("[r3_pack] built; manifest sha256 =", h)


if __name__ == "__main__":
    main()
