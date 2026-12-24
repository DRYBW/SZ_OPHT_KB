口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# REPORT · KB-RULING-Q1Q3 · 证据面定位收束 + 扩搜 No-Go 冻结 — 报告（2026-12-24，卡 t_3a75bcce）

- 卡：`t_3a75bcce`（assignee=AGENT_ROLE，board=pi-briefing）｜产物根：`/mnt/D/EyeKB/plans/coord_20261224/KB_RULING_Q1Q3/`
- 任务书：`/mnt/D/EyeKB/plans/coord_20261224/BRIEF_KB_RULING_Q1Q3_20261224.md`
- 上游裁决：`/mnt/D/EyeKB/plans/coord_20261224/DECISION_RECORD_20261224_qwen_kb_decisions.md`（qwen3.8-max thinking=max，12-24 回稿：**Q1 = A、Q3 = A**；Q2 = B 由另一卡 `KB-B1-BOUNDARY` 承接，本卡不落 Q2）
- 性质：**文档收束件 + 禁词扫描**。全程只读数据；**未改** `kb/`；**未改** repo 生产码；**未改**任何冻结主表/归档件；
  **未重算**任何模型/统计（全部数字逐字引自既有报告）。

---

## 0. 一页结论

1. **Q1（段落级证据面定位）落地 = 定死降级为「来源追溯与证据导航资源（source-traceability and evidence-navigation resource）」**。
   产物 `q1_evidence_closeout.md`：收录 qwen 英文原句（§1）、从原句拆出的摘要句/图注句（§2，不改数字）、
   必须披露数字 7 条（100/100 可定位、修前/修后 Direct 均 0/100、原抽样 30/100 无文字、1/25=4.0% CP 0.10–20.35、
   1/70=1.4% CP 0.04–7.70、若提工程修复给 41/41 与 86/86、C-16 上界案例为检索漏检不作当前通道支持证据）、
   禁写清单（不复述字面，按 BANNED v3 行号）、不再投入与未来工作边界、反证条件（Direct ≥25% 且 95% CI 下限 ≥15%）。
2. **声明边界表升版（v2 原件一字未动）**：`CLAIMS_v3.tsv`（54 携带 + 14 新增/修订 = 68 行）、
   `BANNED_PHRASES_v3.tsv`（51 携带 + 17 新增 = 68 行，BANNED 40 / QUALIFY 28）、
   `REVISION_MAP_v2_to_v3.md`（逐行：改哪条 / 依据哪句 / 自审勾，含 v2 sha 登记）。
3. **Q3（扩搜 No-Go）落地 = 照 No-Go 执行**：`STOP_EXPANSION_RULE_20261224.md`（合格候选 = 0；截止 2026-12-30 23:59；
   到期无合格 → 落 `STOP_EXPANSION` 标记件并转收束版；截止前不得启动 C08 Tabula Sapiens Eye 亚集；
   任何新任务需项目负责人书面豁免；不投入新算力）+ 冻结候选表副本 `EXTCOHORT_CANDIDATES_FROZEN_20261224.tsv`
   （原样复制，sha 与源件同值 `ed68d28b…`）。
4. **禁词扫描（自检）**：`scan_banned_v3.py q1_evidence_closeout.md` → **BANNED_hits = 0**（rc=0）；
   QUALIFY_hits = 26（均为披露数字/定位术语的限定提示，非违规；逐条已带限定语）。
5. **口径**：本卡未改任何口径；未新增「可写」放宽项，C57/C65/C67 均为收紧；所有数字逐字引自源件（§3 引数溯源）。

---

## 1. 交付文件清单

| 文件 | 内容 | 字节 |
|---|---|---:|
| `q1_evidence_closeout.md` | Q1 定死收束件：qwen 英文原句 + 摘要/图注句 + 必须披露数字 + 禁写清单 + 不再投入 + 反证条件 + 引数溯源 + 局限 | 10,731 |
| `CLAIMS_v3.tsv` | 三栏表 v3（68 行 = v2 携带 54 + 新增/修订 14；11 列 = v2 七列 + source/v3_action/supersedes/superseded_by） | 58,168 |
| `BANNED_PHRASES_v3.tsv` | 禁写/需限定词表 v3（68 行 = v2 携带 51 + 新增 17；11 列 = v2 八列 + source/v3_action/supersedes） | 19,313 |
| `REVISION_MAP_v2_to_v3.md` | 逐行修订映射（14 条 CLAIMS + 17 条 BANNED/QUALIFY）+ v2 sha 登记 + 自审勾 | 11,653 |
| `STOP_EXPANSION_RULE_20261224.md` | Q3 停止规则 R1–R8 + 反证条件六条 + 冻结候选表副本信息 + 引数溯源 + 局限 | 7,708 |
| `EXTCOHORT_CANDIDATES_FROZEN_20261224.tsv` | EXTCOHORT_SCOUT 候选表原样复制（13 行；与源件 `cmp` 逐字节相同） | 10,294 |
| `REPORT_KB_RULING_Q1Q3_20261224.md` | 本报告 | — |
| `scripts/build_v3_tables.py` | 生成两张 v3 TSV（幂等；断言 v2 sha、携带行逐字节不变、id 唯一、无 tab/换行） | 29,999 |
| `scripts/scan_banned_v3.py` | 禁词扫描器 v3（对 v2 版仅 3 处差异：表指向 v3、skip 名单、`--table`；rc 语义不变） | 4,436 |
| `scripts/03_make_manifest.py` | 生成 `MANIFEST.sha256`（排除自身） | 1,213 |
| `MANIFEST.sha256` | 本目录全量产物的 sha256（`sha256sum -c` 可验） | — |

### 1.1 交付件 sha256（生成时刻实测）

| 文件 | sha256 |
|---|---|
| `q1_evidence_closeout.md` | `fe34005be3363a0b7b2a60d14db74896d2dcc51fb6d27a6d1707bed4cf58422c` |
| `CLAIMS_v3.tsv` | `3347f64239fd36676011f079cc3eab6cabd5177c9ddaef3ba2df3409b97b5359` |
| `BANNED_PHRASES_v3.tsv` | `782645a0a433cc1bd01438237eba21dcd5d44462114d0985a0118b0e52fd896c` |
| `REVISION_MAP_v2_to_v3.md` | `0087d4480975872d40031706f06aa3bf6312927d1631fa239f3d0035822d2e8d` |
| `STOP_EXPANSION_RULE_20261224.md` | `4622ba2751e60a41a29decaadabe0b318b3a5772464cddbbb5633837f5204fd3` |
| `EXTCOHORT_CANDIDATES_FROZEN_20261224.tsv` | `ed68d28b76ce45dd2401eea72cf538ca9e27c4014ce0f7f0315b800813d64c27` |
| `scripts/build_v3_tables.py` | `52727f6b471d85aa4f5107cc1e6416f5a3d4b58014a8a03319f7a84f9f4b889d` |
| `scripts/scan_banned_v3.py` | `22eb1d9ddc3f719f3a6bc5b6518300fe9e3552bb1ad55370e046610e56473adb` |
| `scripts/03_make_manifest.py` | 见 `MANIFEST.sha256`（本报告先于 manifest 落盘，其自身 sha 亦见 manifest） |
| 本报告 | 见 `MANIFEST.sha256` |

> `MANIFEST.sha256` 覆盖上表除它自身外的全部文件（含本报告）；`sha256sum -c MANIFEST.sha256` 的实测输出留在卡面完成 comment，不另写入被哈希目录。

---

## 2. 自检（5 项）

### 2.1 v2 原件未动（sha 登记 + 前后一致）

| 文件 | sha256（建表前 = 建表后；脚本断言） |
|---|---|
| `coord_20261223/CLAIM_BOUNDARY/CLAIMS_v2.tsv` | `edf64d517eaec48cabe27864853d85fbc93f5f33dfb4c5c07938b91a3fc6af2f` |
| `coord_20261223/CLAIM_BOUNDARY/BANNED_PHRASES.tsv` | `a3e21f126d882430cc74c3c6b8cd88080b2266b0d3de50ec09ea3372c2c8d743` |
| `coord_20261223/CLAIM_BOUNDARY/REPORT_CLAIM_BOUNDARY_20261223.md` | `fed21008aef0eaaee2bc12019c4fe96d63523bee343f132604482a98d3e2c822` |

- v3 携带行：CLAIMS 54 行、BANNED 51 行的原列与 v2 **逐字节相同**（`build_v3_tables.py` 打印 `ASSERT carried rows byte-identical: OK`）。
- 修订不改原件：C63/C64/C65 是**新行**（`supersedes` = C35/C36/C37），v2 原行在 v3 中保留且 `superseded_by` 标注。

### 2.2 数字与源件逐字一致

- q1_evidence_closeout 的 7 条必须披露数字与 §3 引数表中每一项都给出源件 + 节/表；逐字核对见 §3。
- 未出现任何本卡自算的新数字；上限诊断的区间、分母、目标总体全部照引（1/25 CP 0.10–20.35；1/70 CP 0.04–7.70；30/100；41/41；86/86）。

### 2.3 禁词扫描（本卡新增扫描器的实测）

```
$ /usr/bin/python3 scripts/scan_banned_v3.py q1_evidence_closeout.md
files_scanned=1  BANNED_hits=0  QUALIFY_hits=26   (rc=0)
```

- **BANNED = 0**：本件写作上**不复述禁写字面**，禁写项按 `BANNED_PHRASES_v3.tsv` 行号（B01–B06、B25–B28、B36–B40）+ 语义描述列出，故无需动用规则例外。
- **规则例外登记（备用）**：若文档按字面复述禁写词（如「不写 X」的否定句），扫描器按字面匹配必然命中——属规则例外、非违规
  （v2 报告 `REPORT_CLAIM_BOUNDARY_20261223.md` §2 已登记此用法纪律）。本件不需要该例外。
- **QUALIFY = 26（只提示、不影响 rc）**：命中模式为披露数字本身（`0/100`、`1/25`、`1/70`、`30/100`、`41/41`、`86/86`、`C-16`）
  与定位术语（`来源追溯与证据导航资源`）；每处都带足限定语（分母 / 区间 / 补充扫描 / 检索漏检 / 中英并用）。
- 过程中实测到并修掉的一条：§5 引用 qwen 原话里的强调词命中 B35（zh `唯一`，BANNED）→ 改为不照录该强调词并注明原文出处，重扫 BANNED=0。

### 2.4 未改 kb/、未改 repo 生产码、未改任何冻结件

- 本卡写盘**只发生在** `/mnt/D/EyeKB/plans/coord_20261224/KB_RULING_Q1Q3/` 下（上表 10 个文件）；
- 未对 `kb/`、repo 生产码、`CN_V4_CANDIDATE_ARCHIVE_20261223` 等冻结件执行任何写操作；
- 上游只读件见证：v2 两件 + 候选表源件的 sha 与 12-23 登记值一致（§2.1；候选表 `cmp` 相同）。

### 2.5 零重算

- 未跑任何统计/模型/评分；未下载任何数据；未改任何口径。
- `scripts/build_v3_tables.py` 只做「读 v2 → 追加行 → 写 v3」；`scan_banned_v3.py` 只做文本匹配；`03_make_manifest.py` 只算 sha256。

---

## 3. 引数溯源（数字 / 判词 → 源件 → 节/表）

| 数字 / 判词 | 源件 | 定位 |
|---|---|---|
| 修后 100/100 可定位（空白归一化；raw 88/100） | `coord_20261223/PARA_RETEST/REPORT_KB_PARA_RETEST_20261223.md` | §4.3 表；§6.6 |
| Direct 0/100（修前/修后）；McNemar p=1.0 | 同上 | §3.2 表；§4.3 修复贡献段 |
| 原抽样 30/100 未返回段落文字；70/100 返回文字 | 同上 | §3.1 表 |
| 1/25 = 4.0%（95% CP 0.10–20.35） | 同上 | §2.1 |
| 1/70 = 1.4%（95% CP 0.04–7.70） | 同上 | §2.2（补充扫描） |
| C-16（MUC4 / conjunctival epithelial cell / PMID 33865984；B1a 检索漏检） | 同上 | §2.1 末段 |
| 41/41 回归一致 | `coord_20261223/EVIDCH_FIX/REPORT_KB_EVIDCH_FIX_20261223.md` | §0；`post/run_gates_POST.log:14` |
| 86/86 回归全等 | 同上；`PARA_RETEST` §1 | EVIDCH_FIX §0；PARA_RETEST §1（`OLD_REPRO_CHECK.json`） |
| H-panel 旧 51/100（CP [40.8%, 61.1%]）→ 新 100/100；空段落率 23.9%（22/92）→ 0/100 | `PARA_RETEST` | §4.3 表；§3.1 表 |
| 定位句 / 不再投入 / 反证条件（Direct ≥25% 且 95% CI 下限 ≥15%） | `coord_20261224/DECISION_RECORD_20261224_qwen_kb_decisions.md` | §Q1 |
| 合格候选 = 0；13 候选（12 NO + 1 BORDERLINE）；C08 = CONDITIONAL_WEAK | `coord_20261223/EXTCOHORT_SCOUT/REPORT_EXTCOHORT_SCOUT_20261223.md` | §0、§3 表、§4 |
| No-Go 原文（第一周结束仍无合格 ⇒ 停止扩搜 / 收束版 / 不凑第二份正向验证） | `coord_20261223/REVIEWER_LLM/OUT_CNV4_RULING_20261223.md` | §6.4「Go / No-Go」第 395–398 行 |
| 12-30 23:59 截止；不启动 C08 亚集；书面豁免；不投入新算力；反证条件六条 | `DECISION_RECORD_20261224` | §Q3 |
| 候选表冻结副本 sha `ed68d28b…`（= 源件） | `coord_20261223/EXTCOHORT_SCOUT/EXTCOHORT_CANDIDATES_20261223.tsv` | 本卡实测 `sha256sum` + `cmp`（§5） |

---

## 4. 复算 / 校验入口

```bash
cd /mnt/D/EyeKB/plans/coord_20261224/KB_RULING_Q1Q3
/usr/bin/python3 scripts/build_v3_tables.py                          # 重建两张 v3 TSV（幂等）
/usr/bin/python3 scripts/scan_banned_v3.py q1_evidence_closeout.md    # 期望 BANNED_hits=0, rc=0
/usr/bin/python3 scripts/03_make_manifest.py                          # 最后生成 MANIFEST.sha256
sha256sum -c MANIFEST.sha256                                         # cwd 必须在本目录
cmp EXTCOHORT_CANDIDATES_FROZEN_20261224.tsv \
    /mnt/D/EyeKB/plans/coord_20261223/EXTCOHORT_SCOUT/EXTCOHORT_CANDIDATES_20261223.tsv && echo IDENTICAL
sha256sum /mnt/D/EyeKB/plans/coord_20261223/CLAIM_BOUNDARY/CLAIMS_v2.tsv \
          /mnt/D/EyeKB/plans/coord_20261223/CLAIM_BOUNDARY/BANNED_PHRASES.tsv   # 与 §2.1 登记值比对
```

---

## 5. 边界与限制（如实登记）

1. **文档件，零重算**：本卡不产生新读数；所有数字来自 PARA_RETEST / EVIDCH_FIX / EXTCOHORT_SCOUT / REVIEWER_LLM 裁决，若上游改版须重生成。
2. **qwen 是外部裁决意见**：Q1/Q3 的定位与 No-Go 由 qwen3.8-max 依送审材料判（DECISION_RECORD §0 已声明性质），本卡只落地，不替代新的外审。
3. **英文措辞为 qwen 原句逐字**（§1），摘要句/图注句只做句号处拆分，未改任何数字、区间或限定词；若投稿后期刊要求缩短，须保留 0/100 与上限诊断，不得只留 100/100。
4. **禁止字面复述的代价**：`q1_evidence_closeout.md` §4 禁写清单按行号 + 语义描述列出（不复述字面），若需逐字查禁用句请直接开 `BANNED_PHRASES_v3.tsv` 对应行。
5. **QUALIFY 不判正文**：扫描器只做字面/正则提示，限定语是否到位由人/终审模型复核（v2 报告 §8 条 4 同）。
6. **候选表冻结副本仅候选表本体**：未复制 INDEPENDENCE / EXCLUSIONS 表（BRIEF 只要求候选表副本）；如需可再补（按需另卡，不改本件 sha）。
7. **Q2 不在本卡**：B1 胎期单核适用边界研究由 `KB-B1-BOUNDARY` 卡承接（DECISION_RECORD §1）。
8. **元数据层读数**：合格候选 = 0 是元数据层判定（未下载任何数据文件，措辞为「元数据层未见公开标签件」，见 EXTCOHORT_SCOUT §6/§9）；本卡未改这一点。
