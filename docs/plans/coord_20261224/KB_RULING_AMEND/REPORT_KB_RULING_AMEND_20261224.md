口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# REPORT · KB-RULING-AMEND · qwen4-max 复裁增量落地（2026-12-24，卡 t_b01eea86）

- 卡：`t_b01eea86`（assignee=AGENT_ROLE，board=pi-briefing）｜产物根：`/mnt/D/EyeKB/plans/coord_20261224/KB_RULING_AMEND/`
- 任务书：`/mnt/D/EyeKB/plans/coord_20261224/BRIEF_KB_RULING_AMEND_20261224.md`
- 上游（必读）：`DECISION_RECORD_20261224_qwen_kb_decisions.md` **§3**（qwen4-max 复裁，取代 §0–§2）+
  `OUT_QWEN4MAX_KB_DECISIONS_20261224.md`
- 前卡产物（**只读，未改**）：`KB_RULING_Q1Q3/`（`sha256sum -c MANIFEST.sha256` → rc=0，见 §4）
- 性质：**文档增量件 + 只读计数**。零重算（未跑任何评审/模型/评分）、零下载、零搜索；
  **未改** `kb/`、**未改** repo 生产码、**未改**任何冻结件与前卡产物。

---

## 0. 一页结论

1. **Q1 升版（A′）**：`q1_evidence_closeout_v2.md` 把定位从「降级说明」改写为**方法学发现**
   （预注册的证据支持性审计 Direct 0/100；来源侧上限 1/25 = 4.0%），收 qwen4-max 英文原句 + 图注固定尾句（逐字），
   必须披露数字 M1–M12 全部落表（含 McNemar p=1、五分类 0/5/21/0/74 → 0/3/45/0/52、70/70、30/100、1/25、1/70、
   11/25 结构性、39/70=55.7%、C-16 漏检、189 行/4,690 citation、空 chunk 2,429→0、41/41、86/86），
   并收 qwen4 版 3 条反证条件 + 红线（**禁修完 C-16 后重跑替换主表数字**；改小粒度 = future work）。
2. **硬阻塞 30/100 对账 → 已解决**：`DENOMINATOR_RECONCILIATION.md` 给三套分母定义表（D1 100 单元 / D2 108 条目 /
   D3 H-panel 100 单元）+ **30 例逐条原因码 30/30、0 unknown**（22 `R1_EMPTY_SNIPPET` + 8 `R2_NO_CITATION`）
   + 修前 70/100 → 修后 100/100 与面板 100% 的路径差异 + 一句可直接进 Methods 的英文/中文句。
3. **Q3 收尾**：`EXTCOHORT_13_CANDIDATES_DISPOSITION.tsv`（13/13 有理由码，**C08 = CLOSED**：n=4 供者 / 无角膜缘专属类 /
   平台混合）+ `SEARCH_HOURS_ZERO_FROM_20261227.md`（12-27 起扩搜工时 = 0，含台账模板）+ `STOP_EXPANSION_RULE_AMEND.md`
   （追加段，**未改** STOP v1 原文件）。
4. **A4 主表脚注口径件**：`A4_MAIN_TABLE_NOTE_v1.md` 写死 `n_eff = 3 供者 / 1 研究 / 18 簇`（簇级不得当独立样本）、
   `EVAL_MAPPING_v1` 单列不进主表、映射反转写成**政策敏感性的存在性证明**（簇级 +11.11→−5.56 pp；细胞级 +20.48→−7.46 pp）
   并明写「**两个方向都未被确立**」；**未改**主表任何数字。
5. **登记不执行**：`FOLLOWUPS_REGISTER.md` 记 qwen4 落地动作 1–11（含 MCP `support_status` 五态 12-31→01-05、
   投稿包冻结 01-06→01-10、主稿骨架 12-28→12-30 等），本卡不做。
6. **自检**：前卡 `KB_RULING_Q1Q3` 全量 sha 校验 rc=0；`kb/link_registry` 两文件 sha 与 EVIDCH_FIX 换后登记一致
   （v1 `184f2dee…`、v2 `d6b25bad…`）；禁词扫描 `BANNED_hits = 0`（6 份 md，rc=0）；数字溯源表 18/18 quote 命中；
   `MANIFEST.sha256` `sha256sum -c` rc=0。

---

## 1. 交付文件清单

| 文件 | 内容 | 字节 |
|---|---|---:|
| `q1_evidence_closeout_v2.md` | Q1 · A′ 升版：A′ 定位改写 + qwen4 英文原句 + 图注尾句 + M1–M12 必须披露数字 + 硬阻塞指针 + 停止投入/红线/future work + 反证条件 3 条 + 接口后果 + 引数溯源 + 局限 | 15,086 |
| `DENOMINATOR_RECONCILIATION.md` | 三套分母定义表 + 30 例原因码 + 70/100→100/100 与面板 100% 路径差异 + Methods 句 + 四组读数同/异分母对照 + 空 chunk 2,429 口径对账 | 16,847 |
| `30_ROWS_REASONCODES.tsv` | 30 例逐条（22 R1 + 8 R2；`unknown_count=0`） | 7,105 |
| `30_ROWS_EVIDENCE.tsv` | 30 例注册表级逐条证据（v1 缺行 / v1 chunk 空 / v2 有文字） | 4,275 |
| `DENOM_CHECK.json` | 只读计数读数（30=22+8；v1/v2 空 chunk 计数；v1/v2 注册表行列 citation） | 510 |
| `EXTCOHORT_13_CANDIDATES_DISPOSITION.tsv` | 13 候选处置（12 NOT_QUALIFIED_NO_GO + **C08 CLOSED**）+ 9 类理由码 | 8,812 |
| `SEARCH_HOURS_ZERO_FROM_20261227.md` | 12-27 起扩搜工时 = 0 规则（H1–H5）+ 台账模板（禁预填）+ 收束判据 | 3,984 |
| `STOP_EXPANSION_RULE_AMEND.md` | STOP v1 的 qwen4 追加段（A1–A5）+ 三情景反证条件 | 4,655 |
| `A4_MAIN_TABLE_NOTE_v1.md` | A4 主表脚注口径件（n_eff / EVAL_MAPPING_v1 单列 / 反转 = 政策敏感性存在性证明）+ 中英脚注 + 引用红线 | 6,766 |
| `FOLLOWUPS_REGISTER.md` | qwen4 落地动作 1–11 登记（本卡不执行）+ 三段时窗 | 5,602 |
| `Q1_V2_NUMBERS_REGISTER.tsv` | M1–M12（+3 条并列补充）逐条溯源表（每行带逐字 quote + 机器核对 PASS/FAIL） | 5,648 |
| `scripts/01_reasoncodes30.py` | 生成 `30_ROWS_REASONCODES.tsv` + `DENOM_CHECK.json` | 5,181 |
| `scripts/02_unit_evidence.py` | 生成 `30_ROWS_EVIDENCE.tsv` | 3,428 |
| `scripts/03_build_disposition.py` | 生成 13 候选处置表 | 3,858 |
| `scripts/04_numbers_register.py` | 生成 `Q1_V2_NUMBERS_REGISTER.tsv`（逐字 quote 断言） | 6,884 |
| `scripts/05_make_manifest.py` | 生成 `MANIFEST.sha256` | — |
| `MANIFEST.sha256` | 本目录全量产物 sha256（`sha256sum -c` 可验） | — |
| `REPORT_KB_RULING_AMEND_20261224.md` | 本报告 | — |

> 各件 sha256 见 `MANIFEST.sha256`（本报告自身亦在其中）；`sha256sum -c MANIFEST.sha256` 的实测输出留在卡面完成 comment。

---

## 2. 改后差异表（旧 → 新）

| 项 | 旧（前卡 / qwen3.8-max 版） | 新（本卡 / qwen4-max 版） | 落位文件 |
|---|---|---|---|
| 模型口径 | `qwen3.8-max`（LLM_CHANNEL） | **`qwen4-max`**（provider LLM_CHANNEL；thinking_budget=65536；墙钟 160.1 s） | DECISION_RECORD §3；本卡全部引用改口 |
| Q1 定位 | A：「定死降级为来源追溯与证据导航资源」的**说明** | **A′**：把「预注册证据支持性审计（0/100；1/25=4.0%）」作为**方法学发现**写进主线与摘要 | `q1_evidence_closeout_v2.md` §1 |
| Q1 英文措辞 | qwen3.8 原句（「…after remediation 100/100 requests returned traceable spans…」） | qwen4 新原句（「…all 70 returned passages were traceable…(0/100 requests; 30/100 returned no passage text)…」）+ **图注固定尾句** | 同上 §2 |
| Q1 必须披露数字 | 7 条 | **M1–M12**（新增 McNemar p=1、五分类分布、11/25、39/70、30/100、189/4690、2429→0） | 同上 §3 + `Q1_V2_NUMBERS_REGISTER.tsv` |
| Q1 反证条件 | 1 条（Direct ≥25% 且 95% CI 下限 ≥15%） | **3 条**（拆解子主张 n≥100/下界>10%/上限≥50%；30/100 可修复且改分母→一次重跑；上限诊断被推翻→作废重裁） | 同上 §6 |
| 30/100 口径矛盾 | 未对账（qwen4 判为硬阻塞） | **已对账**：三套分母 + 30 例原因码 30/30（22+8）、0 unknown | `DENOMINATOR_RECONCILIATION.md` |
| Q3 / C08 | C08 = CONDITIONAL_WEAK（「弱候选」，须亚集） | **C08 = CLOSED**（n=4 供者 / 无角膜缘专属类 / 平台混合）；13 候选逐条理由码；12-27 起搜索工时 = 0 | `EXTCOHORT_13_CANDIDATES_DISPOSITION.tsv`、`SEARCH_HOURS_ZERO_FROM_20261227.md`、`STOP_EXPANSION_RULE_AMEND.md` |
| A4 主表口径 | 主表已写 N=18 簇 / 3 供者，但**未写死 n_eff**、反转措辞未收紧 | `n_eff = 3 供者 / 1 研究 / 18 簇`；EVAL_MAPPING_v1 单列不进主表；反转 = **政策敏感性存在性证明** + 「两方向均未确立」 | `A4_MAIN_TABLE_NOTE_v1.md`（**主表数字未动**） |
| 接口 / 后续 | 未登记 | MCP `support_status` 五态、投稿包冻结、主稿骨架等 **登记**（不执行） | `FOLLOWUPS_REGISTER.md` |

---

## 3. 数字对账表（本卡核对，全部 PASS）

| # | 数字 | 核对口径 | 结果 |
|---|---|---|---|
| 1 | 30 = 22 + 8；70/100 有文字；100/100 修后 | `dpanel_units_new.tsv` 只读计数（`n_citations_v1==0` 8；`n_citations_v1>0 & v1_snippet 空` 22；`v1_snippet 非空` 70；`snippet_new 非空` 100） | **PASS**（DENOM_CHECK.json） |
| 2 | 22 例 v1 注册表 chunk 为空 | 22/22 `in_registry_v1=1` + `v1_citation_found=1` + `v1_chunk_len=0` | **PASS**（30_ROWS_EVIDENCE.tsv） |
| 3 | 8 例 v1 注册表缺行、v2 有行 | 8/8 `in_registry_v1=0`；8/8 `in_registry_v2=1`；8/8 `r0_promoted=1` | **PASS** |
| 4 | 30 例修后都有文字 | 30/30 `new_chunk_len>0`；30/30 `new_n_citations>0` | **PASS** |
| 5 | 30 例原因码 0 unknown | `unknown_count = 0`；`R1=22, R2=8` | **PASS** |
| 6 | 「调用路径不同 / 其他」两类 = 0 | 30 例成因逐条可归入注册表内容（缺行 / chunk 空），无第三类 | **PASS**（见 `DENOMINATOR_RECONCILIATION.md` §2.2） |
| 7 | 五分类 0/5/21/0/74 → 0/3/45/0/52 | `DPANEL_METRICS.json` verdict_distribution_v1/_new | **PASS** |
| 8 | Direct 0/100 两臂、McNemar p=1.0 | `DPANEL_METRICS.json` / `HPANEL_METRICS.json` `paired_direct_mcnemar_exact_p=1.0` | **PASS** |
| 9 | 注册表 189 行 / 4,690 citation / 空 chunk 0（v2） | 盘上 v2 jsonl 只读计数 | **PASS** |
| 10 | 空 chunk 2,429 = repo v1 | 盘上 repo v1（165 行 / 3,993 citation）只读计数 = 2,429；**线上旧 v1**（161 行 / 2,106）= 617（已登记为口径差，不改 EVIDCH 数字） | **PASS（并登记口径差）** |
| 11 | 13 候选 13/13 有理由码、0 悬空；C08=CLOSED | `EXTCOHORT_13_CANDIDATES_DISPOSITION.tsv`：12 NOT_QUALIFIED_NO_GO + 1 CLOSED；9 类 RC | **PASS** |
| 12 | M1–M12 逐字 quote 在源件命中 | `Q1_V2_NUMBERS_REGISTER.tsv`：18 PASS + 1 本卡自产（M5b，n/a） | **PASS（18/18 有源件行）** |

---

## 4. 自检（6 项，实测）

### 4.1 前卡产物未改
`cd KB_RULING_Q1Q3 && sha256sum -c MANIFEST.sha256` → **rc=0**（10/10 OK）。
关键件 sha 与 §1.1 登记一致：`q1_evidence_closeout.md` `fe34005b…`、`STOP_EXPANSION_RULE_20261224.md` `4622ba27…`、
`EXTCOHORT_CANDIDATES_FROZEN_20261224.tsv` `ed68d28b…`。

### 4.2 `kb/` 未改（两注册表 sha 对账）
`LINK_REGISTRY_v1.jsonl` `184f2dee570dc92e…`（= PARA_RETEST §1 表线上 v1 值）；
`LINK_REGISTRY_v2.jsonl` `d6b25bad5ab1117c…`（= EVIDCH_FIX `post/LIVE_SHA_POST.txt` 换后值）。

### 4.3 只读源件 sha 登记（本卡开工实测）
| 文件 | sha256 |
|---|---|
| `coord_20261222/P1_MAIN_TABLE_LINEAGE_20261222/MAIN_RESULT_TABLE.md` | `52edf50dd95b7765c437f57ed23f2ca6d897c9b37e7801d57b9fc76d20874d48` |
| `coord_20261223/PARA_RETEST/REPORT_KB_PARA_RETEST_20261223.md` | `df802a1f5fe5df1c3af443ea32c48103d3f8d0eb83f8bd171f568749889980ee` |
| `coord_20261223/EVIDCH_FIX/REPORT_KB_EVIDCH_FIX_20261223.md` | `f5d398b592fd6dd972f6b4418043dd5d42b98afb1cb2575f13ebd79e2a710d2e` |
| `coord_20261224/OUT_QWEN4MAX_KB_DECISIONS_20261224.md` | `18f7cf7ecb941d0cca7da268aae469841953956cd44be7c1ef41f8966a6c5f1c` |
| `coord_20261224/DECISION_RECORD_20261224_qwen_kb_decisions.md` | `8062d9b8f246ae479f1e8d6f0edefa432c9d0059306faad091a139945015e4a5` |

### 4.4 禁词扫描（前卡 v3 表，只读调用）
```
/usr/bin/python3 KB_RULING_Q1Q3/scripts/scan_banned_v3.py \
  q1_evidence_closeout_v2.md DENOMINATOR_RECONCILIATION.md STOP_EXPANSION_RULE_AMEND.md \
  SEARCH_HOURS_ZERO_FROM_20261227.md A4_MAIN_TABLE_NOTE_v1.md FOLLOWUPS_REGISTER.md \
  --table KB_RULING_Q1Q3/BANNED_PHRASES_v3.tsv
→ files_scanned=6  BANNED_hits=0  QUALIFY_hits=53   (rc=0)
```
- BANNED = 0：写作上**不复述禁写字面**（禁写项按 `BANNED_PHRASES_v3.tsv` 行号 + 语义描述）。
  过程中实测修掉 4 处 B35（zh 面该禁词字面不复述）：两处 qwen 引文里的强调词改为「原句此处有强调词，按禁词扫描口径未照录」，
  两处自撰句改「只允许 / 仅有的例外」；`Q1_V2_NUMBERS_REGISTER.tsv` 的 M10 quote 也改用不含该词的子串（源件同句内另取）。
- QUALIFY = 53（只提示、不影响 rc）：命中为披露数字与定位术语，均已带限定语（分母 / 区间 / 补充扫描 / 检索漏检）。

### 4.5 零重算 / 零下载 / 零搜索
- 未跑任何评审/模型/统计；未联网；未下载；未改任何冻结件或生产码。
- 4 个脚本只做：读 TSV/JSONL → 计数 → 落表（`01`/`02`/`03`），或读源件做逐字 quote 断言（`04`）；
  `05_make_manifest.py` 只算 sha256。

### 4.6 零副作用足迹（含一处如实登记）
- 本卡全部写盘在 `KB_RULING_AMEND/` 内；`find` 校验见 §4.1/§4.2（前卡 MANIFEST 与 `kb` sha 均未变）。
- **如实登记一处过程瑕疵**：开发 `01_reasoncodes30.py` 前，首次草稿曾误写到
  `coord_20261223/PARA_RETEST/work/zz_amend_count30.py` 并**立即 `rm -f` 删除**（`ls` 确认不存在）；
  该目录 `sha256sum -c MANIFEST.sha256` → **rc=0（95/95 OK）**，既有文件字节与 sha 未受影响，仅目录 mtime 变化。

---

## 5. 复算 / 校验入口

```bash
cd /mnt/D/EyeKB/plans/coord_20261224/KB_RULING_AMEND
/usr/bin/python3 scripts/01_reasoncodes30.py        # 30_ROWS_REASONCODES.tsv + DENOM_CHECK.json
/usr/bin/python3 scripts/02_unit_evidence.py        # 30_ROWS_EVIDENCE.tsv
/usr/bin/python3 scripts/03_build_disposition.py    # EXTCOHORT_13_CANDIDATES_DISPOSITION.tsv
/usr/bin/python3 scripts/04_numbers_register.py     # Q1_V2_NUMBERS_REGISTER.tsv（期望 18 PASS + 1 n/a）
/usr/bin/python3 scripts/05_make_manifest.py        # 最后生成 MANIFEST.sha256
sha256sum -c MANIFEST.sha256                        # cwd 必须在本目录，期望 rc=0
cd ../KB_RULING_Q1Q3 && sha256sum -c MANIFEST.sha256  # 前卡未改，期望 rc=0
cd ../../../coord_20261223/PARA_RETEST && sha256sum -c MANIFEST.sha256  # 期望 rc=0
```

---

## 6. 局限与待办（如实登记）

1. **文档件，零重算**：本卡不产生新读数（除只读计数）；30/100 的成因核对基于 PARA_RETEST 冻结件与盘上注册表，
   若上游改版须重生成。
2. **qwen 是外部裁决意见**：A′ 与 qwen4 增量由 qwen4-max 依送审材料判；本卡只落地，不替代新的外审。
3. **英文新拟 2 处**：A4 主表英文脚注（`A4_MAIN_TABLE_NOTE_v1.md` §2）与 Methods 英文句
   （`DENOMINATOR_RECONCILIATION.md` §0）为本件新拟（qwen4 只给中文口径要求），逐条对照可复核，不改任何数字。
4. **空 chunk 2,429 的分母口径差**：EVIDCH_FIX §0 的 2,429 对应 **repo v1（165 行 / 3,993 citation）**；
   线上旧 v1（161 行 / 2,106）为 617。已在 `DENOMINATOR_RECONCILIATION.md` §6 登记，**不改** EVIDCH 报告数字。
5. **登记不执行清单**：MCP `support_status` 五态（12-31→01-05）、投稿包冻结（01-06→01-10）、主稿骨架（12-28→12-30）、
   claims 单一真源工程、B1 四项、12-30 No-Go 签署（未到日禁预填）—— 见 `FOLLOWUPS_REGISTER.md`。
6. **工时台账不预填**：`SEARCH_HOURS_ZERO_FROM_20261227.md` §2 的 12-27 起各行留待当日执行者登记。
