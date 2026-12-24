口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# BRIEF · KB-REPOSYNC-20261224 · 同步线上新件到 GitHub 并保持一致

卡：`t_待填`（assignee=AGENT_ROLE，board=pi-briefing）｜协调者：AGENT_ROLE
授权原话（PI 2026-12-24）：「推github吧，保持一致」
仓库：`/home/ubuntu/EYEKB_REPO`（remote `origin https://github.com/DRYBW/SZ_OPHT_KB.git`，public）；HEAD = `edd9582`（12-23 18:26 KB-EVIDCH-FIX；12-24 实测 `git ls-remote origin HEAD` == 本地 HEAD，工作树 clean）。
既有规程（必读）：`docs/REPOSYNC_NOTE_20260927.md`（§4 复检清单）、`docs/W3_CHANGE_CONTROL_CHECKLIST.md`、`docs/DESENS_SCAN_REPORT_20260927.md`、`docs/VERIFY_CONTRACT.md`

## 背景（12-23 18:26 之后的新产出，均在 `/mnt/D/EyeKB/plans/`，尚未入仓）
- `coord_20261223/`：EVIDCH_FIX、PARA_RETEST、EVALCALIB、CLAIM_BOUNDARY、CL_SEMANTICS_R3、B1_PRESCREEN、EXTCOHORT_SCOUT、CN_V4_CANDIDATE_ARCHIVE（含大 h5ad，**不入仓**）、REVIEWER_LLM
- `coord_20261224/`：DECISION_RECORD、PKG/OUT（qwen3.8-max 与 qwen4-max 回稿）、BRIEF、KB_RULING_Q1Q3/、B1_BOUNDARY/、KB_RULING_AMEND/、B1_BOUNDARY_AMEND/
- 12-22：`coord_20261222/`（cn_v4_dev、evalmap_land、P1_MAIN_TABLE_LINEAGE 等）、`refmap_plan_20261201/` 等等——**是否该入仓按 mirror 政策判定**

## 任务

1. **三面对账（先审计后同步）**：repo HEAD `edd9582` ↔ live `/mnt/D/EyeKB` ↔ `origin/HEAD`。
   - 代码面（`mcp_server/` 等）：列逐文件 sha 差异（忽略 `.bak*`、`__pycache__`）；**若 live 有 EVIDCH_FIX 之后的新改动 → 按 recon 表同步；若 repo 更新 → 记录，勿回滚**。
   - `kb/`：实测有大量差异（例：`kb/baselines/choroid.json` repo=Oct-11 7,177B vs live=Sep-24 5,969B）→ **判定哪侧为准（按文件类别分），出 `docs/recon/RECON_20261224.tsv`（逐文件 sha）**；不得盲目双向覆盖。
   - `docs/plans/`：12-22/23/24 的 review-layer 件按 REPOSYNC 政策入仓（md/json/tsv + scripts/ + 小 ledgers；**排除** h5ad/npz/单件 >5MB/.bak/大 raw ledgers，列附录 A 并写原因）。
2. **入仓前扫描**（照既有规则）：敏感面（患者样本号/自产数据/凭据/本机绝对路径/IM id/host）、CJK 四分类与对外英文面、黑话 residue；逐项给扫描报告与 0 残留回证。**红线**：自产数据与衍生结果永不进仓（BMR/YAS 玻璃体等）；公开文献通名不限。
3. **门与复现**：按 `docs/VERIFY_CONTRACT.md` 与 W3 清单跑既有门（干净 clone 里跑，或等价质量门）；报逐项 PASS/FAIL。
4. **提交与推**：分主题 commit（代码 / docs mirror / recon），`git push` 到 origin main；推后 `git ls-remote origin HEAD` 对账回显远端 sha。报告里给 commit 列表 + 远端 sha。
5. **产出**：`/mnt/D/EyeKB/plans/coord_20261224/KB_REPOSYNC/REPORT_KB_REPOSYNC_20261224.md`（对账表 + 扫描报告 + 门读数 + commit 列表 + 未入仓清单）+ `MANIFEST.sha256`。

## 纪律
- 不改 live `/mnt/D/EyeKB` 的源数据（只读）；不改冻结件 sha；不 force-push 不改写历史；不提交大件（repo 体量维持既有上限）。
- 发现 repo 与实现明显冲突/上游口径冲突 → 停车落卡。
- 完成或遇阻必须 `kanban_complete` / `kanban_block`。
