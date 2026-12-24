口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# 【KB-M1-P1】主结果表 · 数据谱系图 · 误差与限制分析（A4 = GSE299152）

卡 `t_f846504b`（assignee AGENT_ROLE，2026-12-22）。
上游：评审 P1 项（`BRIEF_KB_ROADMAP_M1_20261221.md` §0）；刚收口的 P0-4 报告
`/mnt/D/EyeKB/plans/p0_4_external_run/09_report/REPORT_P0_4_A4_20261222.md`
（sha256 `0bc356cfa85c4d23372d6c0093b3a5221d232eca104a73ea0ab2670eb40af432`，主读数已冻结，本卡不改）。

## 交付物（本目录）

| 文件 | 对应卡内四件 | 说明 |
|---|---|---|
| `MAIN_RESULT_TABLE.tsv` | ① 主结果表（机器可读） | 6 行 = 3 臂（kb / tree_cnv2 / baseline）× 2 权重（cluster / cell）；五类计数 + wide/strict/coverage + 闸状态 + N/分母规则 + release identity 锚 |
| `MAIN_RESULT_TABLE.md` | ① 主结果表（人读版） | 同数字 + 定义 + 闸表 + release 锚表 + 附录（并集上限、CN-v3 诊断臂） |
| `SENSITIVITY_KEPT_SEPARATE.tsv` | ② 并排敏感性读数（**非预注册、单列、不改主判据**） | `kept_separate` 的 `conjunctival epithelial cell`（CL:1000432）两种读法 R1 / R2 × 簇级/细胞级；含 R0 主轨参照行；kb 为主体，baseline 为辅助（同一对齐件也影响 5 个 baseline 簇） |
| `lineage.svg` / `lineage.png` / `lineage.pdf` | ③ 数据谱系图（一页，180 × 61 mm） | 8 节点链：下载件 sha → obs 审计 → 盲件 → 闸 → 标签映射 → 三臂 → 评分表 → 报告；每节点带文件与 sha 前缀 |
| `LINEAGE_NODES.tsv` | ③ 配套 | 节点 → 全部产物绝对路径 → 全 sha256 → 版本/身份 → 读数 → 读数来源 |
| `NUMBER_TO_SOURCE.tsv` | ③ 配套 | 图上每个印刷数字 → 源文件 : 字段 → 复算方式 → 源件 sha256 |
| `VIS_DECLARATION.json` / `FILL_GATE.log` | ③ 配套 | 图的自量读数（文本类、mark book、vis_fill 留白门 S4/S5 输出） |
| `ERROR_LIMITATION_ANALYSIS.md` | ④ 误差与限制分析 | 4 mismatch / 3 abstain / 4 unmappable 逐簇归因；4/18 混合簇影响；逐供者梯度机制；能与不能改清单 |
| `VERIFY_REPORT.md` / `verify.log` | 验证 | 独立复核（V1–V7）逐项 PASS 的读数 |
| `scripts/` | 复算脚本 | 01 主表 / 02 敏感性 / 03 误差分析 / 04 谱系图 / 90 独立复核 |
| `MANIFEST.sha256` | 清单 | 本目录非自指文件的 sha256（canonical `sha256sum -c` 格式，从本目录为 cwd 校验） |

## 复算方式（全部数字从盘上现读，禁手敲）

```bash
cd /mnt/D/EyeKB/plans/coord_20261222/P1_MAIN_TABLE_LINEAGE_20261222
python3 scripts/01_build_main_table.py        # MAIN_RESULT_TABLE.tsv/.md
python3 scripts/02_build_sensitivity.py       # SENSITIVITY_KEPT_SEPARATE.tsv
python3 scripts/03_build_error_analysis.py    # ERROR_LIMITATION_ANALYSIS.md
python3 scripts/04_build_lineage_figure.py    # lineage.{svg,png,pdf} + NODES/NUMBER_TO_SOURCE/VIS_DECLARATION/FILL_GATE
python3 scripts/90_verify.py                  # VERIFY_REPORT.md（V1–V7 必须全 PASS）
sha256sum -c MANIFEST.sha256                  # 清单自校验（cwd = 本目录）
```

注意：重跑任一脚本都会改写对应产物（含 `FILL_GATE.log` / `VERIFY_REPORT.md` / `verify.log`），
需按上面顺序跑完后**重出** `MANIFEST.sha256`（排除自身，canonical 两空格格式）。

源数据目录（只读）：`/mnt/D/EyeKB/plans/p0_4_external_run/`（08_score/*.tsv、04_gate/MODE_GATE.json、
03_blind/A4/BUILD_SUMMARY.json、08_score/N_FROZEN.json、RUN_MANIFEST.tsv …）。
本体判定用 `s0_common.relate` + `cl-base.obo`（与 P0-4 评分同一把尺）。对齐件
`/home/ubuntu/EYEKB_REPO/kb/markers/markers_cl_alignment_v2_unified.json`（只读）。

## 主读数（一句话，与主表同源）

- KB 默认路径，簇级，宽口径承重：**7/18 = 38.89%**（严格档并列 38.89%，覆盖率 61.11%）；
  五类：same_cl 7 / subsumed 0 / mismatch 4 / abstain 3 / unmappable 4。
- 并列臂：参考树 CN-v2 簇级 77.78%（严格 61.11%，覆盖 88.89%）；公平 marker 基线 27.78%（覆盖 50.00%）。
- 细胞级（附注）：KB 34.55%，CN-v2 85.64%，基线 14.07%；分母 22,042。
- 闸：A4 × CN-v2 = COMPATIBLE（C1 0.924 / C2 0.038 / C3 0.828）；CN-v3 = OUT_OF_DOMAIN（只作诊断）；
  KB 臂 `NOT_APPLICABLE_MARKER_ONLY`。

## 并排敏感性读数（非预注册、单列）

`cluster 4 / 9` 的 KB 首候选 `conjunctival epithelial cell`（`cl_id_observed` = CL:1000432，与真值 CL 相同）
因冻结对齐件 `kept_separate`（cl_id=None）判 `unmappable`。两种读法（各算簇级/细胞级一次）：

| 读法 | kb 簇级 | kb 细胞级 | 说明 |
|---|---|---|---|
| R0 主轨（冻结） | 7/18 = 38.89% | 7615/22042 = 34.55% | 承重口径，不变 |
| R1 父子同义视作 same_cl | 9/18 = 50.00% | 15424/22042 = 69.98% | 严格同 R1 |
| R2 单列 subsumed=we_coarser | wide 9/18 = 50.00%（strict 维持 38.89%） | wide 15424/22042 = 69.98%（strict 维持 34.55%） | 单列子项，不并入主判据 |

（baseline 辅助行同表：R1 簇级 10/18 = 55.56%、细胞级 77.44%；主轨 27.78% 不变。）
**主轨 38.89% 不变**；R1/R2 只是把同一事实换一种记法，不是改判据。

## 谱系图自量读数（FIGURE_VISUAL_STANDARD_v1）

- 留白门（`style/vis_fill.py`）在 600 dpi 栅格上自量：**S4 PASS** —
  F1 margin ≤ 3.60 mm（≤5）、F2 均衡 0.55 mm（≤2）、F3 空白带 0 mm（≤4）、F4 内容占比 0.966/0.890（≥0.88）、
  F5 墨量 69.8 %（≥6）、F6 空格子 0/24、A1 一个条形原点（3 条）。
- S6 长度不变量：三条条形长度 / 轨长 == `wide_pct`/100（容差 <0.05，`90_verify.py` V5）。
- 文本自检：每行文字按 DejaVu Sans 实测宽度 ≤ 框内宽 38.35 mm（最紧一行 -0.10 mm），逐行断言。
- 文字：画布全部英文（无 CJK）；alpha token 119 个，其中说明句 0（全部是节点标签/文件名/sha）。
  本图是谱系台账型（B3 分支），不是数据面板：三个 headline `wide_pct` 有连续条承载；
  文件名与 sha 属身份串，逐条登记在 `NUMBER_TO_SOURCE.tsv`（21 行），可回答「每个数字从盘上哪件重算」。
- 图注（caption）建议：
  「A4 (GSE299152) data lineage. Eight nodes: ↓4 files (sha in label) → obs audit → blind matrix
  (26,628 cells × 36,601 genes; truth 22,042; barcode match 100%) → domain gate (A4 × CN-v2 COMPATIBLE;
  C1 0.924, C2 0.038, C3 0.828; CN-v3 OUT_OF_DOMAIN, diagnostic only) → label map (8 mapped / 2 unmappable)
  → three arms (KB default / tree CN-v2 / fair marker baseline; N = 18 clusters) → score tables
  (bars: cluster-level wide_pct 38.89 / 77.78 / 27.78 on a 0–100 track) → report. sha prefixes identify the
  artefact each node stands for; full sha256 in LINEAGE_NODES.tsv.」

## 边界与未改动项

- 未改 `kb/`、未改 `mcp_server/`、未改任何冻结件（`p0_4_external_run/` 全目录只读；12 件关键件 sha 与
  `RUN_MANIFEST.tsv` 逐件核对一致）；未 commit、未 push。
- 未改评分代码/阈值/映射/库；未重跑任何臂。
- 无下载、无新数据。
