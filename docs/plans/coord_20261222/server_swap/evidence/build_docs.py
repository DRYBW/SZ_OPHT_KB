
import os, json, hashlib, subprocess
OUT="/mnt/D/EyeKB/plans/coord_20261222/server_swap"
EV=os.path.join(OUT,"evidence")
def sha(p):
    h=hashlib.sha256(); h.update(open(p,'rb').read()); return h.hexdigest()
L="/mnt/D/EyeKB/mcp_server"; R="/home/ubuntu/EYEKB_REPO/mcp_server"
live=[f for f in sorted(os.listdir(L)) if os.path.isfile(os.path.join(L,f)) and '.bak' not in f and not f.startswith('__')]
repo=[f for f in sorted(os.listdir(R)) if os.path.isfile(os.path.join(R,f)) and not f.startswith('__') and not f.endswith('.pyc')]
shared=sorted(set(live)&set(repo)); lon=sorted(set(live)-set(repo)); ron=sorted(set(repo)-set(live))
def cmp(f):
    return "相同" if sha(os.path.join(L,f))==sha(os.path.join(R,f)) else "不同"
ftable="\n".join(f"| {f} | {os.path.getsize(os.path.join(L,f))} | {os.path.getsize(os.path.join(R,f))} | {cmp(f)} |" for f in shared)
lonrows="\n".join(f"| {f} | {os.path.getsize(os.path.join(L,f))} | `{sha(os.path.join(L,f))[:16]}…` |" for f in lon)
ronrows="\n".join(f"| {f} | {os.path.getsize(os.path.join(R,f))} | `{sha(os.path.join(R,f))[:16]}…` |" for f in ron)
# probe jsonl
pf=[json.loads(l) for l in open(os.path.join(EV,"probe_func_live_vs_shadow_20261222.jsonl"))]
live_p=[x for x in pf if x["label"]=="live"][0]; sh_p=[x for x in pf if x["label"].startswith("shadow")][0]
tools=sorted(set(live_p["tools"])|set(sh_p["tools"]))
rows=[]
for t in tools:
    a=live_p["calls"].get(t,{}); b=sh_p["calls"].get(t,{})
    rows.append((t, a.get("status","ABSENT"), a.get("len",""), a.get("sha12",""), b.get("status","ABSENT"), b.get("len",""), b.get("sha12","")))
ptable="\n".join(f"| {t} | {s1} | {l1} | {str(d1)[:12]} | {s2} | {l2} | {str(d2)[:12]} |" for t,s1,l1,d1,s2,l2,d2 in rows)
git_head=subprocess.run(["git","-C","/home/ubuntu/EYEKB_REPO","rev-parse","HEAD"],capture_output=True,text=True).stdout.strip()
git_st=subprocess.run(["git","-C","/home/ubuntu/EYEKB_REPO","status","--short"],capture_output=True,text=True).stdout.strip()
doc = f"""口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# 【KB-SERVER-SWAP】交换前差异清单 + 停手落卡（2026-12-22，卡 t_d6aa578b）

**状态：停在第 2 步（差异已列清，未交换、未改任何线上文件、未重载服务）。**
停手触发：第 2 条「若仓库版确有 annotate_matrix 缺口，先停手落卡问，不许擅自补实现」——实测缺口**成立**且比卡片背景更大（见 §4、§5）。

## 0. 一句话结论

仓库版 `server.py` **没有** `annotate_matrix`（tree-matrix 第二判通道整体不在仓库：`eyekb_tree_matrix.py`、
`tree_matrix_helper.py` 两模块都只活在线上目录）；且它不是单文件可换——`import corpus_stats` 在线上目录不存在，
换前必须先补 `corpus_stats.py`，否则起不来。另有 2 个工具（`get_kb_page`、`get_tissue_composition`）默认输出形态不同。
⇒ 按卡面第 2 条停手，请裁：是否接受丢 `annotate_matrix` + 补 `corpus_stats.py` 后换（选项见 §7）。

## 1. 交换对象两份文件的身份（现取，2026-12-22）

| 文件 | 路径 | bytes | sha256 | git blob/备注 |
|---|---|---:|---|---|
| 线上 server.py | `/mnt/D/EyeKB/mcp_server/server.py` | 39457 | `{sha(os.path.join(L,'server.py'))}` | 2026-12-07 13:04 mtime；含 tree-wire（12-06） |
| 仓库 server.py | `/home/ubuntu/EYEKB_REPO/mcp_server/server.py` | 52244 | `{sha(os.path.join(R,'server.py'))}` | git HEAD = `{git_head}`；mtime 2026-11-19 23:31 |
| 仓库工作区 git status | — | — | — | `{git_st.replace(chr(10),' ; ')}`（他卡未提交改动，本卡未动） |

## 2. 部署面文件差异（线上 12 件 vs 仓库 mcp_server 非 dunder 11 件）

共有 9 件：

| relpath | 线上 bytes | 仓库 bytes | 内容 |
|---|---:|---:|---|
{ftable}

- `eyekb_states.py`：sha 不同（76200 vs 77403），但**去掉 docstring 后 AST 完全相等**（`ast.dump` 逐字同，181,735 字符）——
  仅为注释/文档字符串中英改写，**非功能差异**（实测影子用线上 76200 版照常跑通全部 10 工具）。
- `eyekb_core.py` 已是同一份（`21418c65…`，2026-12-21 core 迁移后 repo==live，R1 manifest 已登记）。
- `kbgov_vocab.json.gz` 1,000,201 B 两侧相同。

线上独有 3 件（仓库**完全没有**）：

| 文件 | bytes | sha256 前 16 |
|---|---:|---|
{lonrows}

仓库独有 4 件（非 dunder）：

| 文件 | bytes | sha256 前 16 |
|---|---:|---|
{ronrows}

（另有 dunder 文件 `__init__.py`/`__main__.py` 仅仓库有，线上无。）

## 3. 工具清单（真实 MCP `list_tools`，stdio 探针，非静态扫描）

探针：`evidence/probe_list_tools.py` → `evidence/probe_list_tools_20261222.jsonl`；解释器 `/home/ubuntu/training-venv/bin/python`。

| 侧 | n_tools | 工具 |
|---|---:|---|
| 线上（现役） | 10 | annotate_disease_state, **annotate_matrix**, explain_annotation, get_disease_prior, get_kb_page, get_tissue_composition, query_cell_state, query_disease_state, query_marker, search_literature |
| 仓库版 | 10 | annotate_disease_state, explain_annotation, get_disease_prior, get_kb_page, **get_release_identity**, get_tissue_composition, query_cell_state, query_disease_state, query_marker, search_literature |

- 并集 11 个工具；共有 9 个；**live-only = `annotate_matrix`**；**repo-only = `get_release_identity`**。
- （卡片写「12 个工具逐个可用」与实测不符：两侧各 10，并集 11；本文件按实测登记，请以本表为准。）
- server 版本串：线上 `KB1v2-0.14-kb11a-reasonjoin`；仓库 `KB1v2-0.14-kb11a-reasonjoin+53752c51ae5c`（读 `docs/RELEASE_IDENTITY.json`）。

## 4. 单文件直换实测：起不来（第 1 个硬缺口）

影子目录 `/tmp/swap_shadow/`（线上 mcp_server 全量副本 + 只替换 `server.py` 为仓库版；`kb`/`clients` 软链到线上只读数据）：

```
$ /home/ubuntu/training-venv/bin/python /tmp/swap_shadow/mcp_server/server.py
Traceback (most recent call last):
  File ".../server.py", line 52, in <module>
    import corpus_stats  # bundled-corpus numbers for the description below
ModuleNotFoundError: No module named 'corpus_stats'
```

⇒ **换 server.py 至少还要补 `mcp_server/corpus_stats.py`（仓库独有，4,855 B，`5de5e966…`）**；否则整个服务起不来。
（更前一步：`eyekb_core import stage3_retrieve` 走 `clients/`，线上已在，不是问题。）

补 `corpus_stats.py` 后影子可启动：`list_tools` 出 10 工具（含 `get_release_identity`，无 `annotate_matrix`），
版本串变 `KB1v2-0.14-kb11a-reasonjoin+unrecorded`——因线上根目录无 `docs/RELEASE_IDENTITY.json`（仓库有，3,101 B）。
⇒ 若要保留真实 release_id，还得把 `docs/RELEASE_IDENTITY.json` 落到 `/mnt/D/EyeKB/docs/` 或 `mcp_server/RELEASE_IDENTITY.json`，否则身份显示 `unrecorded`。

## 5. 换后行为差异（影子 vs 线上，同参数同数据，实测）

探针：`evidence/probe_func.py` → `evidence/probe_func_live_vs_shadow_20261222.jsonl`；`evidence/probe_diff.py` → `evidence/probe_diff_firstdiff_20261222.txt`。
影子环境：`EYEKB_TRACE_DIR=/tmp/probe_trace`（不写生产 trace）。注意影子根为 `/tmp/swap_shadow`，响应里数据路径字符串随之不同。

| 工具 | 线上 status | 线上 len | 线上 sha12 | 影子 status | 影子 len | 影子 sha12 | 判读 |
|---|---|---:|---|---|---:|---|---|
{ptable}

判读：
- **逐字相同**（4）：`search_literature`、`get_disease_prior`、`explain_annotation`、`query_cell_state`。
- **仅差数据根路径字符串**（3）：`query_marker`（2668→2672，+4 字符 = `/mnt/D/EyeKB`→`/tmp/swap_shadow` 长度差）、
  `query_disease_state`（27797→27801，+4）、`annotate_disease_state`（8275→8283，+8 = 出现 2 次路径）。**行为一致**。
- **真行为差异**（2）：
  - `get_kb_page`：线上 39,044 字符（返回 content 全文）→ 仓库 1,830 字符（返回 view/chars/lines/front_matter 的分层视图；仓库版新增 `summary`、`offset`、`limit` 参数，默认改成分层视图）。**默认输出形态变了，下游消费者会看到不同结构。**
  - `get_tissue_composition`：线上 84,245 字符 → 仓库 21,584 字符（仓库版新增 `detail` 档位，默认 `answer` 紧凑档 ≈ 25K；`detail="full"` 才回到全量；`EYEKB_DEFAULT_DETAIL=full` 可改默认）。**数值不变但默认档位变紧凑。**
- live-only：`annotate_matrix`；repo-only：`get_release_identity`（影子返回 1,222 字符 OK）。

## 6. annotate_matrix 缺口与后果（停手触发点）

- 仓库 `server.py` 无 `annotate_matrix` 函数、无 `app.tool()(annotate_matrix)`；`grep -rn annotate_matrix` 在仓库
  只命中三份 plan 文档，**无实现**。仓库自己 2026-12-15 的 wave-1 报告原话（`docs/plans/wave1_20261215/REPORT_WAVE1.md:144`）：
  「tree-matrix channel (`annotate_matrix`) | nothing | and the module is absent from the repository」。
- 线上该通道的依赖两件 `eyekb_tree_matrix.py`（17,315 B，`e03b51fa…`，2026-12-11）、`tree_matrix_helper.py`（9,472 B，`bc761d3b…`）
  **只在线上目录**，仓库无。默认开启（`EYEKB_ANNOTATE_MATRIX` unset=on，`off` 可关）。
- 后果（换仓库版后）：`list_tools` 从 10 变 10 但**通道面净少 1 个工具**：`annotate_matrix`（matrix-in→tree-out 第二判通道）
  从服务上消失；原本挂靠该通道的调用方/协议（TREE-WIRE 2026-12-06 起的矩阵注释路径）将拿不到工具。
  替代路径：目前无等价工具（`query_marker` 是 marker-in 第一判通道，不是同一判据面）。
- 「这是有意换还是会丢一个工具」：**会丢**。有意的可能也有（仓库 wave-1 把该模块列为「仓库缺」的已知缺口），
  但按卡面「不许擅自补实现」，本卡**不动**，等裁。

## 7. 需要拍板的事项（选项）

1. **是否接受丢掉 `annotate_matrix`**？
   - A. 接受：把 tree-matrix 通道视为线上分支的遗留特性，换仓库版后该工具下线（需确认没有在使用中的调用方/协议依赖它）。
   - B. 不接受：先另开卡把 `annotate_matrix` 及两模块移植进仓库（**本卡禁做**），移植并过门后再换。
   - C. 不换：维持线上 server.py 6a12f7ac（R1 已登记「未替换」口径），不做本次交换。
2. **若选 A，换的配套文件**（本次实测必须）：
   - 必带：`mcp_server/corpus_stats.py`（4,855 B，`5de5e966…`）——不带则服务 ImportError 起不来；
   - 身份：是否同带 `docs/RELEASE_IDENTITY.json`（或 `mcp_server/RELEASE_IDENTITY.json`）以保留 `+53752c51ae5c` 释放号？
     不带则版本串为 `…+unrecorded`；
   - `eyekb_states.py` 是否随换（注释中英差异，AST 相等，可选）。
3. **换后 2 个工具默认形态变化是否已知纳入**：`get_kb_page` 改分层视图（默认更短）、`get_tissue_composition` 默认 `answer` 档（≈25K 而非 84K）。
   若有下游/门/基线依赖旧默认形态，先更新基线或调 `detail="full"`。
4. **服务重载窗口**：换文件后需重启 hermes gateway（stdio MCP 子进程由 gateway 拉起，pid 3126523 父 = 2672717）
   才生效——是否批准按 gateway 重启规程操作。

## 8. 门链 / 回归状态

- 按卡面第 2 条停手，**未交换 ⇒ 未跑换后门链**（G3/G4/G5/G6/G7… 见 `tests/run_gates.sh`）。
- 已知换前状态（R1 证据包登记）：仓 `tests/gate_registry.py`（G5）改前即 FAIL（mismatches=10，10 个 marker 库行，属别卡）。
- 一旦放行换，验收清单（卡面第 3/4 条）：list_tools + 10 工具逐探 + 门链全跑 + 任一回滚 → 按 `ROLLBACK_POINT.*` 还原。

## 9. 交付物清单（本目录）

| 文件 | 说明 |
|---|---|
| `ROLLBACK_POINT.sha256` / `.rel.sha256` / `.json` / `.md` | 线上 12 件回滚点 + 还原步骤（`sha256sum -c` 12/12 OK） |
| `live_backup_20261222/` | 同刻 12 件副本（12 文件） |
| `DIFF_LIVE_VS_REPO_20261222.md` | 本文件 |
| `evidence/probe_list_tools_20261222.jsonl` | 两侧 list_tools 实测（10/10，并集 11） |
| `evidence/probe_func_live_vs_shadow_20261222.jsonl` | 影子（仓库版+corpus_stats）vs 线上 10 工具实测 |
| `evidence/probe_diff_firstdiff_20261222.txt` | 3 个工具逐字定位（仅路径差） |
| `evidence/probe_*.py` / `mk_rollback.py` / `build_docs.py` | 复算脚本 |
| `MANIFEST.sha256` | 本目录 sha 清单（不含自身，生成后另跑 -c） |

## 10. 本卡足迹（未改线上/仓库任何文件）

- 线上 `/mnt/D/EyeKB/mcp_server/`：**零写入**（12 件 sha 现取 = ROLLBACK_POINT 一致；探针用 EYEKB_TRACE_DIR 隔离，未写生产 trace）。
- 仓库 `/home/ubuntu/EYEKB_REPO/`：**零写入**（git status 与开工前同：3 个他卡已改文件 + 1 个未跟踪测试）。
- 影子 `/tmp/swap_shadow`、探针 `/tmp/probe_*.py`：临时物，非交付。
"""
open(os.path.join(OUT,"DIFF_LIVE_VS_REPO_20261222.md"),"w").write(doc)
print("written",len(doc))
