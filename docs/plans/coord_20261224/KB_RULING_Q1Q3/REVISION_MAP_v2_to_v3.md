口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# REVISION_MAP · CLAIMS_v2 → CLAIMS_v3 ＋ BANNED_PHRASES → BANNED_PHRASES_v3（2026-12-24）

- 依据：`/mnt/D/EyeKB/plans/coord_20261224/DECISION_RECORD_20261224_qwen_kb_decisions.md`（§Q1、§Q3）
- v2 原件（**只读、一字未动**）：`/mnt/D/EyeKB/plans/coord_20261223/CLAIM_BOUNDARY/{CLAIMS_v2.tsv,BANNED_PHRASES.tsv}`
- v3 产物：本目录 `CLAIMS_v3.tsv`、`BANNED_PHRASES_v3.tsv`
- 生成器：本目录 `scripts/build_v3_tables.py`（幂等；断言 v2 sha、断言携带行逐字节不变、断言 id 唯一、断言无 tab/换行）

---

## 0. v2 原件 sha256 登记（未动证明）

| 文件 | 字节 | sha256（建表前 = 建表后实测同值） |
|---|---:|---|
| `coord_20261223/CLAIM_BOUNDARY/CLAIMS_v2.tsv` | 37,128 | `edf64d517eaec48cabe27864853d85fbc93f5f33dfb4c5c07938b91a3fc6af2f` |
| `coord_20261223/CLAIM_BOUNDARY/BANNED_PHRASES.tsv` | 8,223 | `a3e21f126d882430cc74c3c6b8cd88080b2266b0d3de50ec09ea3372c2c8d743` |
| `coord_20261223/CLAIM_BOUNDARY/REPORT_CLAIM_BOUNDARY_20261223.md` | 22,072 | `fed21008aef0eaaee2bc12019c4fe96d63523bee343f132604482a98d3e2c822` |

- 生成脚本在建表前后各算一次 sha，与上表逐字比对（不相等即 `AssertionError` 停跑）。
- v2 两份 TSV 在 v3 中**逐字节携带**：v3 的前 54 行（CLAIMS）/ 51 行（BANNED）的原 7/8 列与 v2 原行完全相同（脚本断言），
  仅在行尾追加 4 / 3 个版本列。

**v3 新增列**（只加列，不改原列含义）：

- `CLAIMS_v3.tsv`：v2 七列（`claim_id·topic·verdict·claim_zh·evidence_anchor·english_wording·boundary_note`）
  ＋ `source`、`v3_action`（`carried_unchanged` / `new` / `revised`）、`supersedes`、`superseded_by`
- `BANNED_PHRASES_v3.tsv`：v2 八列（`phrase_id·verdict·lang·pattern·match·reason·allowed_alternative·anchor`）
  ＋ `source`、`v3_action`、`supersedes`

**行数**：CLAIMS v2 54 → v3 68（携带 54 + 新增/修订 14）；BANNED v2 51 → v3 68（携带 51 + 新增 17）。
v3 verdict 分布：CLAIMS 可写 18 / 需限定 32 / 不能写 18；BANNED BANNED 40 / QUALIFY 28。

---

## 1. CLAIMS_v3.tsv 逐行修订映射（14 行；其余 54 行 carried_unchanged）

> 「改哪条」= 新增或修订的 v3 行与其对应的 v2 行；「依据哪句」= qwen 裁决原句/节（DECISION_RECORD 20261224）；
> 「自审」= 逐条核对：数字与源件逐字一致、无自造、口径未放宽。

| v3 行 | 类型 | 对应 v2 行 | 改什么（要点） | 依据哪句 | 自审 |
|---|---|---|---|---|---|
| **C55** | 新增（可写） | —（定位措辞层，承接 C35/C37） | 对外定位定死 =「来源追溯与证据导航资源（source-traceability and evidence-navigation resource）」；收录 qwen 英文原句（含 100/100、0/100、1/25、1/70）；面板留主线但以审计/边界结果出现 | Q1【裁定】「选 A。段落级证据面只能定死为"来源追溯 / 证据导航资源"…C 不必全撤：该面板仍可留在主线，但必须以审计/边界结果出现」＋【论文/摘要/图注可用英文措辞】 | ✓ |
| **C56** | 新增（可写） | —（承 C35/C36/C38 数字面） | 必须披露数字清单 6 条（100/100 可定位、Direct 0/100 修前修后、30/100 无文字、1/25=4.0%、1/70=1.4%、41/41 与 86/86、C-16） | Q1【必须披露的数字】1–6 | ✓ |
| **C57** | 新增（不能写） | —（承 C37） | 禁写语义支持/文献验证类表述；字面指向 `BANNED_PHRASES_v3.tsv` B01–B06、B25–B28、B36–B40 | Q1【裁定】「B 不成立：加限定语仍会在摘要/图注中形成"证据支持"暗示」 | ✓ |
| **C58** | 新增（需限定） | —（新增工程修复口径） | 提工程修复须给 41/41、86/86；并写清只解决「能否返回文字/能否定位」，不改变 Direct（McNemar p = 1.0） | Q1【必须披露的数字】5「若提及工程修复，还需给出回归一致性：41/41、86/86」 | ✓ |
| **C59** | 新增（可写） | — | 不再为当前投稿投入；改主张粒度后再测 = 新研究问题，只能未来工作 + 单独预注册 | Q1【是否还值得花时间】「不值得为当前投稿继续投入…只能作为未来工作并单独预注册」 | ✓ |
| **C60** | 新增（可写） | — | 反证条件：新预注册 + 独立盲评 + 第三人裁决 + 冻结语料/主张集，Direct ≥25% 且 95% CI 下限 ≥15% | Q1【反证条件】 | ✓ |
| **C61** | 新增（需限定） | —（细分 C35/C36） | C-16（MUC4 / conjunctival epithelial cell / PMID 33865984）= 检索漏检（B1a），不作当前通道支持证据 | Q1【必须披露的数字】6；PARA_RETEST §2.1 | ✓ |
| **C62** | 新增（需限定） | —（替 v2 C38 的区间口径面） | 1/25 = 4.0%（双侧 95% CP [0.10%, 20.35%]）；1/70 = 1.4%（[0.04%, 7.70%]，补充扫描非预注册主指标）；加权仅示意 | Q1【必须披露的数字】4；PARA_RETEST §2.1/§2.2 | ✓ |
| **C63** | **修订**（可写） | **C35** | 投稿读数换为修后：100/100 可定位（空白归一化；raw 88/100）、Direct 0/100（与修前 0/100 相同，McNemar p=1.0）；v1.0 的 70/70 与 0/70 注明为冻结旧读数 | Q1 措辞句「after remediation 100/100 requests returned traceable spans, but 0/100 met the predefined direct-support criterion」；PARA_RETEST §4.3 | ✓ |
| **C64** | **修订**（需限定） | **C36** | 保留 30/100 无文字（v1.0）；新增 H-panel 旧 51/100 → 新 100/100、空段落率 23.9% → 0；回填文字 ≠ 直接支持 | Q1【必须披露的数字】3；PARA_RETEST §3.1/§4.3 | ✓ |
| **C65** | **修订**（不能写） | **C37** | 禁写清单升版（指向 BANNED v3 行号，不复述字面）；可写句换 qwen 定位句；只有满足 C60 才可重开 | Q1【裁定】＋ OUT_QWEN §Q1 | ✓ |
| **C66** | 新增（可写） | —（Q3 新增主题） | 扩搜 No-Go：合格候选 = 0（13 候选无一合格；C08 不计）；期限 2026-12-30 23:59；到期无合格 → STOP_EXPANSION 标记件 + 转收束版 | Q3【裁定】「选 A。按既定 No-Go 执行：12-30 结束时仍无合格候选，即停止扩搜」 | ✓ |
| **C67** | 新增（不能写） | —（Q3 新增主题） | 不得把 C08 亚集/无公开逐细胞标签候选当合格外部验证；截止前不得启动 C08 亚集 | Q3【裁定】「不启动 C08 Tabula Sapiens Eye 亚集试探…C08 是弱候选」 | ✓ |
| **C68** | 新增（需限定） | —（Q3 新增主题） | 截止前任何扩搜新任务需项目负责人书面豁免（落盘 comment/文件）；只保留最低限度候选表更新与 12-30 终审，不投入新算力 | Q3【落地动作 2】；Q3【12-24 到 12-30 的顺序与算力分配】 | ✓ |

**被取代/被承接的 v2 行**（`superseded_by` 列）：C35 → C63；C36 → C64；C37 → C65。原件行仍逐字节保留在 v3（不再重复引用为当前口径）。
**未涉及**：Q2（B1 胎期单核适用边界研究）由另一卡 `KB-B1-BOUNDARY` 承接，本卡不落 Q2 条目（DECISION_RECORD §1）。

---

## 2. BANNED_PHRASES_v3.tsv 逐行修订映射（17 行新增；51 行 carried_unchanged）

### 2.1 BANNED（7 行：B36–B42）

| v3 行 | 类型 | 改什么 | 依据哪句 | 自审 |
|---|---|---|---|---|
| B36 `en` `literature-supported annotation` | 新增 BANNED | 同义改写兜底（v2 报告 §8 局限 3 点名需补 pattern）；替代句 = 定位句 | Q1 禁写清单（文献验证类） | ✓ |
| B37 `zh` `已验证的文献支持注释` | 新增 BANNED | v2 C37 清单中的中文项 v2 表未入表，v3 补入 | Q1【裁定】；BRIEF 任务书禁写项 | ✓ |
| B38 `en` `literature panel provides semantic support` | 新增 BANNED | Q1 定死：不得表述为语义支持（正向句形，避开原句的否定形以免自命中） | Q1【裁定】 | ✓ |
| B39 `en` `semantic validation of annotations` | 新增 BANNED | 同上（英文变体） | Q1【裁定】 | ✓ |
| B40 `zh` `文献支持注释` | 新增 BANNED | 中文同义改写兜底（覆盖 B37 之外的写法） | Q1【裁定】 | ✓ |
| B41 `en` `C08 qualifies as an external validation cohort` | 新增 BANNED | Q3：C08 弱候选不计合格 | Q3【裁定】；EXTCOHORT_SCOUT §0/§3 | ✓ |
| B42 `zh` `C08 可作为合格外部验证` | 新增 BANNED | 同上（中文） | Q3【裁定】 | ✓ |

### 2.2 QUALIFY（10 行：Q19–Q28；只提示、不影响扫描 rc）

| v3 行 | pattern | 须带限定 | 依据 | 自审 |
|---|---|---|---|---|
| Q19 | `100/100` | 修后文字返回/可定位读数；须与 0/100 direct 并列（+ raw 88/100） | Q1 数字 1；PARA_RETEST §4.3 | ✓ |
| Q20 | `0/100` | 预定义 direct-support 判据下读数（修前修后均 0/100） | Q1 数字 2；PARA_RETEST §3.2/§4.3 | ✓ |
| Q21 | `1/25` | 须给 4.0% 与 95% CP 0.10–20.35，并注明目标总体 = v1.0 70 个返回文字单元 | Q1 数字 4；PARA_RETEST §2.1 | ✓ |
| Q22 | `1/70` | 须给 1.4% 与 95% CP 0.04–7.70，并注明补充扫描（非预注册主指标） | Q1 数字 4；PARA_RETEST §2.2 | ✓ |
| Q23 | `30/100` | 须注明原抽样（v1.0）100 请求中未返回段落文字的 30 个 | Q1 数字 3；PARA_RETEST §3.1 | ✓ |
| Q24 | `41/41` | 工程修复回归一致性（41 golden top5 逐位一致），须与 86/86 并列 | Q1 数字 5；EVIDCH_FIX §0；post/run_gates_POST.log:14 | ✓ |
| Q25 | `86/86` | R4 86 条回归全等 / OLD 复现 86/86 | Q1 数字 5；PARA_RETEST §1 | ✓ |
| Q26 | `C-16` | 须注明 MUC4 / conjunctival epithelial cell / PMID 33865984 属检索漏检、不作当前通道支持证据 | Q1 数字 6；PARA_RETEST §2.1 | ✓ |
| Q27 | `来源追溯与证据导航资源` | 须与英文 source-traceability and evidence-navigation resource 并用 | Q1【裁定】 | ✓ |
| Q28 | `合格候选` | 须注明截至日期（2026-12-24）与判定口径（EXTCOHORT_SCOUT 13 候选无一合格） | Q3【裁定】；EXTCOHORT_SCOUT §0 | ✓ |

---

## 3. 自审勾清单（逐项已执行，复算入口在 §4）

- [x] **v2 原件未动**：建表前后 sha256 与 §0 表逐字一致（脚本断言，失败即停跑）。
- [x] **携带行逐字节一致**：CLAIMS v3 前 54 行原 7 列 = v2 行；BANNED v3 前 51 行原 8 列 = v2 行（脚本 `assert`，打印 `ASSERT carried rows byte-identical: OK`）。
- [x] **id 唯一、无 tab/换行**：写表前逐行断言。
- [x] **零重算 / 零自造数字**：14 条新增/修订行的全部数字均可在 `q1_evidence_closeout.md` §7 引数溯源表找到源件与节；本卡未跑任何统计/模型。
- [x] **禁写字面未进新文档**：`scan_banned_v3.py q1_evidence_closeout.md` → `BANNED_hits=0`（QUALIFY 26 条为披露数字的限定提示，rc=0）。
- [x] **口径未放宽**：定位句为 qwen 原句逐字；未新增任何「可写」放宽项；C57/C65/C67 均为收紧。
- [x] **Q2 不在本卡**：由 `KB-B1-BOUNDARY` 承接（DECISION_RECORD §1）。
- [x] **只写本目录**：未改 `kb/`、未改 repo 生产码、未改任何冻结主表/归档件（见 REPORT §4 自检）。

---

## 4. 复算 / 校验入口

```bash
cd /mnt/D/EyeKB/plans/coord_20261224/KB_RULING_Q1Q3
/usr/bin/python3 scripts/build_v3_tables.py         # 重建两张 v3 TSV（幂等；打印断言与分布）
/usr/bin/python3 scripts/scan_banned_v3.py q1_evidence_closeout.md   # 期望 BANNED_hits=0, rc=0
sha256sum -c MANIFEST.sha256                       # cwd 必须在本目录
```
