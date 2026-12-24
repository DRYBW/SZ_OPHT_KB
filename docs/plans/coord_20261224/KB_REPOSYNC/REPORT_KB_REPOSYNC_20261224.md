口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# REPORT · KB-REPOSYNC-20261224 · 同步线上新件到 GitHub 并保持一致

| 卡：`t_4de09a8b`（assignee=AGENT_ROLE，board=pi-briefing）｜协调者：AGENT_ROLE（协调位）
- 授权原话（PI 2026-12-24）：「推github吧，保持一致」
- 仓库：`/home/ubuntu/EYEKB_REPO`（remote `origin https://github.com/DRYBW/SZ_OPHT_KB.git`）
- 上游任务书：`/mnt/D/EyeKB/plans/coord_20261224/BRIEF_KB_REPOSYNC_20261224.md`
- 执行日期：2026-12-24

---

## 1. 三面对账（先审计后同步）

### 1.1 repo ↔ origin

| 面 | 读数 |
|---|---|
| 开工时 repo HEAD | `edd9582`（2026-12-23 18:26:12 +0800，KB-EVIDCH-FIX/1） |
| 开工时 `git ls-remote origin HEAD` | `edd9582424183eb07d7483046c398d6c2c2bf359` = 本地 HEAD |
| 开工时工作树 | clean（`git status --porcelain` 空） |
| 结论 | 无待推链、无历史分叉；本轮为**纯增量**提交（不改写历史、不 force-push） |

### 1.2 代码面（`mcp_server/` 等）

逐文件 sha256（忽略 `.bak*` / `__pycache__`）：

| 面 | repo | live | same | diff | only_repo | only_live |
|---|---|---|---|---|---|---|
| `mcp_server/` | 15 | 14 | **13** | **0** | 2 | 1 |

- **EVIDCH_FIX（12-23 18:26）之后线上无新代码改动**：`mcp_server/server.py`（57,485 B）与 `mcp_server/eyekb_core.py`（149,749 B）两侧 sha256 全等（`5b3169a3…` / `35213e4b…`），线上 mtime 18:22 早于仓内提交 18:26 ⇒ **代码面无需同步**（也不回滚）。
- `only_repo` 2 件 = `mcp_server/__init__.py`、`__main__.py`（仓侧包壳，线上无）。
- `only_live` 1 件 = `mcp_server/verify_db_path_guard.py`（10-15 的线上验证脚本，硬编码线上绝对路径，按既有惯例不入镜像）——登记，不采。
- 其余面（clients/scripts/evals/figures/pipeline/tests）的差异均为**历史性仓侧/线上分叉**（仓侧有自有 tests、pipeline、镜像脚本），12-23 18:26 之后**无新写入**（`find /mnt/D/EyeKB -newermt '2026-12-23 18:00'` 全量枚举：只剩 mcp_server 两件（与仓等）、kb/link_registry（= HEAD 已含）、kb/markers README（= HEAD 已含）、logs、plans/）⇒ 记录，不动。

### 1.3 `kb/`（逐文件 sha 全表）

`docs/recon/RECON_20261224.tsv`（386 行，覆盖 kb 370 + mcp_server 16）：

| 状态 | kb 件数 | 判定（按文件类别） |
|---|---|---|
| MATCH | 111 | 两侧逐字节相同 |
| REPO_NEWER | 103 | **仓侧为准**：仓面是该 kb 的**英文对外面/译写版**（例 `kb/baselines/*.json`：字段结构同 live，正文英文、`t2_fields` 补了 8 个键，repo 7,177 B / live 5,969 B），并在 live 之后叠了仓侧修正（12-17 provenance errata、12-21 library_id、12-14 optic-nerve v12 marker）。**不回滚**（拿 live 覆盖会拆掉英文面与这些仓侧编辑） |
| LIVE_NEWER | 2 | **线上更新，本轮不自动同步，登记待办**（见 §1.3.1） |
| ONLY_REPO | 6 | 仓侧新增件（`kb/ontology/*`、`kb/baselines/_tissue_source_label_crosswalk_v1.json`、priors 一份）→ 保留 |
| ONLY_LIVE | 148 | 线上独有（`kb/states/` 99、`kb/registry/` 14、`kb/known_issues/` 14、`kb/literature_db/` 13、`kb/markers/` 5、`kb/holdout/` 2、`kb/link_registry/out/` 1）。**不入镜像**：kb 镜像是"选择性 + 译写"快照而非字节镜像；逐件登记于 recon 表 |

> 结论一句话：`kb/` 不是字节镜像面，**不做双向覆盖**；两侧各自为准，差异全量登记，唯二的"线上更新"两件按待办上报。

#### 1.3.1 两件 LIVE_NEWER（不擅动、上报）

1. `kb/literature_db/EYEKB_DB_POINTER.yaml`：repo=2026-10-11（默认库 `role: default` = **v2.4.2_2026-09**），live=2026-12-11（**多出 v2.6-dev / v2.7-dev / v2.8-dev / v3.0 / v3.1_2026-12 五块；live 的 default 已是 v3.1_2026-12**，3,916 篇 / 256,495 块）。
   - **不改的理由**：① 仓面指针被多条门硬钉在 v2.4.2（`tests/gate_mcpdesc_corpus.py` 的 G11 fallback 身份、`tests/gate_library_pin_consistency.py` G13、`docs/W3_PIPELINE_REGISTRY.tsv` L1-33 行）；② 改指针要连带重译 5 个块的英文面 + 重锚 W3 行 + 重跑 G11/G13/G3 黄金 41（仓库体只带 `v2.4.2_2026-09_slim` 语料件），属**独立一轮换库卡**，不在"镜像同步"范围。
   - 现状已在仓内留下一处不一致（`docs/wiki/INDEX.md` / `KEY_FINDINGS.md` 的 CORPUSONE 注记写"内部运行默认已到 v2.6-dev"，而指针 default 仍 v2.4.2）——**属存量**，本轮只登记不改。
2. `kb/species_route/VOLUME_SPECIES_REGISTRY_v1.tsv`：live=12-07（1,280 B），repo=10-12（2,329 B）。同属"译写面 vs 线上稿"的版本差，登记待办，不擅改（该件参与 species 路由，改动须随 G 门复跑）。

### 1.4 `docs/plans/`（本轮镜像面）

12-23 18:26 之后新产出的 review-layer 件（+ 12-22 批）：

| 根目录 | 收件 | 收量 |
|---|---|---|
| `plans/coord_20261222/` | 313 | 9.24 MB |
| `plans/coord_20261223/` | 413 | 16.61 MB |
| `plans/coord_20261224/` | 90 | 8.35 MB |
| `plans/p0_4_external_run/` | 88 | 12.11 MB |
| `plans/kb9_act_20260930/ledgers/`（增量 2 件） | 2 | 0.00 MB |
| **合计** | **906** | **46.31 MB** |

- **`p0_4_external_run/` 判定**：12-22 的卡目录（7.5 GB，主体是 h5ad/h5/权重类），带 `09_report/REPORT_P0_4_A4_20261222.md`、门与审批件 → 按 mirror 政策**只收文本面**（88 件），7,915 MB 二进制不进。
- **不入仓（附录 A）**：180 件 = 二进制扩展名 174 件（8,321.7 MB：h5ad/h5/h5ad/h5/rds/矩阵/图片等）+ 单件 >5 MB 6 件（108.6 MB，明细见附录 A）。`.bak*` / `__pycache__` / 隐藏件：0 件命中（源侧本就没有）。
- **范围外**（不在本卡 12-22/23/24 口径内，未动）：`plans/coord_20261220`（4,589 件 / 617 MB）、`plans/coord_20261221`（878 件 / 27 MB）、`plans/refmap_plan_20261201`、`plans/tree_expand_20261203`——登记，待协调者定。

---

## 2. 入仓前扫描与脱敏

规则源：`/home/ubuntu/eyekb_desensitize_v4_reposync3.py`（09-28 起的 v4；规则值不落字面，代号表沿用 `docs/plans/repo_sync2_20260928/scripts/DESENS_RULES_codename.md`）。

### 2.1 内容脱敏（仅作用于本轮 906 件新件，存量不擅动）

| 代号 | 语义 | 命中（替换次数） |
|---|---|---|
| R04 | 渠道商 A 家族 | 721 |
| R06 | 渠道商 C | 212 |
| R08 | 外部裁决 LLM 别名 | 203 |
| R13 | 第三方联系邮箱 | 124 |
| R12 | 内部 agent profile 名 | 86 |
| R14 | 内部服务端口（散文类） | 2 |
| R09 | IM 平台名 | 1 |
| R15 | 本地代理端口（散文类） | 1 |
| R01/R02/R03/R05/R07/R10/R11/R16 | 自家样本号 / chat_id / 主机名 / 渠道 B·D / 密钥形态 / 本地 LLM 栈 / 会话 id | **0** |
| **合计** | 命中文件 **125** / 906 | **1,350** |

- **改名**：目录 1 个 + 文件 2 个 —— `coord_20261223/<R08 词干>_cnv4/` → `coord_20261223/REVIEWER_LLM/`；`DECISION_RECORD_20261223_<R08 词干>_cnv4.md` → `…_REVIEWER_LLM.md`；`<R08 词干>63_send.py` → `REVIEWER_LLM63_send.py`（沿用 09-27/09-28 先例：目录名不带裁决商词干）；正文内 23 件路径引用同步替换，路径与目录名逐字对应。
- **复扫**：v4 规则对 906 件复扫 = **0 命中 0 改名**（幂等）。
- **结构校验**：json 186 + jsonl 32（2 件 `shadow_flags.jsonl` 末行是源侧 `#` 注释行，源即如此、非脱敏所致）+ py 197（`py_compile` 0 失败）+ sh 12（`bash -n` 0 失败）。

### 2.2 敏感面

| 项 | 本轮 906 件命中 |
|---|---|
| 密钥形态（sk-/ghp_/github_pat_/PRIVATE KEY） | **0** |
| 主机名 | **0** |
| IM chat_id | **0** |
| 会话/追踪 id 形态 | **0** |
| 第三方邮箱（残余） | 1 处 = **误报**：R 语言 S4 槽位取值语法（`p0_4_external_run/logs/dump_rds_meta.R` 里取 `meta.data` 槽位的 `@` 写法），非邮箱 |
| `/home/ubuntu` 本机路径 | 757 处（仓内 `docs/plans` 其余存量 30,742 处 / 920 件，属仓内既定写法，非新增面性质） |
| 自产数据/患者样本号 | **0**（BMR/YAS/DR 样本号形态全零命中；`p0_4` 是公开数据 GSE299152 队列的派生表，含 donor 级公开元数据，无自产数据） |

### 2.3 自家数据 token 永久门（T7 八类）

- 写作面（docs/**）本轮新件：**HARD = 0**；ADVISORY = 2（CAT-H 文献通名级，逐条可留）。
- 存量写作面 HARD 23 件（`docs/plans/replay_step2_20261214/*`、`docs/wiki/USER_DIRECTIVE_20260928_eyekb_improve_wave.md` 等）为**本轮前既有**，登记不擅动。

### 2.4 CJK 与对外英文面

- 新件 CJK：277 件 / 225,542 字（内部层 `docs/plans/` 惯例：仓内该目录存量 1,585 件 / 2,078,620 字）。**属内部 review 层，不改写、不机器翻译**。
- 对外英文面（README / mcp_server 描述 / docs/wiki）：**本轮零触碰**，无新增中文面。

### 2.5 黑话残留

- `拍板|派卡|波次|收口|判读卡`：20 件 / 24 处（全在 `docs/plans/` 内部层）。该禁则按先例只适用于 README / pipeline 对外文本——本轮不改对外文本，故登记不判失败。

---

## 3. 门

### 3.1 全套 `tests/run_gates.sh`（`EYEKB_GATE_OUT=/tmp/gate_out_rs20261224`）

| 门 | rc | 判定 | 归属 |
|---|---|---|---|
| G4 verify_pipeline（三字节锚） | 0 | **PASS** | — |
| G6 gate_change_control（八机检） | 0 | **PASS** | — |
| G9 gate_preimage_ref_immutable | 0 | **PASS** | — |
| G11 gate_mcpdesc_corpus | 0 | **PASS** | — |
| G12 gate_cittitle_meta | 0 | **PASS** | — |
| G13 gate_library_pin_consistency | 0 | **PASS** | — |
| G14 gate_state_layer_two_channels | 0 | **PASS** | — |
| G3 verify_repro（黄金 41） | 3 | INCONCLUSIVE：嵌入模型依赖缺失 → 退回 lexical_fallback | 环境（与本轮 docs-only 改动无关） |
| G7 gate_ontology_layer | 3 | ENV_ERROR（无 `mcp` 模块）+ 1 项**存量** FAIL：`G7-C01` 锚 `kb/markers/markers_cl_alignment_v2_unified.json` hash 不匹配（该件 12-14 commit `cff6efa` 改过、ontology manifest 未重锚） | 存量 / 环境 |
| G5 gate_registry | 2 | FAIL：`G5-C05` **21 行**登记 sha 与线上不符（L1-01…，12-21 Q2-1 library_id 改件后未重锚） | **存量** |
| G8 gate_ontlayer_portability | 2 | FAIL：2 项（锚/可移植） | **存量** |
| G10 gate_switch_coverage | 1 | FAIL：`R1` 开关登记与源码漂移 | **存量** |

### 3.2 存量归因（隔离验证）

在 `git worktree add /tmp/rs_head_check HEAD`（= 未含本轮改动的干净 HEAD）上复跑 G5 / G8 / G10：**同样的 FAIL、同样的行与计数** ⇒ 上述 5 项失败均**非本轮改动所致**，本轮（docs-only + recon 表）对三门的读数零影响。

> 说明：本轮是文档/镜像面改动，不触 `mcp_server/`、`kb/`、`tests/`、`docs/W3_*`，所以 G4/G6/G9/G11~G14 全绿；三项存量 FAIL 与 G3/G7 的环境前提属**既有债**，登记待协调者另卡处理（各自已有责任卡）。

---

## 4. 提交与推送

分主题 commit（线性、不改写历史）：

| # | 主题 | 内容 |
|---|---|---|
| 1 | `KB-REPOSYNC-20261224/1` | docs/plans 镜像：coord_20261222 / coord_20261223 / coord_20261224 / p0_4_external_run（文本面）/ kb9_act 增量 ledgers（906 件，脱敏后） |
| 2 | `KB-REPOSYNC-20261224/2` | `docs/recon/RECON_20261224.tsv`（kb+mcp 386 行三面对账）+ `docs/recon/REPOSYNC7_INTAKE.sha256`（906 行收录面 sha 台账） |
| 3 | `KB-REPOSYNC-20261224/3` | 本卡报告与 MANIFEST（`docs/plans/coord_20261224/KB_REPOSYNC/`） |

- 推送：`git push origin main`（非 force）。
- commit 列表与推送后 `git ls-remote origin HEAD` 回显：见本文 §4.1（推送后回填）。

### 4.1 终态回显

| 项 | 值 |
|---|---|
| commit 1（docs/plans 镜像） | `8fddc3a` |
| commit 2（recon + intake 台账） | `bdd86c8` |
| commit 3（本卡报告 + MANIFEST） | `2f1fdea` |
| `git push origin HEAD:main` | `edd9582..2f1fdea  HEAD -> main`（非 force，线性快进） |
| 推送后 `git ls-remote origin HEAD` | `2f1fdeae0c8f447ebfffeeef3abf199ae348efc6` |
| 后续 ack commit（push ack + MANIFEST 刷新） | 见 `PUSH_ACK_20261224.txt` 与看板 t_4de09a8b 完成摘要（终态远端 sha 以看板 summary + `git ls-remote` 为准） |

台账：`MANIFEST.sha256`（本目录，仓根相对路径，`sha256sum -c` 可复跑）；`PUSH_ACK_20261224.txt`（ls-remote 原文）。

---

## 5. 未入仓清单（附录 A · 摘要）

| 类型 | 件数 | 体积 |
|---|---|---|
| 二进制扩展名（h5ad / h5 / rds / 矩阵 / png / pdf / gz / zip…） | 174 | 8,321.7 MB |
| 单件 > 5 MB | 6 | 108.6 MB |

> 单件 >5 MB 明细：`coord_20261222/cn_v4_dev/05_a4_tree/a4_CN-v4/work/map.json`（21.4 MB）、`coord_20261223/CN_V4_CANDIDATE_ARCHIVE_20261223/05_a4_tree/a4_CN-v4/work/map.json`（21.4 MB）、`coord_20261223/EXTCOHORT_SCOUT/work/cxg_datasets_20261223.json`（10.1 MB）、`coord_20261224/SCOUT2/work/cxg_datasets_20261224.json`（10.1 MB）、`p0_4_external_run/06_tree/A4_CN-v2/work/map.json`（21.1 MB）、`p0_4_external_run/06_tree/A4_CN-v3/work/map.json`（24.5 MB）。
> 全量明细：工作区 `intake_excluded.tsv`（180 行）已随本卡报告摘要列入，可按同规则重跑复现。

---

## 6. 遗留与上报（协调者/ PI 裁量）

1. **RAG 指针换库（LIVE_NEWER-1）**：线上 default 已到 `v3.1_2026-12`，仓面仍 `v2.4.2_2026-09`（被 G11/G13 钉住）。要不要跟、跟到哪一代 = 另立卡（换库 + 英语面译写 + W3 重锚 + 黄金 41 复跑）。
2. **`kb/species_route/VOLUME_SPECIES_REGISTRY_v1.tsv`（LIVE_NEWER-2）**：线上 12-07 版 vs 仓面 10-12 版，登记待办。
3. **`kb/` 148 件 ONLY_LIVE + 103 件 REPO_NEWER**：kb 镜像非字节镜像，全量登记于 `RECON_20261224.tsv`；若要拉齐，须先定"译写面 refresh"规则（属换库级工程）。
4. **存量门债 5 项**：G5（21 行 stale 登记）、G8（2 项）、G10（R1 漂移）、G7-C01（marker 12-14 改动未重锚）、G3/G7 环境前提（嵌入模型依赖 / mcp 模块）。均非本轮所致（已在 HEAD worktree 复现）。
5. **范围外 plans 目录**：`coord_20261220/21`（合计 5,467 件 / 644 MB）未入仓，等协调者定。

---

## 7. 纪律自检

- 未改 live 源数据（本轮 live 侧只写本卡产物 `plans/coord_20261224/KB_REPOSYNC/`）。
- 未改冻结件 sha；未 force-push；未改写历史。
- 未提交大件（收件最大单件 3.9 MB；>5 MB 全排）。
- 未动存量仓内文件（`git status` 开工时 0 modified；执行中一次 T7 复扫误写已 `git checkout --` 复原，见 §3 注）。
- 完成或遇阻：本报告落盘后 `kanban_complete`。
