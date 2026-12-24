
import json, os, hashlib, datetime
OUT="/mnt/D/EyeKB/plans/coord_20261222/server_swap"
rp=json.load(open(os.path.join(OUT,"ROLLBACK_POINT.json")))
def full(s): return s
taken=rp["taken_at"]
rows=rp["files"]
tbl="\n".join(f"| {r['relpath']} | {r['bytes']} | `{r['sha256']}` | {r['mtime_iso']} |" for r in rows)
md = f"""# 回滚点 · 线上 EyeKB MCP server 部署 12 件（2026-12-22）

快照时刻：{taken}（本文件由 `evidence/mk_rollback.py` 从盘上现取，禁手抄）
线上目录：`/mnt/D/EyeKB/mcp_server/`
校验文件：`ROLLBACK_POINT.sha256`（绝对路径，任意目录 `sha256sum -c` 可验）；`ROLLBACK_POINT.rel.sha256`（相对路径，须 `cd /mnt/D/EyeKB/mcp_server && sha256sum -c …`）
同刻副本：`live_backup_20261222/`（12 件，copy2 保留 mtime）；机器可读：`ROLLBACK_POINT.json`

## 1. 12 件清单（= 部署面非备份文件；不含 `*.bak-*` 与 `__pycache__`）

| relpath | bytes | sha256 | mtime |
|---|---:|---|---|
{tbl}

实测校验（2026-12-22 落盘时）：`sha256sum -c ROLLBACK_POINT.sha256` → rc=0，12/12 OK；
`cd /mnt/D/EyeKB/mcp_server && sha256sum -c …/ROLLBACK_POINT.rel.sha256` → 12/12 OK。

## 2. 与既有基线登记的关系

- 这 12 件的登记件：`/mnt/D/EyeKB/baselines/prod_core_20261216/MANIFEST.tsv`（12 行，2026-12-16 快照）。
- 2026-12-22 现取对账：**11/12 与基线一致**；唯一漂移 = `eyekb_core.py`
  （基线 `1ac69fdb…` 111,037 B → 现役 `21418c65…` 148,252 B，2026-12-21 21:04 core 迁移落地，
  等于仓库 `mcp_server/eyekb_core.py`，R1 `RELEASE_MANIFEST_20261221.tsv` A_release_identity 已登记）。
- 因此 **回滚点以本文件为准**（不要拿 12-16 基线当现役回滚点，那会把 core 一起回退到 12-03）。

## 3. 还原步骤（若需回滚）

```bash
# a) 校验当前盘上是不是"被换过的状态"（换后 server.py sha 应为仓库版 d6fe0edd…）
sha256sum -c /mnt/D/EyeKB/plans/coord_20261222/server_swap/ROLLBACK_POINT.sha256 || true

# b) 从同刻副本还原 12 件（或从 baselines/prod_core_20261216/files/ 取 11 件 + 现役 core）
cp -a /mnt/D/EyeKB/plans/coord_20261222/server_swap/live_backup_20261222/. /mnt/D/EyeKB/mcp_server/

# c) 校验
sha256sum -c /mnt/D/EyeKB/plans/coord_20261222/server_swap/ROLLBACK_POINT.sha256   # 期望 12/12 OK

# d) 重载服务（详见 §4）
```

被换掉的额外文件（若换了仓库版，线上会多出 `corpus_stats.py`；若未删，回滚时可保留或删除，不影响 12 件校验）。
若换后用 `EYEKB_TRACE_DIR` 等环境变量另存调用日志，回滚不需要清日志（日志是 append-only 观测面）。

## 4. 服务重载方式（本机）

- 消费者：`/home/ubuntu/.hermes/config.yaml` 的 `mcp_servers.eyekb` → `command: /home/ubuntu/training-venv/bin/python`，`args: [/mnt/D/EyeKB/mcp_server/server.py]`（stdio）。
- 现役进程：pid 3126523，启动 2026-12-21 21:07:21，父进程 = hermes gateway（pid 2672717，`/home/ubuntu/桌面/Hermes离线安装包/venv/bin/python3 … hermes gateway run --replace --accept-hooks`）。
- 该 server.py 由 gateway 以 stdio 子进程方式拉起；**改盘上的 server.py 后，新起的会话/重连才会用新文件，已起进程仍跑旧代码**。
- 重载 = 重启该 gateway（`systemctl --user` 体系，别裸 kill；见 memory 的 gateway 运维铁律）；
  或另开一张卡按既有 gateway 重启规程操作。本次因停手未做重载。
- 另有 AGENT_ROLE profile 自己的 MCP（pid 2737841，`/home/ubuntu/.hermes/profiles/AGENT_ROLE/mcp_server/server.py`），与本件无关，不在本卡范围。

## 5. 回滚点之外（未在本次范围）

- `kb/` 数据面未动（本次不改数据）。
- `logs/mcp_trace/` 为运行期日志目录，append-only；本次探针一律用 `EYEKB_TRACE_DIR=/tmp/probe_trace` 隔离，未写入生产 trace。
"""
open(os.path.join(OUT,"ROLLBACK_POINT.md"),"w").write(md)
print("written", len(md))
