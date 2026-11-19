# t_d0c4b2b0 — v2.10 库文件 coverage 块重建报告（2026-11-19）

## 改了哪一块
只重建 `coverage` 块，并按惯例更新版本自述字段（version / created / supersedes / revisions 追加 1 条 / 新增 provenance_v210）。
`disease_states`（51 条）、`pointer_layer`、`inference_layer` 三个层**逐字节未动**（脚本内 deep-equal 断言，diff = 0）；
`coverage_v29`、`coverage_merged`、`coverage_key_addendum` 等既有块原样透传。
v2.7 / v2.8 / v2.9 文件一个字节未动；mcp_server 未动；MCP 默认指针仍为 v2.9。

## 根因
v2.7→v2.9 建库链（nb39_build_library_v27.py、k59_build_v29.py）都是「load 上一版 → 改指定块 → dump」，
`coverage` 不在改动名单里，于是 v2.7 时代的快照（n_entries=34 / 9 病 / 243 基因）被原样继承。
v2.9 的 provenance_v29 甚至明确把 coverage 列在 unchanged 名单里。MCP 侧（t_e64c61ca）已用
coverage_v29 派生 + coverage_legacy_do_not_quote 兜底，本次把库文件本身修对。

## 逐项对账表（coverage 重算值 vs 实际行数）
| 项 | 重算值 | 实际行数 | 旧值（继承自 v2.7） |
|---|---|---|---|
| n_entries | 51 | len(disease_states)=51 | 34 |
| diseases | 15 个 | 库内 distinct disease=15 | 9 个 |
| states | 与 distinct state_program 一致 | — | 13 个 |
| n_unique_genes | 267 | 去重基因符号=267；len(gene_index)=267 | 243 |
| n_restricted_genes | 182 | 唯一 state_restricted 基因=182 | 182（本就正确） |
| n_tier_a_genes | 125 | 唯一 tier-A 基因=125 | 125（本就正确） |
| n_pan_generic_genes | 13 | 唯一 pan_disease_generic 基因=13 | 13（本就正确） |
| support_range | 重算 | min/max supporting_papers | [2,233] |
| diseases_with_core_entries | 8 个 | core_status ∈ 承重档 | 8 个（旧名单缺 DRYEYE 等，已按行重算） |
| diseases_pointer_only | 7 个 | 非 core 非 none | 1 个（旧） |
| diseases_absent | 0 个 | 差集 | 6 个（旧） |

三层分列口径保留且与 coverage_v29 一致：承重 31 / 指针 21（89 基因行）/ 推断 5，
`no_total_column: true`，全库与报告均无「总条目」键（自检按键名扫描 0 命中）。

## 自检与回归
- 自检 `kb/states/check_coverage_rebuild_v210.py`：24 项断言全 PASS，rc=0。
- 回归 `kb/states/verify_state_query.py`：为 v2.10 追加一组 EXPECT pin（旧行未动），
  v2.10 上 `FAILED: none`；默认 v2.9 上 `FAILED: none`（旧 pin 未受影响）。

## 落盘文件
- kb/markers/markers_states_v2.10_disease.json（sha256 e029d18a3ca0d5110b38959e8dac60c42e71753b8e08028f98e633d0c77dbaed）+ .sha256 sidecar
- kb/states/nb40_build_library_v210.py（本次新增：含「coverage 必须由当前三层重算、不许继承」的构建步骤）
- kb/states/check_coverage_rebuild_v210.py（本次新增：自检）
- kb/states/verify_state_query.py（仅追加 v2.10 pin）
- 本报告

## 未修项
- 既有 `coverage_merged`、`coverage_key_addendum` 块仍为旧口径快照，按任务书「只修 coverage 块」未动。
- MCP 默认指针未切 v2.10（红线；切换属另一张卡）。
- 历史建库脚本（nb39 / k59）未回溯改动：回改会破坏「脚本↔已冻结产物」可复算关系；
  重算步骤落在 nb40 及后续脚本，链上前向生效。
