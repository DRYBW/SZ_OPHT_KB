口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# PROTOCOL — 【KB-PARA-RETEST】段落证据：来源支持性上限诊断 + D-panel 回归 + H-panel 独立复测（v1.0 [FROZEN，评审开始前]）

任务：REVIEWER_LLM `OUT_CNV4_RULING_20261223.md` §4.2–4.5（T4 后的第二件 / 第 3 周复测）；卡 `t_7bbff3d6`。
BRIEF：`plans/coord_20261223/BRIEF_KB_PARA_RETEST_20261223.md`。
上游冻结件（只读，不改）：`plans/coord_20261221/PARA_EVIDENCE_AUDIT_M1_20261221/`（v1.0 审计）；
`plans/coord_20261223/EVIDCH_FIX/`（P-3/P-1/P-2 上线，repo `edd9582`）。

本文件在任何复测评审结果产生之前冻结（`FREEZE_PRE_REVIEW.sha256`）。

## 0. 两套版本身份（本复测的 OLD / NEW 臂）

| 组件 | OLD（冻结旧版 = v1.0 审计所测版本） | NEW（P-3/P-1/P-2 上线后 = repo edd9582 / 线上） |
|---|---|---|
| `eyekb_core.py` | sha256 `21418c65…`（与 v1.0 协议身份逐字一致） | sha256 `35213e4b…` |
| `LINK_REGISTRY` | `LINK_REGISTRY_v1.jsonl`（线上 v1，2026-10-21）sha256 `184f2dee…` | `LINK_REGISTRY_v2.jsonl` sha256 `d6b25bad…` |
| `GENE_PAPER_INDEX_v1.tsv` | 换前件（`EVIDCH_FIX/rollback/pre_live/…`）sha256 `e5b04b94…` | 重建件 sha256 `c83bb06d…` |
| DB pointer | `EYEKB_DB_POINTER.yaml` sha256 `d904099c…`（default = `v3.1_2026-12`，256,495 chunks） | 同左（逐字节相同） |

- OLD 臂 = `PARA_RETEST/frozen_old/` 下的独立树：旧 `eyekb_core.py`（+ 旧 `server.py`）、`kb/link_registry/`
  只挂 v1 注册表与换前 `out/`（旧基因索引），其余 kb 资源只读软链。**冻结验证（已做）**：用 frozen_old 树对
  v1.0 的 86 个取样框条目重跑 `explain_annotation`，与 v1.0 冻结件 `evidence_explain_annotation.json` 逐条比对
  **86/86 无差异**（found、返回 citation 数、pmid 序列、snippet 长度；见 `OLD_REPRO_CHECK.json`）。
- 已知差异（登记，不作缺陷）：OLD 树里的 `server.py` 是 e50c0e3 版 sha `1618b98e…`，与 v1.0 协议表里记的
  `6a12f7ac…` 不同（12-22 的 KB-SERVER-SWAP-B 改过 server.py）；本复测只调用 `eyekb_core.explain_annotation`，
  不经 server；core sha 与 v1.0 协议身份一致且 86 条目逐位复现，故该差异不影响本通道。
- NEW 臂 = 线上 `/mnt/D/EyeKB`（与 repo edd9582 同 sha）。**默认路径**（`search_literature(gene=None)` 与
  `explain_annotation` 均未变语义）为承重通道；P-2 的 gene 参数属**检索干预**，不进本复测主指标（见 §6.4）。

## 1. Part 1 — 来源支持性上限诊断（REVIEWER_LLM §4.2，只看原文，不看当前返回段落）

**目标**：估计「若检索完美，按冻结 Direct 判据最多能拿到多少 Direct」，把 0 Direct 拆成三种瓶颈。

1. **诊断子集（预先选定）**：从 v1.0 冻结样本的 **70 个「有段落文字」单元**中，按 **tissue** 分层抽
   `n=25`：每个非空 tissue 层 1 个 + 余数按最大余额比例分配（Hamilton），层内均匀随机，RNG seed
   **20261223**；抽样单位 = 单元（unit_id），不可替换、不看任何判读结果。
   产出：`part1_ceiling/diag_subset_25.tsv`（带原单元全部属性 + 原抽样权重 `weight`）。
2. **原文候选（机械筛，不含当前返回段落做挑选依据）**：对子集每个单元，取其 citation 的 **PMID 全 chunk**
   （语料 `v3.1_2026-12` `chunks.parquet`，`paper_id`=PMID 的全部 `chunk_type` 行），筛出
   **文本中出现该主张基因 G（词边界、大小写不敏感）** 的 chunk（Direct 判据要求基因被点名，故 G 未出现的
   chunk 结构上不可能 Direct）。不做同义词/全名扩展（登记为局限）。每个候选 chunk 只给 section 与文本，
   不给它在原返回列表里的位次、不给当前返回段落标识。
3. **判读（盲，不看返回段落）**：新冻结 prompt `PROMPT_CEILING_v1.0.txt`，把主张（claim_text + 四参数）
   与候选 chunk 列表（编号 C1…Ck，含 section）一起给评审；用**同一套 5 级判据 + scope 判据**（与 v1.0 冻结
   rubric 逐字一致）。双评审（A=`deepseek-v4.1-flash`，B=`qwen3.8-flash`）+ 分歧时第三方（`gpt-6.1-sol`）按
   `PROMPT_CEILING_ADJUDICATE_v1.0.txt`（同 rubric，候选 passage 原文交给第三方）裁决。
   输出首选级（best level）、是否「任一候选 chunk 达到 Direct」、引用的 chunk 编号与 30 词内理由。
4. **三瓶颈归类（每个单元恰一类，机械规则）**：
   - **B1 原文有 Direct、检索没检出**：终判 = Direct，且该单元的 v1.0 终判 ≠ Direct；
   - **B1' 原文有 Direct 且已被检出**：终判 = Direct 且 v1.0 终判 = Direct（v1.0 实测 0 个）；
   - **B2 原文只有 expression-only / 部分支持**：终判 = Partial 且 scope = expression_only；
   - **B2b 原文只有 context（主题相关）**：终判 = Context only；
   - **B3 主张与文献缺乏对应**：终判 = Unverifiable 或 Contradictory，**或**该 PMID 全 chunk 里 G 的
     词边界命中数 = 0（结构性 B3，直接机械判，不送评审）。
5. **检索天花板估计**：`ceiling = P(原文存在 Direct 可支持的段落)` = 终判 Direct（含 B1 与 B1'）单元数 /
   子集数（未加权 + 用原单元设计权重的加权比值估计）。并报「若天花板全被检出，端到端直接支持率上限」。

## 2. Part 2 — D-panel（开发回归面板，REVIEWER_LLM §4.3：「原 100 个请求」在新版上逐项重跑）

**输入**：v1.0 冻结样本 `sample_100_units.tsv`（100 个单元，seed 20261221）。
**重跑规则（逐项、同位次）**：
- 每个单元对应一次 `explain_annotation(cell_type, tissue, top_k=5)` 调用；新版重跑该调用（NEW 臂）。
- `rank r≥1` 的单元 → 取新版返回列表的**第 r 位** citation（入参同 v1.0：按 library 匹配 entry，规则 F-3）。
  若新版返回不足 r 位 → 记「无 citation」（原单元在新版同一位次的实况，不补、不换位次）。
- `rank r=0` 的单元（v1.0 时该条目不返回任何 citation）→ 新版若返回 ≥1 条，则取**第 1 位**为返回段落，
  并显式标注 `rank_old=0 → rank_new=1`（属 P-3 补回缺失条目的读数；单独列一行，不与同位次混报）。
**重跑读数（不送评审的机械项）**：`found` 率、返回 citation 数、空段落（snippet 空）率。
**判读**：同一冻结 prompt `PROMPT_REVIEW_v1.0.txt`（逐字未改）+ 双评审 A/B + 第三方裁决。匿名化（见 §5）。
**对照**：v1.0 冻结读数（原 100 单元 `scored_100.tsv` / `metrics.json`）：空段落率、found、端到端直接支持率
（分子/分母写清）逐项对照。出 `part2_dpanel/` 新版本目录，**不改 v1.0 冻结件**。

## 3. Part 3 — H-panel（独立复测面板，REVIEWER_LLM §4.3 四条要求）

### 3.1 抽样总体（重新确定，不继承 v1.0 的 29 层权重）
- 新版 claim/unit 框按 v1.0 冻结帧规则 F-1…F-6 在新版上重建（`part3_hpanel/frame_claims_v2.tsv`、
  `units_frame_v2.tsv`）：86 个组织可映射条目、406 条主张、**2,025 个单元**（v1.0 为 1,617）。
  P-3 后 `rank=0` 单元 102→0，空 snippet 单元 505→0（P-1 回填）。
- **availability / rarity / stage / tissue** 一律按**新版总体**（post-fix 框）取值，作基线分层变量，不随结果
  自由变化；OLD 臂不重新分层、不重算权重（配对在同一批抽中单元上做）。
- **防主张×来源泄漏（只换种子不够）**，两条排除规则（预注册）：
  (a) 排除 v1.0 冻结样本 100 单元中出现的**主张**（按 `(library, cell_type, stage, gene)` 键，89 条）；
  (b) PMID 分组隔离：排除在 v1.0 那 70 个有段落单元里出现 **≥3 次**的 PMID（6 个：39117640, 39952952,
      34445064, 41595581, 36645183, 36277849），剔除其下全部单元。
  剩余 **合格池 = 1,338 单元 / 317 条主张 / 28 个非空层**（报告逐层给出「被排除数」）。
- **抽样**：层 = `(tissue, availability, stage, rarity)`；每非空层 1 个 + 余 72 按最大余额比例分配（Hamilton）；
  层内均匀随机，RNG seed **20261223**；`n=100`。权重 `w_i = N_h/n_h`（N_h 为**合格池**的层大小），
  估计均标「对合格池」。产出 `part3_hpanel/sample_100_units_h.tsv`、`sample_100_allocation_h.json`。

### 3.2 修复前后配对（同一批抽中单元，两臂）
每个抽中单元（claim × 新版 rank r）在两臂上取同一位置 r 的段落：
- **NEW 臂** = 新版 `explain_annotation` 返回列表第 r 位（≤5 位）；无第 r 位 → 无段落（结构性）。
- **OLD 臂** = frozen_old 树 `explain_annotation` 同入参、返回列表第 r 位；不足 r 位 → 无段落（结构性）。
- 两臂在同一 unit_id 上配对；报告逐单元配对表（`part3_hpanel/paired_units.tsv`），列明两臂的 pmid、
  snippet 是否相同、是否空段落。
- OLD 臂 100 个段落中有多少与 NEW 臂逐字相同，如实登记（不做事后替换）。

### 3.3 盲评（遮蔽系统身份与返回顺序）
- 全部 200 个（100 单元 × 2 臂）条目合成**一个匿名评审清单**：匿名 id `H-0001…H-0200`；臂标签不入
  prompt；顺序用 `random.Random(20261223)` 打乱一次后固定。
- 评审只看到：claim_text、四参数（cell_type/gene/tissue/stage）、来源元数据（PMID/journal/year/section）、
  段落 500 字内片段（同 v1.0 口径；空段落用 v1.0 占位串）。prompt = 冻结 `PROMPT_REVIEW_v1.0.txt` 逐字。
- 双评审 A/B 互不可见 → 分歧（verdict 或 scope 不同）由第三方 `gpt-6.1-sol` 按 `PROMPT_ADJUDICATE_v1.0.txt` 裁决。
- 汇总时按匿名 id 对照回（id→unit_id, arm）的私钥映射（`id_map_h.json`），该映射只在汇总脚本内读。

### 3.4 指标（端到端为主；分母照 REVIEWER_LLM §4.4）
每臂各算一套（未加权 + 设计权重加权）：
| 指标 | 分母 |
|---|---|
| 文字返回率 | 100 个抽中单元（端到端） |
| 段落可定位率 | 返回了段落文字的单元（逐字定位回 v3.1 同 PMID chunk；`05_locatability` 同法） |
| 条件直接支持率 | 返回了段落文字的单元 |
| **端到端直接支持率** | **100 个抽中单元（全部）；无文字 = 未交付直接支持** |
| 矛盾证据率 | 100 个抽中单元（另报 / 有段落文字） |
另报：终判分布（5 级）、scope 分布、双评审一致率与 κ、裁决率；OLD vs NEW 配对（同一单元两臂终判对照：
`NEW 更强 / 相同 / NEW 更弱`、McNemar 精确双侧 p）。

**区间口径**：
- 未加权比例：**双侧 95% Clopper–Pearson 精确区间**（明确不是单侧；零事件时另给双侧上端）；
- 设计权重加权估计：给点估计 + **分层 bootstrap（层内重抽，B=2,000，seed 20261223）**区间，并明确标注
  「这是设计权重下的 bootstrap 区间，**不是**设计型（design-based）置信区间；材料不足以给设计型区间」。

## 4. Part 1 的上限与 Part 3 的衔接
Part 1 的 `ceiling` 与 Part 3 的端到端直接支持率并列呈现（不互相替代）：ceiling 说「原文里有没有」，
H-panel 说「检索+返回通道交付了什么」。

## 5. 匿名化与不可事后改动的红线
- 抽样/子集选定后不可增删替换；评审后不可改判；弃用/解析失败如实记 DEVIATIONS。
- 不改 v1.0 冻结件；不改 `kb/` 与线上服务面；不把回填文本当「直接支持」；结论若仍 Direct≈0 → 照实落。
- 可写措辞 / 禁写词照 REVIEWER_LLM §4.5。
- 每一数字须可由本目录脚本 + TSV/JSON 复算（`work/` 下脚本 + 落盘件）。

## 6. 评审器与判读口径
- Reviewer A = `deepseek-v4.1-flash`（provider `custom:LLM_CHANNEL`）；Reviewer B = `qwen3.8-flash`（同 provider）。
  Adjudicator = `gpt-6.1-sol`（provider `LLM_CHANNEL贵点的gpt（便宜的LLM_CHANNEL用不了可以用这个）`）。prompt 均逐字冻结
  （v1.0 两份 + 本复测新增 `PROMPT_CEILING_v1.0.txt` / `PROMPT_CEILING_ADJUDICATE_v1.0.txt`）。
- 温度 0，max_tokens 600（同 v1.0）；解析失败重问（最多 3 次），仍失败记 protocol deviation。
- 6.4 P-2（gene 参数）不在主指标内；另有需要时作**描述性**附注（单列、不当基线）。

## 7. 人类专家校准包（留给 PI）
从本次产出里造（`part3_hpanel/CALIBRATION_PACK/`）：
- **阳性 Direct 校准样本**：Part 1 终判 Direct 的原文 chunk（含出处）、以及 NEW 臂终判 Direct 的返回段落；
- **expression-only 边界样本**：Part 1 终判 Partial(expression_only) 或 scope=expression_only 的条目；
- **随机盲审若干条**：从 H-panel NEW 臂匿名清单里再抽 10 条（seed 20261223）。
每条给：匿名编号、claim、四参数、来源元数据、段落文本、**空白的 verdict/scope 票列**、判据卡（5 级 + scope
定义原文）；票表格式照 v1.0 的 5 级 + scope（`verdict` 一列 5 值、`scope` 一列 4 值、`reason` 一列）。

## 8. 交付物（`/mnt/D/EyeKB/plans/coord_20261223/PARA_RETEST/`）
- `PROTOCOL_PARA_RETEST_v1.0.md`（本文件，冻结）
- `PROMPT_CEILING_v1.0.txt` / `PROMPT_CEILING_ADJUDICATE_v1.0.txt`（新增，冻结）+ 复用 v1.0 两份 prompt（sha 记入 freeze）
- `FREEZE_PRE_REVIEW.sha256`、`FREEZE_IDENTITIES.json`、`OLD_REPRO_CHECK.json`
- `part1_ceiling/`：`diag_subset_25.tsv`、`ceiling_candidates.json`、`reviewer_{A,B}_ceiling.jsonl`、
  `adjudication_ceiling.jsonl`、`ceiling_scored.tsv`、`CEILING_SUMMARY.json`
- `part2_dpanel/`：`dpanel_units_new.tsv`、`reviewer_{A,B}_d.jsonl`、`adjudication_d.jsonl`、`scored_d.tsv`、
  `DPANEL_METRICS.json`
- `part3_hpanel/`：`frame_claims_v2.tsv`、`units_frame_v2.tsv`、`evidence_explain_new.json`、
  `sample_100_units_h.tsv`、`sample_100_allocation_h.json`、`paired_units.tsv`、`review_items_h.jsonl`、
  `id_map_h.json`、`reviewer_{A,B}_h.jsonl`、`adjudication_h.jsonl`、`scored_h.tsv`、`HPANEL_METRICS.json`、
  `CALIBRATION_PACK/`
- `REPORT_KB_PARA_RETEST_20261223.md`
- `MANIFEST.sha256`
