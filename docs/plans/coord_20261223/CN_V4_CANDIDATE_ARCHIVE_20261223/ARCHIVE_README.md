# CN-v4 开发候选不可变归档（as-of 2026-12-23）

来源：`/mnt/D/EyeKB/plans/coord_20261222/cn_v4_dev/`（原样复制，逐文件 sha 已核：`MANIFEST.sha256` 117/117 OK，0 失败）。
归档依据：gpt-6.3-REVIEWER_LLM 2026-12-23 回稿（`../REVIEWER_LLM/OUT_CNV4_RULING_20261223.md`）T1 裁决——
**暂不登记为正式 ALT（PRIMARY CN-v2 / 默认路由不变），立即把 CN-v4 从"本地可运行开发件"提升为不可变、可引用、不可自动路由的研究候选件；不回滚、不继续改树。**

## 版本身份

| 项 | 值 |
|---|---|
| 版本号 | CN-v4（开发候选；非正式注册表版本） |
| 参考 | `cn_ref_v4.h5ad` sha256 `5545ae1c9660cb7ccd10e41fbf78ee32bbc971e6c5c980fd13916f0e299faea3`（27,040 细胞 × 35,468 基因 / 22 叶 / 9 粗类 / 45 供者） |
| precompute | `precomp_cn_v4.h5` sha256 `ddc63b330d1fa2d2b19b4008d778c086edf94341ddeb6c9b8b4fafc3437391f9` |
| marker 表 | `cn_ref_markers_v4/reference_markers.h5`（231 对 = C(22,2)） |
| 本地注册覆盖件 | `registry/TREE_REGISTRY_DEVCNV4.{tsv,json}` + `registry/refmarkers_index_DEVCNV4.json`（只走环境变量覆盖，repo `TREE_REGISTRY.*` 未动） |
| 建树报告 | `REPORT_CN_V4_DEV_20261222.md` |
| 逐叶/回归/闸表 | `tables/T01..T10_*.tsv` |
| 脚本 | `scripts/01..10_*.py`（复算入口见 `README.md`） |
| 归档时间 | 2026-12-23 |

## 允许 / 禁止用途（依 REVIEWER_LLM 12-23 回稿 T1 §1、§3）

- 允许：论文中作为**探索性参考粒度与评价敏感性**候选件引用（引用须带本归档身份与 sha）。
- 允许：配对错误归因、叶定义与映射审定、下一阶段实验方案设计。
- **禁止**：默认路由、自动选择、未知组织的泛眼注释、未经验证的非眼表及发育期数据。
- **禁止**：据此声称「相对 CN-v2 普遍增益」「跨域无退化」「角膜亚型识别能力已获独立验证」。
- 剩余三周不再改树（不切新叶、不补 goblet 叶、不为补满 cap 扩参考池、不改采样/权重/阈值）。

## 呈报口径（REVIEWER_LLM 建议的注册限定句，将来若通过 ALT 登记时使用）

> CN-v4 为显式选择的研究性备选参考树，限已确认属于目标眼表组织、且满足预设输入兼容性条件的数据使用。其新增叶表示参考数据中的角膜上皮局部分层，不代表三个独立且已经外部验证的 CL 类别。不用于默认路由、未知组织的泛眼注释、未经验证的非眼表及发育期数据，亦不得据此声称相对 CN-v2 普遍增益、跨域无退化或角膜亚型识别能力已获独立验证。

## 已知缺口（如实登记，未补造）

1. **无独立落盘的 R1 / R2 两套映射件**：R1 沿用 CN-v2 建法（`plans/w7_leaf_cl_20261206/CN-v2__leaf_to_cl.json`），R2 概念回退（三新叶 → CL:0000575）写在脚本/报告里但未单列为映射文件；REVIEWER_LLM 归档清单点名的这一件目前不存在 → 列为缺口（可另开小卡生成，未做）。
2. `epithelial cell` 叶名与内容已不匹配（只剩角膜缘上皮 Limbus_*，按名称解析仍映 CL:0000066）→ REVIEWER_LLM 裁：下一语义版本改名（建议类似 `Limbal epithelial reference group`）。
3. 三个新叶在 CL 无规范词条（R1 下 unresolved → unmappable）。
4. `Corneal_basal_lTAC` 1,171 < cap 1,500（dev-20 池可及细胞数限制）。
5. 28 卷 721 簇单位不可复算（语料无细胞→簇列），本报告给的是逐细胞配对。

## 归档完整性

- `MANIFEST.sha256`：117 件逐文件 sha256（`sha256sum -c` 117/117 OK）
- `ARCHIVE_FREEZE.sha256`：本 README + `MANIFEST.sha256` 的 sha256（归档冻结锚）
