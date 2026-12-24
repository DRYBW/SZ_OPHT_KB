口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# R13 【KB-EVALMAP-LAND】评测映射件落地：盲评 91 行候选 + 出 EVAL_MAPPING_v1

卡：`t_b140830b`（assignee AGENT_ROLE）｜创建 2026-12-22｜PI 批准原话「其他的都可以」
交付目录：`/mnt/D/EyeKB/plans/coord_20261222/evalmap_land/`
上游：`../cl_eval_mapping/02_EVAL_MAPPING_SPEC_v0.1.md`、`02b_EVAL_MAPPING_SCHEMA_v0.1.json`、
`03_ADJUDICATION_PLAN_v0.1.md`、`04_CANDIDATE_UNIVERSE_WORKLIST.tsv`、`06_WORDING_AND_BOUNDARY.md`

---

## 0. 一句话结论

1. **盲评做完**：两名独立审定者（R1/R2，盲评包哈希 `9dba7574…` 先记后开）对 **91 行候选 + 10 行 A4 真值**
   各自独立投票；候选侧行级一致率 **88/91 = 96.70%**，Cohen's κ（三分类）= **0.8607**（**描述性，不设通过线**）；
   3 行分歧（`artery_choroid` / `choriocapillaris` / `vein_choroid`）交**匿名 R3** 裁定 → 3 行全部判「冻结 CL 版本下
   无可接受规范概念映射」→ `confirmed_tiebreak`；**unresolved = 0**。真值侧 10/10 一致（8 有号 / 2 留空，与冻结真值映射逐值相同）。
2. **EVAL_MAPPING_v1 落盘**：`markers_cl_eval_mapping_v1.0.tsv`（**7 必填列** + 8 审计列，91 行，键唯一），
   `ontology_version` 全表固定 `cl/releases/2026-06-08|cl-base.obo|c6274fb6…`，
   sha256 = `e73b1ec681febafd43e722d6ab7243ef5ad68d2d1f7dc88127a148dbda00bf8f`（见 §3）。
   同目录另有 `markers_cl_eval_mapping_v1.0.meta.json`、`eval_truth_map_A4_v1.0.tsv`、`adjudication_log.tsv`、`MANIFEST.sha256`。
   **`markers_cl_alignment_v2_unified.json` 未动**（sha 前后一致，§7 S38）。
3. **A4 post-hoc 单列读数**（`05_A4_POSTHOC_EVALMAP_V1_READINGS.tsv`，`is_main_track=NO`）：
   KB 簇级 38.89% → **50.00%**（9/18），细胞级 34.55% → **69.98%**；公平 marker 基线 27.78% → **55.56%**（10/18），
   细胞级 14.07% → **77.44%**；CN-v2 树臂不变（77.78% / 85.64%），CN-v3 仅诊断不变。
   **树臂与基线套同一套规则**（同一关系函数 + 同一守卫 + 同一分母）。
4. **措辞**：这是**评测体系修订（evaluation-mapping revision）**，**不是** KB 生物学能力提高、**不是 errata / bug 修复**；
   冻结主表（KB 38.89% / CN-v2 77.78% / 基线 27.78%）**永久保留**，本卡未改其一字；94.44% 是外审判定的算术错，不复述。

---

## 1. 审定怎么做的（照 `03_ADJUDICATION_PLAN_v0.1.md` 落地）

| 步骤 | 做法 | 证据 |
|---|---|---|
| 冻结输入快照 | 31 个冻结/R11 输入 sha256 逐一重算并与 R11 记录比对 → 全一致 | `PRECHECK.sha256`，`scripts/01_precheck.py` |
| 建盲评包 | 91 行候选底册、10 行真值标签、79 行统一对齐件原始记录、spec §4 摘录（**删去 A4 读数句**）、审定规则摘录、schema 0.1、CL term 索引、空白票表；**不含**任何 A4 簇号/得分/敏感性列 | `blind_pack/`（10 件），`scripts/02_build_blind_pack.py` |
| 先记哈希再开看 | 盲评包 manifest 冻结并记时，之后才派审定者 | `checks/blind_pack_hash.txt`：`manifest_sha256 = 9dba7574f1b9bfba15586989c8900d3d608c4e0947acf9e1c09a53be90756610`（2026-12-22T17:39:55+0800） |
| 两名独立审定者 | R1 / R2 各自独立提交 91 行候选票表 + 10 行真值票表（列：`production_label_key / evaluation_cl_id / derivation_rule / mapping_evidence / adjudication_note_id / reviewer_id`），各附 attestation | `blind_pack/votes/votes_{candidates,truth}_{R1,R2}.tsv` + `attestation_{R1,R2}.md` |
| 机械对票 | 校验行数 91/10、键唯一且等于底册键集、`reviewer_id` 一致、`mapping_evidence` 非空、`derivation_rule` 在受控词表、非空 CL 号在冻结 OBO 可解析、**票表无任何 A4 得分字样** | `scripts/03_tally.py`（不通过即 exit 2）；结果 `checks/tally_stats.json` |
| 匿名分歧包 | 3 行分歧匿名化为 option A / option B，证据里审定者编号与 `RV-Rn-xx` 记录号**脱敏为 RV-XX**（R3 看不到谁投了什么） | `r3_pack/`（manifest sha256 `de67889e…` 先记后开） |
| 第三名匿名裁定者 R3 | 对 3 行逐行裁定，只给 5 个受控结论（`equals_A / equals_B / third_cl_id / no_acceptable_mapping / unresolved`），不得「再讨论」 | `r3_pack/r3_decisions.tsv` + `attestation_R3.md` |
| 组装映射件 | 2/2 一致 → `confirmed_2of2`；R3 裁定 → `confirmed_tiebreak`；R3 裁不出 → `unresolved` + `unresolved_disagreement`（fail-closed） | `scripts/04_build_mapping.py` |

### 1.1 一致性与票型（**描述性**，κ 不设通过线 —— 口径令）

| 指标 | 候选侧（91 行） | 真值侧（10 行） |
|---|---:|---:|
| 行级 raw agreement（`evaluation_cl_id` 逐字相同，含同为空） | **88/91 = 0.9670** | **10/10 = 1.0000** |
| Cohen's κ（三分类：`same_as_production` / `resolved_by_review` / `no_acceptable_cl_mapping`） | **0.8607**（p_o 0.9670，p_e 0.7633） | —（全一致，κ 无信息） |
| 分歧行 | 3（`artery_choroid`、`choriocapillaris`、`vein_choroid`） | 0 |
| R3 裁定 | 3/3 = `equals_B`（**无可接受规范概念映射**） | 不启动 |
| `unresolved` | **0** | 0 |

- 两条审定者对 79 个 `prod_alignment_status=mapped` 行的判定**全部一致**（`identity_carry`），对 `kept_separate`
  （`conjunctival epithelial cell` → `CL:1000432`，按**标签自身概念**判，未用「它是 layer 父节点」的 K2 方向推理）
  与 9 个 `NOT_IN_UNIFIED_ALIGNMENT` 中的 6 个（`microglial cell`、`oligodendrocyte precursor cell`、
  `fibroblast_choroid`、`melanocyte_choroid`、`SMC_choroid`、`pericyte_choroid`）也一致。
- 分歧的 3 行集中在一个语义问题上：**解剖结构/血管段名（choroid artery / choriocapillaris / choroid vein）能否算
  某个规范细胞类型术语**。R1 判「不能（结构名，非细胞类型）」，R2 判「取血管段对应的内皮术语」，
  R3 逐行复核冻结 OBO 后判**无可接受规范概念映射**（动脉/静脉壁含内皮 + 平滑肌 + 外膜成纤维细胞，标签不专属其一；
  脉络膜毛细血管在冻结版无对应术语，`CL:4052017` 是脑「脉络膜丛」不是眼脉络膜）。按 fail-closed：这 3 行记
  `no_acceptable_cl_mapping`，评分按 `unmappable`，**绝不计 wide**。

---

## 2. 覆盖与状态分布（91/91，无 pending）

| 项 | 数 | 说明 |
|---|---:|---|
| 候选行 | 91 | 键 = `class_name_as_in_CANDIDATE_SET`（91 个唯一） |
| `evaluation_cl_id` 非空 | **86** | 全部可在冻结 OBO 解析 |
| `evaluation_cl_id` 留空（`no_acceptable_cl_mapping`） | **5** | `APC_MHCII_high`、`Proliferating`、`artery_choroid`、`choriocapillaris`、`vein_choroid` |
| `mapping_status` | `same_as_production` 79 / `resolved_by_review` 7 / `no_acceptable_cl_mapping` 5 | 无 `pending_review`、无 `unresolved_disagreement` |
| `reviewer_status` | `confirmed_2of2` 88 / `confirmed_tiebreak` 3 / `unresolved` 0 | 三者和 = 91 |
| `derivation_rule` | `identity_carry` 79 / `parent_term_review` 5 / `name_exact` 2 / `none` 5 | — |
| 真值侧行 | 10 | 8 非空 / 2 留空（`LPC`、`Limb.supra`）；与冻结 `LABEL_MAP_A4_v1.tsv` **逐值相同**，本卡不改真值映射 |

**7 行 `resolved_by_review`（评测映射与生产映射不同；判定为独立的两个人 + 分歧走 R3）**：
`conjunctival epithelial cell → CL:1000432`、`fibroblast_choroid → CL:2000070`、
`melanocyte_choroid → CL:4030000`、`SMC_choroid → CL:0000192`、`pericyte_choroid → CL:0000669`、
`microglial cell → CL:0000129`、`oligodendrocyte precursor cell → CL:0002453`（`07_EVALMAP_TOUCHED_LABELS.tsv`）。
其中**在 A4 卷上被预测到过的只有 `conjunctival epithelial cell`**（簇 4、6、7、8、9），所以 A4 读数变化只经由它发生。
9 个 `NOT_IN_UNIFIED_ALIGNMENT` 候选全部有票（6 给号 + 3 判无可接受），没有「对齐件里查不到就绕过」的行。

---

## 3. EVAL_MAPPING_v1.0 落盘件（列 + 版本 + 版本清单）

落点：`/mnt/D/EyeKB/plans/coord_20261222/evalmap_land/markers_cl_eval_mapping_v1.0.tsv`（**独立文件**；
未写入 `/mnt/D/EyeKB/kb/eval_mapping/`，该晋升步留给后续卡，见 §8）。

| # | 列（必填 7） | 说明 |
|---|---|---|
| 1 | `production_label_key` | 候选集 `class_name`，91 个唯一键 |
| 2 | `production_cl_id` | 冻结生产对齐件给出的 cl_id（kept_separate / no_match / not-in-alignment 为**空串**） |
| 3 | `evaluation_cl_id` | 评测侧评分用 CL 术语；空 = 无可接受映射（评分记 unmappable） |
| 4 | `mapping_status` | `same_as_production` / `resolved_by_review` / `no_acceptable_cl_mapping`（受控词表，无 pending/unresolved） |
| 5 | `mapping_evidence` | 证据类型 + 来源 + `ontology_version` + 审定记录号（`RV-R1-n,RV-R2-n[,RV-R3-Dnn]`）+ 证据文字；**无任何 A4 结果字样**（生成器与验收双方扫描） |
| 6 | `ontology_version` | 全表唯一值 `cl/releases/2026-06-08|cl-base.obo|c6274fb65cdf740b983a06b74cb678814249d7f8e580c2ec9de54bf204a2b1c7` |
| 7 | `reviewer_status` | `confirmed_2of2` / `confirmed_tiebreak`（无 pending、无 unresolved） |

审计列（8）：`plain_label_key`、`production_alignment_status`、`evaluation_cl_name`、`derivation_rule`、
`isa_path`（评测 CL 号到根的 `is_a` 链）、`source_library`、`adjudication_note_id`、`supersedes`（`none`）。

- **键定义的一处必须交代的口径**：spec §3.1 写「`production_label_key` 与候选集 class_name **去库前缀后**的名字一致」，
  但同时要求「唯一（一行一键）」。实测 91 个 `class_name` 里，去前缀的 `plain_label_key` 只有 64 个不同值
  （`AC` 3 次、`Fibroblast` 3 次、`Astro` 3 次等），**不唯一**。本件取 `class_name`（含库前缀，91 唯一）作
  `production_label_key`，并把 `plain_label_key` 保留为审计列 —— 同时满足「91/91 覆盖」与「键唯一」两条硬验收线。
- 26 个带库前缀的键全部继承了同一 CL 号（如 `retina_v6::AC` 与 `AC` 同 CL:0000561），**未合并生产键**（spec §3.5）。
- `isa_path` 由冻结 OBO 机械算出（最短 `is_a` 路径到根），不是审定结论。

**版本清单**：
`MANIFEST.sha256`（本目录全量产物，**排除自身与运行期件**）、
`markers_cl_eval_mapping_v1.0.meta.json`（含 `path_tsv_sha256`、票型分布、一致率/κ、盲评包哈希、冻结源 sha 对照、`supersedes: none`）、
`PRECHECK.sha256` / `POSTCHECK.sha256`（冻结输入开工/收尾 sha 对账，二者一致）。

---

## 4. A4 post-hoc 读数（单列；**不改冻结主表**）

`05_A4_POSTHOC_EVALMAP_V1_READINGS.tsv`：4 臂 × 2 权重 × 2 reading（`FROZEN_MAIN` 对照 / `POSTHOC_EVALMAP_V1` 新读数）= 16 行。
`reading_id=POSTHOC_EVALMAP_V1` 的行 `is_main_track=NO, post_hoc=YES`；只有它记了 `eval_map_version` 与 `eval_map_sha256`。

| 臂 | 权重 | 冻结宽口径 | post-hoc v1 宽口径 | Δ(百分点) | 严格档 v1 | 覆盖率 v1 | 变化簇 |
|---|---|---:|---:|---:|---:|---:|---|
| KB（主臂） | 簇级 (N=18) | 7/18 = **38.89%** | **9/18 = 50.00%** | +11.11 | 9/18 = 50.00% | 72.22% | 4, 9 |
| KB（主臂） | 细胞级 (N=22,042) | 7,615 = 34.55% | **15,424 = 69.98%** | +35.43 | 15,424 = 69.98% | 86.73% | 7,884 细胞改判 |
| CN-v2（树主臂） | 簇级 | 14/18 = **77.78%** | 14/18 = 77.78% | 0 | 11/18 = 61.11% | 88.89% | 无 |
| CN-v2（树主臂） | 细胞级 | 18,877 = 85.64% | 18,877 = 85.64% | 0 | 15,639 = 70.95% | 89.60% | 无 |
| marker 基线 | 簇级 | 5/18 = **27.78%** | **10/18 = 55.56%** | +27.78 | 10/18 = 55.56% | 77.78% | 4, 6, 7, 8, 9 |
| marker 基线 | 细胞级 | 3,102 = 14.07% | **17,070 = 77.44%** | +63.37 | 17,070 = 77.44% | 87.20% | 14,097 细胞改判 |
| CN-v3（**诊断，不得称准确率**） | 簇级 | 13/18 = 72.22% | 13/18 = 72.22% | 0 | 12/18 = 66.67% | 88.89% | 无 |
| CN-v3（诊断） | 细胞级 | 19,232 = 87.25% | 19,232 = 87.25% | 0 | 18,647 = 84.60% | 89.60% | 无 |

- **宽 / 严格 v1 数值相同**：新增命中的簇全部是 `same_cl`（同一 CL 概念），不是 `subsumed` —— 方向与 R11 §05 一致
  （K2「我们更粗」方向已被外审否掉，本件未采用）。
- **过宽祖先守卫对该卷零影响**（`06_GUARD_HOP_CHECK_V1.tsv`）：4 个 `subsumed` 对全部 2 跳
  （`CL:0000575→CL:0000076→CL:0000066` ×2；`CL:0000235→CL:0000145→CL:0000738` ×2），0 对命中根级阻断名单；
  **并列读数**「无跳数上限、无阻断名单的纯 `is_a`」已逐行给出（`pure_isa_wide_n/pct`），本卷与守卫档同值。
- **分母未动**（簇 18 / 细胞 22,042，`abstain` 与 `unmappable` 留在分母）；冻结 `score.py` 的层间口径差异
  （簇级 `present=bool(raw candidate)`；细胞级 `present=bool(pred_cl)`，`score.py:226`）被**逐字复刻**，新旧两列逐行可比。
- **与 R11 §05 敏感性表逐值一致**：8 个 POSTHOC 单元格（4 臂 × 2 权重）的 `wide_n / wide_pct / strict_n / strict_pct`
  与 `cl_eval_mapping/05_SENSITIVITY_A4_READONLY.tsv` 的 `POSTHOC_EVALMAP` 行**完全相同**（验收断言 S28/S29）；
  这是两条独立实现（R11 的 `02_sensitivity.py` 用单条 `EVAL_MAP` 硬编码、本卡 `05_rescore_a4.py` 查 91 行落盘映射件）的互证。
- **自证**：用冻结生产映射（`kept_separate` 仍为空）复算，4 臂 × 18 簇 verdict 与 `PER_CLUSTER.tsv` 逐值相等、
  五类计数与 `FIVE_CATEGORY.tsv` 逐值相等（脚本断言通过后才写新数）。
- 未复述 94.44%（外审判定为算术错 / 重复计分）。

---

## 5. 性质与措辞边界（照 `06_WORDING_AND_BOUNDARY.md` / v0.2 §3）

- **可以说**：这是**评测体系修订**（evaluation-mapping revision）。在冻结外部卷 A4 上，KB 路径 / CN-v2 / 公平 marker 基线
  的原冻结读数分别保留为 38.89% / 77.78% / 27.78%；**在检查 A4 错误案例之后**的修订版重算只作探索性、事后再分析
  （post-hoc 单列），**不构成修订版的独立外部验证**。
- **不得说**：❌「修复后 KB 准确率提高至 50%」❌「泛化性能提高 11.11 个百分点」❌「重新对齐 CL 后模型识别了更多细胞」
  ❌「28 卷回归不降证明普适」❌「没训练模型所以不存在调参/泄漏」❌ errata / bug 修复 / 「修复」。
- `LPC` / `Limb.supra` 措辞：「**在当前冻结的 CL 版本、真值定义及映射规则下，尚无可接受的规范概念映射，记为 unmappable**」
  （两名审定者独立确认，与冻结真值映射一致；不写「永为 unmappable」）。
- `kept_separate` 的 reason 是**生产分类学的父术语**，不是 CL OBO 的 `is_a` 父术语
  （`cl-base.obo` 里 `CL:1000432` 只有父 `CL:0000066`、子 `CL:2000084`）。
- **冻结主表永久保留**：本卡未改 `REPORT_P0_4_A4_20261222.md` §10 的任何一行，也未改 `FIVE_CATEGORY.tsv` / `PER_CLUSTER.tsv` /
  `LABEL_MAP_A4_v1.tsv` / `markers_cl_alignment_v{1,2}.json` / 树件 / marker 库（`POSTCHECK.sha256` 与 `PRECHECK.sha256` 逐行相同）。

---

## 6. 诚实登记的边界与待办（限制段）

1. **「独立审定者」的实现方式**：本卡的两名初审者与匿名 R3 是**三个相互独立的上下文子代理**（各自不知道 A4 读数、
   未获授权也未打开 A4 评分文件，各自出 attestation + 票表内无 A4 得分字样 + 生成器对 A4 字样的强制阻断），
   **不是人类外部审定者**。文件系统层面无法机械阻断子代理读任何路径，故盲法依靠：白名单目录 + 明令红线 +
   attestation 自述 + 票表 A4 字样扫描 + 生成器 fail-closed。**若要对外投稿，建议再由一名与该卷无关的外部 PI/人类复核这
   91 行票表**（票表与盲评包哈希已齐，可直接核）。
2. **5 行无可接受映射里 3 行是 R3 裁出的**（`artery_choroid`、`choriocapillaris`、`vein_choroid`）：这是「解剖结构名
   vs 细胞类型术语」的语义边界，已按 fail-closed 记 `unmappable`；若未来 CL 版本出现脉络膜血管段术语，这 3 行应重审。
3. **7 行 `resolved_by_review` 里 6 行（choroid/optic nerve 增量库）没有在生产对齐件里被审过**：本件给它们号，
   **不等于**改生产对齐件（v2_unified 仍原样）；它们目前只在评测映射侧生效。若后续要把生产对齐件也补齐，属另一张卡。
4. **`production_label_key` 用 `class_name`（含库前缀）而非去前缀 plain 键**（见 §3 说明）：这是为了同时满足
   「91/91 覆盖 + 键唯一」；`plain_label_key` 作为审计列保留，消费方按需取用。
5. **未晋升到 `/mnt/D/EyeKB/kb/eval_mapping/`**：schema 0.1 提案的落点，本卡按任务书产物落
   `coord_20261222/evalmap_land/`。晋升 = 复制 `markers_cl_eval_mapping_v1.0.tsv` + `meta.json` +
   `eval_truth_map_A4_v1.0.tsv` + `MANIFEST.sha256`（sha 已冻结，复制后重跑 `-c` 即可）。
6. **A4 不可再作修订版的独立验证**（外审 §4.1）；下一份外部卷（GSE199013 Pt14，1 供者 + 中央角膜层）也只能支持特定机制复现。
7. `unresolved` = 0 → 限制段写「0」（验收线要求），不是遗漏。

---

## 7. 验收断言（38/38 PASS，`checks/VALIDATION_REPORT.txt`）

| 组 | 断言 | 结果 |
|---|---|---|
| 覆盖/键 | 91 候选 + 10 真值；键唯一且等于底册；truth 键等于 `LABEL_MAP_A4_v1` | S1–S5 PASS |
| 列/词表 | 7 必填列按序在位；无 `pending_review` / `pending`；状态与受控词表相符；`ontology_version` 全表唯一且正确 | S6–S13 PASS |
| 证据 | `mapping_evidence` 全非空；**无任何 A4 得分字样**；所有非空 CL 号在冻结 OBO 可解析；`unresolved` 0；票型三者和=91；`mapping_status` ↔ `evaluation_cl_id` 双向一致 | S14–S21 PASS |
| 票表 | R1/R2 各 91+10 行、键全、A4-free；R3 3 行有证据；`adjudication_log` 3 行；盲评包 manifest 仍验证通过（哈希未变） | S22–S25 PASS |
| 真值侧 | 10/10 与冻结 `LABEL_MAP_A4_v1.tsv` 逐值相同（未改真值映射） | S26 PASS |
| 读数 | 16 行 = 4×2×2；POSTHOC 8 单元格与 R11 §05 逐值相同；FROZEN 8 单元格逐值相同；`is_main_track`/`post_hoc` 标记正确；分母未动；守卫阻断 0 对；纯 `is_a` 并列列齐全；4 个 subsumed 对 2 跳全 PASS | S27–S35 PASS |
| 语义 | touched labels = 7 且全为 `resolved_by_review`；`conjunctival epithelial cell` → CL:1000432 | S36–S37 PASS |
| 冻结件零改写 | **S38：31 个冻结/R11 输入 sha 开工 vs 收尾逐行相同** | S38 PASS |

---

## 8. 文件清单与复算入口

| 文件 | 内容 |
|---|---|
| `00_README.md` | 索引 + 一句话结论 + 引数溯源 + 复算入口 |
| `REPORT_EVALMAP_LAND_20261222.md` | 本报告（审定/映射件/post-hoc 读数/措辞/限制段） |
| `markers_cl_eval_mapping_v1.0.tsv` | **EVAL_MAPPING_v1**（91 行；7 必填 + 8 审计列） |
| `markers_cl_eval_mapping_v1.0.meta.json` | 版本清单 meta（sha、票型、一致率/κ、盲评包哈希、冻结源 sha） |
| `eval_truth_map_A4_v1.0.tsv` | 真值侧同规则配套件（10 行；与冻结真值映射逐值相同，未改） |
| `adjudication_log.tsv` | 3 条分歧裁定记录（option A/B、R3 决定、证据、记录号、日期） |
| `05_A4_POSTHOC_EVALMAP_V1_READINGS.tsv` | A4 post-hoc 单列读数（16 行） |
| `06_GUARD_HOP_CHECK_V1.tsv` | 4 个 subsumed 对的 `is_a` 跳数/阻断名单/守卫 PASS |
| `07_EVALMAP_TOUCHED_LABELS.tsv` | 7 行「评测映射 ≠ 生产映射」清单 |
| `blind_pack/` | 盲评包（10 件 + `votes/` R1/R2 票表与 attestation）+ `MANIFEST_BLIND_PACK.sha256` |
| `r3_pack/` | 匿名裁定包（请求表、R3 决定、attestation）+ `MANIFEST_R3.sha256` |
| `PRECHECK.sha256` / `POSTCHECK.sha256` | 冻结输入开工/收尾 sha 快照（应逐行相同） |
| `checks/` | `tally_stats.json`、`mapping_build.json`、`rescore_v1.json`、`VALIDATION_REPORT.txt`、两个 pack 哈希 |
| `scripts/01..06_*.py` | 复算脚本（只读输入，幂等） |
| `MANIFEST.sha256` | 本目录全量产物 sha256（最后生成，排除自身与运行期件） |

复算入口（全部幂等、只读冻结件）：

```bash
cd /mnt/D/EyeKB/plans/coord_20261222/evalmap_land
/usr/bin/python3 scripts/01_precheck.py        # 冻结输入 sha 快照 → PRECHECK.sha256
/usr/bin/python3 scripts/02_build_blind_pack.py # 盲评包（会重置 votes/ 目录之外的包文件；票表请勿重跑覆盖）
/usr/bin/python3 scripts/03_tally.py           # 机械对票（断言 + 一致率/κ + 匿名分歧包）
/usr/bin/python3 scripts/03b_build_r3_pack.py  # 匿名 R3 包
/usr/bin/python3 scripts/04_build_mapping.py   # EVAL_MAPPING_v1 + truth map + meta + adjudication_log
/usr/bin/python3 scripts/05_rescore_a4.py      # A4 post-hoc 读数（先自证）
/usr/bin/python3 scripts/06_checks.py          # 38 条验收断言 + POSTCHECK.sha256
sha256sum -c MANIFEST.sha256                   # cwd 必须在本目录
```

> 注意：`02_build_blind_pack.py` 会重建盲评包并重算包哈希；本地复算时若已存在 `blind_pack/votes/`，
> 请先备份票表，或只跑 `03`→`06`（票表与盲评包哈希已冻结在 `checks/`，不依赖重跑 `02`）。

---

## 9. 引数溯源

| 数字/结论 | 脚本 | 源（文件 → 列） |
|---|---|---|
| 票表 91/10 行、一致率 88/91、κ 0.8607、分歧 3 行 | `scripts/03_tally.py` | `blind_pack/votes/votes_{candidates,truth}_{R1,R2}.tsv` → `evaluation_cl_id`（与 `blind_pack/01_*` 的 `prod_cl_id` 比对分类） |
| R3 3 行裁定 | `scripts/03_tally.py`→`03b`→`04` | `r3_pack/r3_decisions.tsv` → `decision` / `chosen_cl_id` / `r3_evidence` |
| `mapping_status` 79/7/5；`reviewer_status` 88/3/0；`derivation_rule` 79/5/2/5 | `scripts/04_build_mapping.py` | 票表比对 + `04_CANDIDATE_UNIVERSE_WORKLIST.tsv` → `prod_cl_id`/`prod_alignment_status` |
| 非空 CL 号全部可解析 | `scripts/06_checks.py` S16/S17 | `cl-base.obo`（`load_cl`，3335 term） |
| KB 9/18 50.00%、15,424 69.98%；基线 10/18 55.56%、17,070 77.44%；树臂不变 | `scripts/05_rescore_a4.py` | `PER_CLUSTER.tsv`（`kb_top_candidate_raw`/`baseline_top1`/`tree_*_leaf`,`truth_cl`,`n_cells`）+ `LABEL_MAP_A4_v1.tsv` + `truth_per_cell.tsv` + `cell_cluster.tsv` + `markers_cl_eval_mapping_v1.0.tsv` + `cl-base.obo`（`is_a`） |
| 变化簇 4,9 / 4,6,7,8,9；改判细胞 7,884 / 14,097 | `scripts/05_rescore_a4.py` | 同上（逐簇/逐细胞 verdict 前后比较） |
| 4 个 subsumed 对全 2 跳、0 阻断 | `scripts/05_rescore_a4.py` | `cl-base.obo` `is_a:` → `06_GUARD_HOP_CHECK_V1.tsv` |
| 冻结五类计数复算 = 盘上读数 | `scripts/05_rescore_a4.py`（断言） | `FIVE_CATEGORY.tsv`、`PER_CLUSTER.tsv` |
| 38 条断言全 PASS；冻结件零改写 | `scripts/06_checks.py` | `PRECHECK.sha256` vs `POSTCHECK.sha256`，`checks/VALIDATION_REPORT.txt` |
