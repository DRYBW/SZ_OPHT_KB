口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# BRIEF【KB-EVIDCH-FIX】证据通道三修法 P-3 → P-1 → P-2（REVIEWER_LLM 12-23 T4 裁决；PI 2026-12-23 批）

来源：`/mnt/D/EyeKB/plans/coord_20261221/evidence_channel_gap_20261221/PROPOSAL_FIX_LIST.md`（改动面/回归门/回退/工作量全在）+ REVIEWER_LLM `OUT_CNV4_RULING_20261223.md` T4。
顺序固定：**P-3（完备性门）→ P-1（段落回填+locator+provenance）→ P-2（检索 gene 参数）**；P-3 与 P-1 工程上可并行，验收按此序。
红线：先备份、新文件名、旧件不动；`kb/` 与服务面变更已获 PI 批；不许就地改 R4 冻结件；不许把 G-2 模拟数字当论文基线；不许把「回填文本」当「直接支持」。

## 阶段 1 — P-3：注册表范围 + 完备性门（含反向测试）
- `build_link_registry.py:137` `_load_marker_dbs("all")` → `all ∪ retina_dev`（105 条目）；新表另名 `LINK_REGISTRY_v2.jsonl`，v1 保留；`_link_rows()` 同步指 v2。
- 前置：缺失 25 条目（retina_dev 14 / choroid_v16 7 / optic_nerve_v12 3 / onfibro_v13 1）需五链齐备（wiki 页 / mcp route / skill trigger）——缺则补页面与入口，**不许放宽门**。
- `validate_linkage.py` 新增「从同一 loader 枚举条目 → 每条目必须有注册表行」完备性检查（应有未注册 / 已注册无主张 / 重复键 / 悬空链接 / 明确例外带理由）。
- **反向测试（必须）**：人为移除一条本应存在的注册项 → 门必须 FAIL（记录失败检查码）；未改动副本必须 PASS。161/161 PASS 只能表述为「已注册项通过」。
- 回归：现有 80 条目重建后逐条字段等价（pmid 序列 / n_citations / genes_in_text / evidence_locator 不变）。

## 阶段 2 — P-1：段落回填 + locator 字段化 + provenance
- P-1：`build_gene_paper_index.py` 补 `example_chunk`；`build_link_registry.py:260` `"chunk": ""` → 从 example_chunk 取（`[:200]`）。目标 617/2,106 = 29.3% → **0**；`explain_annotation` top-5 空段落 81/324 → 0。
- 回归门（5 条全过）：① citation 总数 2,106、逐条顺序与 pmid 序列与 v1 逐字节等价；② `validate_linkage.py` PASS；③ locator 重解率 100%；④ `explain_annotation` 80 条目返回长度与 n_citations_returned 不变（仅 snippet 由空变非空）；⑤ R4 目录 MANIFEST.sha256 不变。
- 验收追加（REVIEWER_LLM）：回填文字与冻结语料原文一致；记录语料版本与回填来源；可重复执行不再变。
- P-1b：locator 字段化（`evidence_chunk_type` / `evidence_chunk_ordinal` / `evidence_section`，字符串旧串保留一版兼容）。
- P-1c：注册表写 `built_against_corpus {db, chunks, chunk_file_sha256}`；门加「对当前 default corpus 的 locator 重解率 = 100%」。

## 阶段 3 — P-2：检索面可选 `gene` 参数（默认 None 行为逐位不变）
- `eyekb_core.search_literature(..., gene=None)` → 非空时 query 含 gene；`server.py` schema 同步；**不改** `stage3_retrieve.py:394` 默认模板。
- 回归：gene=None 时与现网逐位一致（41 条 golden + R4 9 条）；gene 非空回显 query、retrieval_mode 仍 dense_bge；篇级召回 top-1 保留 ≥95%、5 个全丢=0。
- 离线 406 主张对照表（提基因 13/406=3.2% → 69/406=16.99%；分库落差照披露）。
- 性质=**检索干预**；不同时加别的模板/排序调整。

## 落地与验收（repo 为准 → 同步线上）
1. 先确认 repo `EYEKB_REPO` 与线上 `/mnt/D/EyeKB` 的 `kb/link_registry/`、`mcp_server/` 当前差异（两处都登记）。
2. 在 repo 改码 + 重建 + 跑全部回归门 + 反向测试；落 `DIFF` 与 rollback 点（备份 sha 清单）。
3. 过门后同步线上（逐文件 sha 核）→ 重载 gateway → 起真服务打探针：`explain_annotation` 对 80 条目空段落=0、`search_literature` 默认臂逐位不变、gene 臂回显 query；面板全工具探针。
4. commit + push（已获 PI 批），并把 S5 停车线骨架的例外逐件登记。
5. 产物落 `/mnt/D/EyeKB/plans/coord_20261223/EVIDCH_FIX/`；收口 kanban_complete，附逐门读数。
任何一门不过 → 停手落卡，按 rollback 点还原。
