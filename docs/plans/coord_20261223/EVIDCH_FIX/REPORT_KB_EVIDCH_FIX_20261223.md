口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# 【KB-EVIDCH-FIX】证据通道三修法 P-3 → P-1 → P-2 — 执行报告（2026-12-23，卡 t_05e9bfb0）

BRIEF：`plans/coord_20261223/BRIEF_KB_EVIDCH_FIX_20261223.md`（REVIEWER_LLM 12-23 T4 裁决：三项全做，顺序 P-3→P-1→P-2；PI 12-23「okokok」批）
本报告目录：`/mnt/D/EyeKB/plans/coord_20261223/EVIDCH_FIX/`（`work/` 脚本，`pre/` 与 `post/` 读数，`rollback/` 回退点）

## 0. 一句话结论

**三项全部落地，repo 改码→过门→同步线上→重载 gateway→真服务探针→commit+push(edd9582) 全完成。**
注册表 v2 = 189 行（108 marker + 81 textbook，4,690 条 citation，**空 chunk 2,429 → 0**）；
**完备性门**补齐（105/105 在册，反向测试删一行即 `C01 MISSING_ENTRY` FAIL、未改副本 PASS）；
**locator 重解 3,490/3,490 = 100%**（v2.4.2 与线上默认 v3.1 各跑一遍都满）；`search_literature(gene=)`
默认臂逐位不变（41 golden 41/41、R4 86/86 全等），gene 臂 406 条主张复现离线模拟（提基因 **13 → 69**）。
线上探针：`explain_annotation` 108 条目 **空段落 328 → 0**；11 工具齐全。

**唯一未"原样全过"的一条**（须协调者过目）：P-1/P-3 回归门的"现有条目逐条字段等价"读到 **73/84 逐字节相等、
11/84 不等** —— 这 11 条**恰好**就是 marker 库自 v1（2026-10-25）以来被别的卡改过 `genes_top` 的 11 条
（集合完全重合，见 §3.4）。不是本卡改动造成的，也无法由本卡修复（改回去等于改别人的 marker 库）。
第二处已登记的方法面差异：重建时把检索面的两处 2026-10-27 后的新默认（发育轴闸 + 同篇预印本折叠）**按 v1 时代取值**
（`EYEKB_SCOPE_EXCLUDE=""`、`EYEKB_PREPRINT_DEDUP=0`），否则同一 query 的文献集合已经整体漂移（实测 77/84 条目会变）。
两项都写进每行 `built_against_corpus.retrieval_flags`。

---

## 1. 开工前状态与差异登记（BRIEF §落地 1）

`work/00_state_diff.sh` → `pre/repo_vs_live_diff.txt`（逐文件 sha256）。

| 面 | repo `EYEKB_REPO`（HEAD e50c0e3） | 线上 `/mnt/D/EyeKB` |
|---|---|---|
| 注册表 | `LINK_REGISTRY_v1.jsonl` 165 行（84 marker + 81 textbook，3,993 citation）sha a04be771… | `v1` 161 行（80 marker + 81 textbook，2,106 citation）sha 184f2dee…（**2026-10-21 版，比 repo 旧**） |
| 构表器 | `build_link_registry.py` sha 304317cc…（含 citation 元数据 / 扩展证据 / `REGISTRY_EXTRA_LIBS`） | sha 7960e982…（旧版） |
| 附录渲染器 | `build_citation_appendix.py` sha d7c079bf… | sha 37aa77ac…（旧版） |
| 基因索引 | `GENE_PAPER_INDEX_v1.tsv` 10,550 行（330 panel genes，建于 v2.4.2） | 9,709 行（312 genes，同上语料） |
| README | c0ed572b… | bf154235…（旧版） |
| `validate_linkage.py` / `build_gene_paper_index.py` | 两侧同 sha（3ec713d1… / 7110bc81…） | 同 |
| `mcp_server/eyekb_core.py` / `server.py` | 21418c65… / 1618b98e… | **同 sha（两侧一致）** |
| pointer `role: default` | **v2.4.2_2026-09**（242,928 chunks） | **v3.1_2026-12**（256,495 chunks） |

⇒ 三条登记：(a) `kb/link_registry/` 线上比 repo 旧一代（v1 差 4 行 / 1,887 citation）；(b) repo 的 pointer 默认库停在
v2.4.2 而线上已切 v3.1（**未擅自改**，属另一条同步线）；(c) 线上 `LINK_REGISTRY_v1.jsonl` 按"旧件不动"保留为线上自己的
v1，served 的是本卡的 v2。

## 2. P-3 注册表范围 + 完备性门

### 2.1 改了什么（`kb/link_registry/scripts/build_link_registry.py`）

- 新增 `REGISTRY_SCOPE_LIBS = ("retina_dev",)`：作用域 = `all` ∪ `retina_dev` = **105 条目**
  （`all` 10 库 91 条 + `retina_dev` 14 条），另保留 v1 就有的 `REGISTRY_EXTRA_LIBS=("cl56_v15",)` 3 条
  （声明在 `REGISTRY_SCOPE_EXCEPTIONS.json`，带理由）。追加在既有库之后 ⇒ **既有行序不变**。
- 输出改 `LINK_REGISTRY_v2.jsonl`；`v1` 不重写。`eyekb_core.LINK_REGISTRY` → v2。
- 前置（五链齐备）：105 条目里 24 条原来没有注册行；其中 **2 条没有任何 wiki 页**
  （`retina_dev::RPC_late`、`retina_dev::NRPC_late`，因 loose 匹配词全 <5 字符）→ 新补
  `kb/markers/markers_v9_dev_retina_README.md`（14 条目全表 + 发育面板禁令 + 路由/取证说明）。
  `mcp_route` 逐条重发 `query_marker(cell_type, library)` **105/105 found=True**；`skill_trigger` 常量齐。

### 2.2 门的改动（`validate_linkage.py`，全部检查带失败码）

新增：`C01 MISSING_ENTRY`（作用域条目无行）`C02 ORPHAN_ROW`（行不在作用域且非声明例外 / 例外本身不是注册库）
`C03 DUPLICATE_KEY` `C04 SCOPE_UNENUMERABLE`（loader 起不来即 fail-closed）、
`L05 WIKI_PAGE_MISSING_FILE`（行里写的页面盘上不存在）、`L06 ROUTE_NOT_ANSWERING`（行自称的 route 重发不答复）、
`P01 LOCATOR_UNRESOLVED`（locator 在当前语料重解失败）、`P02 CORPUS_UNPROVENANCED`、`P03 CORPUS_ABSENT`。
作用域由**同一 loader**（`eyekb_core._load_marker_dbs("all")` + `("retina_dev")`）枚举，不是抄构表器的常量。

### 2.3 读数（`post/LINKAGE_GATE_*.json`，脚本 `work/02_p3_gates.sh`）

| 跑法 | 结果 |
|---|---|
| A 出厂 v2（默认语料 = repo  pointer v2.4.2） | **PASS rc=0**：rows=189（marker=108, textbook=81）scope_entries=105，locator 重解 **3490/3490** |
| B 未改动副本 | **PASS rc=0**（同读数） |
| C **反向测试**：删 1 行（`retina_dev::RPC_late`） | **FAIL rc=1**，`C01 MISSING_ENTRY=1`：`retina_dev::RPC_late: in scope (retina_dev) but has no registry row` |
| D 显式当前线上默认语料 v3.1 | **PASS rc=0**，locator 重解 **3490/3490** |

`161/161 PASS` 从此只表述为"已注册项通过"；完备性由枚举集给分母（105/105，见 `work/01_precondition_probe.py` →
`evidence/PRECONDITION_105.tsv`）。

### 2.4 覆盖读数

| 度量 | before（v1） | after（v2） |
|---|---:|---:|
| 有注册表行的库条目 | 84 / 105（另 cl56 3 条超出范围） | **105 / 105**（v2 marker 行 108 = 105 + cl56 3 例外） |
| 新增行 | — | **24**（choroid_v16 7、optic_nerve_v12 3、retina_dev 14） |
| 新行零 citation | — | **0** |
| 新行零 wiki 页 | — | **0** |
| 新行 citation 数 | — | 790（choroid 208 / optic_nerve 81 / retina_dev 501） |

`explain_annotation` 侧：`found` 条目 85（线上旧 v1 口径）→ **108/108**，其中 23 条由"找不到"变"有 citation"。

## 3. P-1 段落回填 + locator 字段化 + 语料 provenance

### 3.1 改动

- `build_gene_paper_index.py`：索引行新增 `example_chunk`（locator 所指 chunk 的文本，**前 200 字符**，与检索分支
  `snippet[:200]` 同口径；空白折叠为单空格，其余逐字）与 `example_section`；json provenance 增 `corpus_sha256`。
  `panel_genes()` 读 v1 ∪ v2 两代注册表（gene 索引与注册表互为输入 ⇒ 跑不动点两轮，见 §3.2）。
- `build_link_registry.py`：基因索引分支的 `"chunk": ""` → `example_chunk[:200]`；
  两类 citation 都加 `evidence_chunk_type` / `evidence_chunk_ordinal` / `evidence_section`（旧串 `evidence_locator`
  **原样保留**做兼容）；每行加 `built_against_corpus = {db, chunks, chunk_file_sha256, retrieval_flags}`。
- 重建 `out/`：GENE_PAPER_INDEX_v1.{tsv,json}（330→**436** panel genes，10,550→**11,963** 行）、
  ANNOTATION_EVIDENCE_APPENDIX_v1.{md,tsv}、ANNOTATION_EVIDENCE_SUMMARY_v1.md（表重取 108 条 / 4,690 行）。

### 3.2 固定点（`post/rebuild3.log`）

`index(A) → registry(B) → index(C) → registry(D) → index(E) → registry(F)`：
`idxC == idxE`、`regD == regF`（sha 相同）⇒ 两轮收敛。最终重建在 v1 时代开关下再做一遍，两次 registry **逐字节相同**
（`post/rebuild_v1era_pass{1,2}.sha`）。

### 3.3 五条回归门（BRIEF §阶段 2）

| 门 | 读数 | 判 |
|---|---|---|
| ① citation 总数/顺序/pmid 序列与 v1 等价 | 既有 84 条目 3,993 → 3,900 条；**73/84 逐字节相等**；11 条不等（见 §3.4） | 73 过 / 11 例外（已归因） |
| ② `validate_linkage.py` | PASS rc=0（3490/3490） | ✓ |
| ③ locator 重解率 100% | **3490/3490**（v2.4.2）；**3490/3490**（v3.1） | ✓ |
| ④ `explain_annotation` 80 条目返回长度与 n_citations 不变 | 84 条：返回 citation 总数 **790 → 790**；空 snippet **340 → 0**；`n_matches` 83 条不变，**1 条 `antseg_v10::oligodendrocyte` 1→2**（P-3 新增 `optic_nerve_v12::oligodendrocyte` 同名，属覆盖增量）；新增 24 条全部答复且空段 0 | ✓（1 条按覆盖增量披露） |
| ⑤ R4 `MANIFEST.sha256` 不变 | `sha256sum -c` **rc=0**，MANIFEST sha `b8448ce7…` | ✓ |

**回填质量**（`work/p1_chunk_verbatim.py` → `post/P1_CHUNK_VERBATIM.json`）：
基因索引分支 2,688 条回填 chunk **逐字等于语料原文**（空白归一化后 200 字符）**2,688/2,688**，两份语料各跑一遍同结果，
0 不符。溯源：`built_against_corpus = {db: v2.4.2_2026-09, chunks: 242,928, chunk_file_sha256: 2e1fa2df…,
retrieval_flags: {EYEKB_SCOPE_EXCLUDE: "", EYEKB_PREPRINT_DEDUP: "0"}}`（全表同一个值）。
可重复执行：同开关跑两次 registry sha 相同（不产生二次变化）。

**回填口径的红线**：回填只补"有没有文字"，**不等于"段落支持该主张"**；R4 verdict 面须另开版本重评（0/70 未动）。

### 3.4 11 条不等 = marker 库被别的卡改过（逐条可验）

`p1_verify.py` 的不等集合与 `genes_top` 变更集合**完全重合**（`set==set`，无 extra）：

| 条目 | v1→v2 `genes_top` | n_citations |
|---|---|---|
| membrane::Fibroblast | PTGDS→APOD | 82→86 |
| k9_ocs::Schwann | +PMP22/S100B/SOX10/EGR2 | 23→31 |
| k9_ocs::Conj_epithelium_suprabasal | +KRT5/KRT14/KRT15/TP63/KLF5（等） | 33→45 |
| antseg_v10::lens epithelial cell | GAPDH/MALAT1/NEAT1 出，CRYAB/CDH2 进 | 120→54 |
| antseg_v10::lens fiber cell | HSPB1/ARVCF 出，PROX1 进 | 28→41 |
| antseg_v10::corneal endothelial cell | ATP1A1 出，CDH2 进 | 29→34 |
| antseg_v10::pigmented ciliary epithelial cell | MALAT1 出，ATP6V1C2 进 | 95→92 |
| antseg_v10::non-pigmented ciliary epithelial cell | MALAT1/MECOM 变 | 37→37（4 pmid 换） |
| antseg_v10::iris pigment epithelial cell | MALAT1/MYH11 变 | 73→74 |
| antseg_v10::progenitor cell | GAPDH 出，PTEN 进 | 153→88 |
| antseg_v10::oligodendrocyte | HMGB1/ACTN2 出，CNP 进 | 27→25 |

`explain_annotation` 侧受影响的 13 条 = 这 11 条 + 共享 `Fibroblast` 名的 `face_v6::Fibroblast`、`onfibro_v13::Fibroblast`。

### 3.5 检索面漂移与"v1 时代开关"

v1 建于 2026-10-25；之后检索面有两次默认变更（2026-10-27：发育轴默认成人面闸、同篇预印本折叠），
用**今天默认**重建时 77/84 条目的 pmid 序列会变（实测：`retina::Rod` 的 label query top-10 与 v1 存的 19 条只重 8 条）。
把这两项按 v1 时代取值（`EYEKB_SCOPE_EXCLUDE=""`、`EYEKB_PREPRINT_DEDUP=0`）后，`retina::Rod` / `retina::Cone` 的
corpus-search 集合 19/19 完全复现 ⇒ 漂移 100% 归因于这两个开关。重建因此用 v1 时代取值（BRIEF 的"字段等价"回归门
要求分毫不差），**并把取值写进每行 `built_against_corpus.retrieval_flags`**，不假装答案面没动。
（服务本身的默认行为**未改**：发育轴闸/预印本折叠照旧生效。）

## 4. P-2 检索面可选 `gene` 参数

- `eyekb_core.search_literature(..., gene=None)`：`gene` 空/None → **原样**（不新增任何响应键）；
  非空 → `query = f"{cell_type} marker genes {gene} {tissue or 'retina'} single cell RNA sequencing"`
  （显式给 `query` 时把基因追加在后面）；响应回显 `query` 并多一个 `gene` 键。**未改** `stage3_retrieve.py:394` 默认模板。
- `server.py` 工具 schema 加 `gene: str = ""` + 文档 + `calllog` 记录。

| 门 | 读数 | 判 |
|---|---|---|
| gene=None 与现网逐位一致（41 golden） | `work/p2_snapshot_PRE.json` vs `POST`：**41/41 sha 相同**（v2.4.2） | ✓ |
| 同（R4 86 条，v3.1 默认库） | **86/86 sha 相同**，且与 R4 冻结件 pmid **86/86 相等** | ✓ |
| gene 非空回显 query + retrieval_mode=dense_bge | 406/406 回显、`gene` 键 406/406、`dense_bge` 406/406 | ✓ |
| 篇级召回 top-1 保留 ≥95% | **396/406 = 97.5%**；5 个全丢 **0**；至少留 1 个 406/406；槽位换人 18.3% | ✓ |
| 406 主张对照表（实装参数复跑） | 提基因 **13 → 69**；adequate 3 → 14；mean 返回 4.672；query 与模拟 B1 **406/406 逐字相同**、pmid 集合 406/406 相同 | ✓ |

分库（`post/P2_GENE_SUMMARY.json`）：retina 3→15、retina_interneuron 2→11、retina_v6 2→10、antseg_v10 6→18、
retina_dev 0→10、optic_nerve_v12 0→5；**membrane 0→0（111）、choroid_v16 0→0（35）、onfibro_v13 0→0（5）** —— 语料覆盖问题，
P-2 解决不了，照披露。性质 = **检索干预**；数字不得当论文基线。

## 5. 仓库门链（`tests/run_gates.sh`，PRE vs POST）

`EYEKB_G3_PY=/home/ubuntu/training-venv/bin/python3 EYEKB_MODEL_DIR=…/bge-large-en-v1.5`
→ `pre/run_gates_PRE.log` / `post/run_gates_POST_final.log`：**两侧都 `gates=12 failed=4`**
（G5 / G7 / G8 / G10，换前即 FAIL，与本卡无关）。差异只有：G5-C05 台账 sha 不符条数 10 → 20（本卡改了 10 个在册文件，
未重取 `docs/W3_PIPELINE_REGISTRY.tsv`，见 §7 遗留）、G9 扫描 204 → 205 文件（新增 1 个 md）。
`tests/probe_tool_panel_identity.py`：**legacy_panel 未动**（`search_literature` 默认答案逐位不变），full_panel 动了 2 条
`explain_annotation` 调用（正是 P-1 要的回填）——fixture 未改，见 §7。

## 6. 同步线上 + 重载 gateway + 真服务探针 + push

- 备份：`rollback/pre_live/`（12 件换前副本）+ `rollback/PRE_LIVE_SHA256.txt`；新增 5 件记 `PRE_LIVE_NEW_FILES.txt`
  （`LINK_REGISTRY_v2.jsonl`、`REGISTRY_SCOPE_EXCEPTIONS.json`、`markers_v9_dev_retina_README.md`，另 2 件见下）。
  回退脚本 `work/04_rollback_live.sh`（未触发）。
- 同步 `work/03_sync_live.sh`：15 件拷贝 **sha 0 不符**（`post/LIVE_SHA_POST.txt` 17 行）。
  首次线上跑门时报 `L05 WIKI_PAGE_MISSING_FILE ×4`：线上 kb 缺 2 个 repo 早有、v1 就已引用的页面
  （`kb/priors/disease/PDR__fibrovascular_membrane__dendritic_cells.md`、`kb/vk_literature_index/cell-ontology-child-terms.md`）
  → 从 repo 原件拷至线上（记入 NEW_FILES），门转 **PASS rc=0**（locator 3490/3490 on v3.1）。
- gateway：`systemctl --user restart hermes-gateway.service`，MainPID 4049105 → **866647**，MCP 子进程 4049124 → **866737**（18:22:44）；
  journal 自此无 eyekb/error 行（只有一条无关的微信限流）。
- 真服务探针（stdio，部署件，`work/probe_live_evidch.py`，`pre/probe_live_pre_sync.json` vs `post/probe_live_post_sync.json`）：

| 项 | 换前（live v1） | 换后（live v2） |
|---|---|---|
| 工具数 | 11 | **11** |
| `explain_annotation`（108 条目逐个调） | found 85 / citations 790 / **空 snippet 328** | found **108** / citations **920** / **空 snippet 0** |
| `search_literature` 默认 4 组调用 | — | **sha12 逐位相同**（pre==post），无 `gene` 键 |
| `search_literature(gene="RHO")` | 忽略（query 无基因） | query = `Rod marker genes RHO retina single cell RNA sequencing`，`gene=RHO`，`dense_bge` |

- commit + push：`EYEKB_REPO` commit **edd9582**（15 文件，+13,142/−10,705），`git push origin main` 成功
  （e50c0e3..edd9582；经本机代理 POST 会 TLS 断，**绕代理直连**推送）。

## 7. 例外与遗留（逐件登记；"S5 停车线骨架"例外清单）

1. **回归门 11/84 例外**：marker 库 `genes_top` 自 v1 被别的卡改过（§3.4 全表+集合重合证明）。非本卡缺陷；要"全等"只能回滚别人的 marker 库。
2. **11 条中 `antseg_v10::oligodendrocyte` 的 `explain_annotation` `n_matches` 1→2**：P-3 新增同名条目 `optic_nerve_v12::oligodendrocyte`，属覆盖增量（同 `Fibroblast` 三名并存的前例）。
3. **重建用 v1 时代检索开关**（§3.5）：`EYEKB_SCOPE_EXCLUDE=""`、`EYEKB_PREPRINT_DEDUP=0`，已写进每行 `retrieval_flags`；服务默认未改。
4. **`docs/W3_PIPELINE_REGISTRY.tsv` 未重取**（19 行 link_registry 相关行的 sha/bytes/mtime 仍是旧值）→ G5-C05 10→20；
   `docs/CHANGE_CONTROL_G6_INSTANCE.tsv` 未加本卡变更行。理由：BRIEF 只批 `kb/link_registry/` + `mcp_server/` 两面，docs/ 属另一同步线。
5. **`tests/fixtures/tool_panel_baseline_w5e2_20261221.json` 未重录**：full_panel 2 条 explain_annotation 摘要有意变化（P-1 回填）；legacy_panel 未动。同上，属 tests/ 面。
6. **`tests/gate_cittitle_meta.py` 的 LIVE_REG 仍钉 `LINK_REGISTRY_v1.jsonl`**（G12 PASS 是在旧 v1 上过的）；served 已是 v2，G12 的"live 面"需另卡重锚。
7. **repo pointer 默认库 = v2.4.2，线上默认 = v3.1**（未改）；registry `built_against_corpus` 记的是 v2.4.2，但 locator 在 v3.1 上 3490/3490 同样可解。
8. **线上 `LINK_REGISTRY_v1.jsonl` 保留为线上自己的旧 v1（161 行）**，未用 repo 的 v1 覆盖；repo v1 仍是 165 行版本。两处 v1 不同，但 served 文件（v2）两侧逐字节一致。
9. **线上 kb 缺的 2 个 wiki 页**已从 repo 补入（§6），记在 rollback 的 NEW_FILES 里；说明线上 kb 与 repo 长期不同步（114 个文件差），不属本卡范围。
10. **`GENE_PAPER_INDEX_v1.tsv` 的 `sections` 列含换行（历史遗留）**：约 87 行在 TSV 里被断成多行（v1 同），下游按列数过滤会跳过它们；
    修它会把 `evidence_locator` 字符串改掉（破坏冻结门），故**不动**，只登记。
11. **语料检索分支的 `chunk` 与 `evidence_locator` 指向不同位置**（v1 同形，本卡未动该分支）：688/802 条文本不一致；只有基因索引分支做了回填。
12. G5 / G7 / G8 / G10 的 4 个失败是**换前既有**（§5）。
13. `post/rebuild.log`、`build_*.log` 的首轮（默认开关）重建被 `post/rebuild2.log` 的 v1 时代重建覆盖；两份日志都在（值是 superseded 记录，不是最终读数）。

## 8. 回滚

```bash
bash /mnt/D/EyeKB/plans/coord_20261223/EVIDCH_FIX/work/04_rollback_live.sh   # 线上回滚（12 件复原 + 5 个新件删除）
cd /home/ubuntu/EYEKB_REPO && git revert --no-edit edd9582                    # 仓库回滚（或 git reset --hard edd9582^）
systemctl --user restart hermes-gateway.service
```

## 9. 复算入口

```bash
cd /mnt/D/EyeKB/plans/coord_20261223/EVIDCH_FIX/work
PY=/home/ubuntu/training-venv/bin/python
bash 00_state_diff.sh                                   # 差异登记
$PY 01_precondition_probe.py                            # 105 条目五链前置
cd /home/ubuntu/EYEKB_REPO/kb/link_registry/scripts
EYEKB_SCOPE_EXCLUDE="" EYEKB_PREPRINT_DEDUP=0 $PY build_gene_paper_index.py
EYEKB_SCOPE_EXCLUDE="" EYEKB_PREPRINT_DEDUP=0 $PY build_link_registry.py   # 再跑一次应 sha 不变
EYEKB_SCOPE_EXCLUDE="" EYEKB_PREPRINT_DEDUP=0 $PY build_citation_appendix.py
cd /mnt/D/EyeKB/plans/coord_20261223/EVIDCH_FIX/work
bash 02_p3_gates.sh                                     # A/B/C(反向)/D
$PY p1_verify.py; $PY p1_chunk_verbatim.py              # 回归 + 逐字
$PY p1_explain_snapshot.py POST                         # explain 现状
$PY p2_snapshot.py POST; $PY p2_gene_sim.py             # gene=None 逐位 / gene 臂 406
$PY update_summary_v2.py                                # SUMMARY 表重取
```

## 10. 交付物（本目录）

- `REPORT_KB_EVIDCH_FIX_20261223.md`（本文件）
- `work/` 14 个脚本：`00_state_diff.sh` `01_precondition_probe.py` `02_p3_gates.sh` `03_sync_live.sh` `04_rollback_live.sh`
  `rebuild_link_registry.sh` `rebuild_link_registry_v1era.sh` `p1_verify.py` `p1_chunk_verbatim.py` `p1_explain_snapshot.py`
  `p2_snapshot.py` `p2_gene_sim.py` `update_summary_v2.py` `probe_live_evidch.py`
- `pre/`：`repo_vs_live_diff.txt`、`run_gates_PRE.log`、`probe_live_pre_sync.json`、`gate_out/`
- `post/`：`run_gates_POST_final.log`、`LINKAGE_GATE_{A,B,C,D}.json`、`LINKAGE_GATE_live.json`、`P1_REGRESSION.json`、
  `P1_CHUNK_VERBATIM.json`、`P2_GENE_SUMMARY.json`、`P2_GENE_SIM.tsv`、`probe_live_post_sync.json`、`LIVE_SHA_POST.txt`、
  `rebuild*.log`、`build_*.log`、`SUMMARY_TABLE_v2.json`
- `evidence/PRECONDITION_105.tsv`
- `rollback/`：`pre_live/`（12 件）、`PRE_LIVE_SHA256.txt`、`PRE_LIVE_NEW_FILES.txt`
- `work/p1_explain_PRE.json` / `_POST.json`、`work/p2_snapshot_{PRE,POST}.json`
- `MANIFEST.sha256`
