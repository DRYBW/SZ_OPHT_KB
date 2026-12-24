口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# 【KB-SERVER-SWAP-B】按选项 B 换线上 server.py — 执行报告（2026-12-22，卡 t_8e7488c9）

## 0. 一句话结论

**两段都做完**：先把 annotate_matrix 及其两模块搬进仓库（独立 commit `e50c0e3`，门链/探针/四配置与换前逐项持平），
过门后按 ROLLBACK_POINT 备份并换线上（`/mnt/D/EyeKB/mcp_server/server.py` 现为仓库版 `1618b98e…`，补 `corpus_stats.py`，
并带入 `eyekb_states.py`/`ontology_layer.py`），重载 gateway（pid 2672717→4019053，MCP 子进程 4019066，19:15:04 起）
并打真服务探针：**list_tools = 11 个（annotate_matrix 与 get_release_identity 同时在列），11/11 逐工具可用**，
annotate_matrix 真跑一次 6,000 细胞 / 30 簇全 judged（status=ok）。然后 `git push`（a1be4d1..e50c0e3）。
**无退化，未触发回滚。**

## 1. 阶段 1（只动仓库，不动线上）

### 1.1 改了什么（3 文件，+620 行 / 0 删）

| 文件 | 动作 | bytes | sha256 |
|---|---|---:|---|
| `mcp_server/eyekb_tree_matrix.py` | 新建，线上原件逐字节复制 | 17,315 | `e03b51fae52002ca49770a0714d94d2347d6c4cbdf49ddaac1d84ab635344eb9` |
| `mcp_server/tree_matrix_helper.py` | 新建，线上原件逐字节复制 | 9,472 | `bc761d3ba6d7393327632779bb0c94dec8f978571f2a4aebb85632623bee9c9b` |
| `mcp_server/server.py` | +74 行：TREE-WIRE import 段（线上 40–44 行）+ `_ANNOTATE_MATRIX_DOC` + `annotate_matrix()` + `app.tool()(annotate_matrix)`（线上 511–576 行），**逐字原样** | 52,244 → 56,978 | `d6fe0edd…` → `1618b98e4add0f5c1ef3aa1a3601e37773dbf128af10ace050d13f94fd3fa822` |

- 合并脚本：`scripts/merge_annotate_matrix_into_repo.py`（幂等：两处 anchor `count==1` + 已打过就拒绝）。
- `git diff --stat`：`1 file changed, 74 insertions(+)`——**零删除**，其余 10 个工具的行为面字节未动。
- commit：`e50c0e3`（`KB-SERVER-SWAP-B/1 — port the live-only tree channel into the repo … (card t_8e7488c9)`），
  提交前 `git status` 干净（HEAD 前一点 = `a1be4d1`）。

### 1.2 门链（本仓 `tests/run_gates.sh`，PRE vs POST）

跑法（`docs/plans/noregr_20261022/REPORT.md` 记载的前置环境）：
`EYEKB_G3_PY=/home/ubuntu/training-venv/bin/python3 EYEKB_MODEL_DIR=/mnt/D/OcularKB/models/bge-large-en-v1.5 bash tests/run_gates.sh`

| | G3 | G4 | G5 | G6 | G7 | G8 | G9 | G10 | G11 | G12 | G13 | G14 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PRE（HEAD a1be4d1） | ✓0 | ✓0 | ✗2 | ✓0 | ✗2 | ✗2 | ✓0 | ✗1 | ✓0 | ✓0 | ✓0 | ✓0 |
| POST（e50c0e3） | ✓0 | ✓0 | ✗2 | ✓0 | ✗2 | ✗2 | ✓0 | ✗1 | ✓0 | ✓0 | ✓0 | ✓0 |

**逐门 rc 完全相同（gates=12 failed=4，同一组 4 个失败）**，两份日志 diff 只有：`G7-C06 default: 10 tools → 11 tools`
（预期）、`G9 scanned 202 → 204 files`（多两个新文件）、G10 的 switches 名单多 `EYEKB_ANNOTATE_MATRIX`。
- **4 个失败都是换前就有的（PRE 即为 FAIL，与本卡无关）**：G5-C05（marker 库 10 行 sha 漂移，他卡）、
  G7-C01/G8-P01/P02（`kb/markers/markers_cl_alignment_v2_unified.json` ANCHOR_HASH_MISMATCH）、
  G10-R1（`docs/SWITCH_COVERAGE_REGISTRY.tsv` 与服务源码不同步；换前 switches=42，换后 43）。
- 门链日志：`pre/run_gates_PRE.log`、`post/run_gates_POST.log`；结构化对比 `post/PRE_POST_COMPARISON.json`。

### 1.3 工具探针（仓库版 server.py，stdio 实测）

| 探针 | 结果 |
|---|---|
| `scripts/probe_tools.py`（REPO_POST_MERGE） | n_tools=**11**，11 个调用全 OK；annotate_matrix 缺席路径返回 `matrix_not_found` |
| `tests/probe_tool_panel_identity.py --baseline tests/fixtures/tool_panel_baseline_w5e2_20261221.json` | **IDENTITY PASS**（换前/换后都跑，两个 panel digest 都未动；工具清单 10→11） |
| `scripts/probe_tools.py … REPO_ANNOTATE_MATRIX_REAL`（真矩阵 `subsample_counts.h5ad`，RET-v1） | annotate_matrix **status=ok**，len 13,498 |

### 1.4 四配置 + GATE82（`plans/panel_ops_20261203/gate_run.py`，pipeline_env python）

| 配置 | PRE | POST |
|---|---|---|
| optic ON（默认）· arm P | 143/153 · 82 = 59/82 | 143/153 · 59/82 |
| optic ON（默认）· arm A (`EYEKB_STATE_GUARD=0`) | 142/153 · 59/82 | 142/153 · 59/82 |
| `EYEKB_ACT_OPTIC=0` · arm P | 139/153 · 59/82 | 139/153 · 59/82 |
| `EYEKB_ACT_OPTIC=0` · arm A | 138/153 · 59/82 | 138/153 · 59/82 |

四个数 143/142/139/138 与 GATE82 59×4 **与卡面要求逐字一致、换前换后不变**（`post/PRE_POST_COMPARISON.json`）。
原始 JSON：`pre/gate_run/GATES_PRE_{ON,OFF}.json`、`post/gate_run/GATES_POST_{ON,OFF}.json`。

## 2. 阶段 2（过门后换线上）

### 2.1 备份
`pre_swap_backup/` 12 件（cp -p）+ `pre/pre_swap_backup.sha256`；与
`server_swap/ROLLBACK_POINT.json` 逐件对拍 **12/12 一致**。原 `server_swap/live_backup_20261222/` 未动（12 件）。

### 2.2 装（`/mnt/D/EyeKB/mcp_server/`）

| 文件 | 换前 | 换后 | 说明 |
|---|---|---|---|
| `server.py` | `6a12f7ac…`（39,457 B） | **`1618b98e…`**（56,978 B，= 仓库 e50c0e3） | 主换件 |
| `eyekb_states.py` | `431074a4…`（76,200） | `b4c35eaa…`（77,403，= 仓库版） | DIFF §2 所列"共有但不同"；实测 **去 docstring 后 AST 逐字相等**（我自己复核），仅注释/文档串中英差 |
| `corpus_stats.py` | 无 | `5de5e966…`（4,855，= 仓库版） | 仓库独有，**不带则 server.py 起不来**（ImportError） |
| `ontology_layer.py` | 无 | `bc9dc146…`（44,068，= 仓库版） | 仓库独有；仅在 `EYEKB_ONT_LAYER` 指名路由时才 import，当前未设 ⇒ 无表面变化（deployment-parity 补齐） |
| `eyekb_tree_matrix.py` | `e03b51fa…` | 同（未变） | 仓库副本与之逐字节一致 |
| `tree_matrix_helper.py` | `bc761d3b…` | 同（未变） | 同上 |
| 其余 8 件（calllog/eyekb_core/kbgov_vocab/rewrite_cn/run_mcp_server.sh/softflags/species_route/verify_db_path_guard） | — | 未动 | sha 同 `post/live_sha_post_swap.txt` |

**未带 `RELEASE_IDENTITY.json`**：仓库里那份记录本就是陈旧的（记 4,476 文件/`53752c51ae5c`，而 HEAD 早已 5,484 文件/`3804baf792ad`，
且本 commit 又改了字节），带上等于把陈旧身份贴到线上；不带 ⇒ `get_release_identity` 如实报
`release_id` + 握手串 `KB1v2-0.14-kb11a-reasonjoin+unrecorded`（与 DIFF §4 影子实测同形）。列为遗留项（§4）。

换后 `sha256sum -c server_swap/ROLLBACK_POINT.sha256`：恰好 **2 件不匹配（server.py、eyekb_states.py）**、其余 OK——
与"只换这两件"一致；回滚副本 `live_backup_20261222/` 12 件完好。

### 2.3 重载 gateway
- `systemctl --user restart hermes-gateway.service`（`/home/ubuntu/.hermes/config.yaml` 的 `mcp_servers.eyekb` 属它）。
- 旧 MainPID 2672717 → 新 **4019053**（19:15:02）；新 MCP 子进程 **4019066**（19:15:04，`/mnt/D/EyeKB/mcp_server/server.py`）。
- journal 19:15:00 起无 eyekb/mcp/error/traceback 行。

### 2.4 真服务探针（部署件 `/mnt/D/EyeKB/mcp_server/server.py`，training-venv python，stdio）

| 时点 | n_tools | 11 工具 | 握手版本串 |
|---|---|---|---|
| 装完、重载前（`evidence/probe_live_pre_reload.jsonl`） | 11 | 11/11 OK | `…+unrecorded` |
| 重载后（`evidence/probe_live_post_reload.jsonl`） | **11**（含 annotate_matrix 与 get_release_identity） | **11/11 OK** | `…+unrecorded` |

- annotate_matrix 真跑（`evidence/annotate_matrix_live_body.json`）：`status=ok`，tree RET-v1，**6,000 细胞 / 30 簇 / 30 judged（verdicts {'judged': 30}）**。
- **新默认形态确认**（`evidence/probe_live_tiers.json`）：
  - `get_kb_page`：`topic/vascular` 默认 → `view=outline` 1,830 字符（页 38,687 字符）；`detail="full"` → 39,044 字符（= 换前线上）；`detail="slice"` → 1,464（20 行）；`scope="index"` 默认 → 4,158。
  - `get_tissue_composition`：human retina 默认 → `detail=answer` 21,584 字符；`detail="full"` → **84,245**（= 换前线上）；mouse retina 默认 2,886。

### 2.5 push
`git push origin main` → `a1be4d1..e50c0e3  main -> main`（rc=0，工作区干净）。

## 3. 与卡面/DIFF 的偏差（如实登记）

1. 卡面写「把线上独有三件搬进仓库：eyekb_tree_matrix.py + tree_matrix_helper.py + corpus_stats.py」。
   实测（DIFF §2 + 我现取）：**线上独有的第三件是 `verify_db_path_guard.py`**（8,641 B，独立校验脚本，不被 server import）；
   `corpus_stats.py` 本来就只在仓库（文件已在、sha `5de5e966…` 与线上需用值一致）——所以阶段 1 搬的是**两件**（tree 两模块），
   `corpus_stats.py` 在阶段 2 装进线上。`verify_db_path_guard.py` **未搬**（非本卡范围、不被任何模块 import），列为遗留。
2. 卡面写「10 工具逐个探针」/「10/11 逐个可用」：合并后仓库版与线上版都是 **11 个工具**，实测 11/11 可用。
3. G10 的 switches 计数 42 → 43（新模块带来 `EYEKB_ANNOTATE_MATRIX`）。G10 换前即 FAIL（R1 drift，drift 条目数 10→10 不变）；
   registry 未重生成（属他卡/全仓面，见 §4）。
4. **未追加** `docs/CHANGE_CONTROL_G6_INSTANCE.tsv` 变更单行（前例 a1be4d1 也没加；G6 门 PASS，加了反而多一处可失败面）；
   变更控制单以本报告 §1–§3 承担，若协调者要求在 push 前补 G6 行可另开小卡。

## 4. 遗留项 / 待协调者决定

1. **release identity**：`docs/RELEASE_IDENTITY.json` 陈旧（换前就已 stale：记 4,476 文件 / `53752c51ae5c`，HEAD 实为 5,484 文件 /
   `3804baf792ad`）。线上因此显示 `+unrecorded`。要真 release_id：需另一张卡 `scripts/release_identity.py --take --source index`
   重取身份（会写 `docs/RELEASE_IDENTITY.json`）再决定是否装 `mcp_server/RELEASE_IDENTITY.json`（仓库代码支持该 packaged 位置）。
2. **G10 switch 注册表**：`docs/SWITCH_COVERAGE_REGISTRY.tsv` 与源码不同步（换前 42、换后 43；drift 10 条）。
   含新增 `EYEKB_ANNOTATE_MATRIX` 的处置行（默认 ON；`off/0/false/no` 关断）。
3. **`verify_db_path_guard.py`**（线上独有，8,641 B）未镜像进仓库 → 若要做"仓库==线上"全等，需另卡搬并登记。
4. `eyekb_states.py`/`ontology_layer.py` 随换（DIFF 清单内，前者 AST 等、后者未路由）——如协调者认为应保持最小换件，
   可单独回滚这两件（不影响 11 工具与默认形态）。

## 5. 回滚（未触发，备而可用）

```bash
cp -a /mnt/D/EyeKB/plans/coord_20261222/server_swap/live_backup_20261222/. /mnt/D/EyeKB/mcp_server/
rm -f /mnt/D/EyeKB/mcp_server/corpus_stats.py /mnt/D/EyeKB/mcp_server/ontology_layer.py   # 换入的新增件
sha256sum -c /mnt/D/EyeKB/plans/coord_20261222/server_swap/ROLLBACK_POINT.sha256         # 期望 12/12 OK
systemctl --user restart hermes-gateway.service
```
（`live_backup_20261222/` 与 `pre_swap_backup/` 均已验 12/12 == ROLLBACK_POINT。）

## 6. 交付物（`/mnt/D/EyeKB/plans/coord_20261222/server_swap_b/`）

| 路径 | 内容 |
|---|---|
| `REPORT_KB_SERVER_SWAP_B_20261222.md` | 本文件 |
| `scripts/merge_annotate_matrix_into_repo.py` | 阶段 1 合并脚本（幂等） |
| `scripts/probe_tools.py` / `probe_tiers.py` / `probe_annotate_matrix_body.py` | 探针脚本 |
| `pre/` | head、git_status、repo_sha、run_gates_PRE.log、gate_out/、gate_run/GATES_PRE_*.json、pre_swap_backup.sha256 |
| `post/` | run_gates_POST.log、gate_out/、gate_run/GATES_POST_*.json、live_sha_post_swap.txt、PRE_POST_COMPARISON.json |
| `pre_swap_backup/` | 换前 12 件副本（12/12 == ROLLBACK_POINT） |
| `evidence/` | probe_repo_post_merge、probe_repo_annotate_matrix_real、probe_live_pre_reload、probe_live_post_reload、probe_live_tiers、annotate_matrix_live_body、probe_live_annotate_matrix_real（jsonl + 日志） |
| `MANIFEST.sha256` | 本目录 sha 清单（不含自身） |

### 足迹
- 仓库 `/home/ubuntu/EYEKB_REPO`：commit `e50c0e3`（3 文件，+620 行）已 push；工作区干净；`eyekb_core.py`、`kb/`、`kb/markers`、判据均未动。
- 线上 `/mnt/D/EyeKB/mcp_server/`：server.py + eyekb_states.py 更新，corpus_stats.py + ontology_layer.py 新增（14 件现役面，见 `post/live_sha_post_swap.txt`）。
- gateway：`hermes-gateway.service` 已重启（4019053 / MCP 子进程 4019066）；探针一律 `EYEKB_TRACE_DIR=/tmp/...` 隔离，未写生产 trace。
- 未删任何 .bak；`__pycache__` 属运行期。
