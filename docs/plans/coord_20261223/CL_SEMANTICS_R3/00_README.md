口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# 00 · KB-CL-SEMANTICS-R3 交付包（2026-12-23，卡 t_10e03e68）

落位：`/mnt/D/EyeKB/plans/coord_20261223/CL_SEMANTICS_R3/`
性质：**只出设计与只读件。** 未落地生产、未改 `TREE_REGISTRY.*`、未改 `kb/`、未改归档已冻 117 件、
未登记 ALT、未给任何卷打分。

## 交付清单

| 文件 | 内容 |
|---|---|
| `01_R3_SEMANTIC_PROJECTION_CONTRACT_v1.md` | **件①** R3 语义投影契约设计（九字段 + 六条规则操作化 + 全臂一致政策 + 三栏报告定义 + 版本化与先锁后开卷 + R1/R2 定位） |
| `01b_R3_CONTRACT_SCHEMA_v1.json` | 契约的机器可读版（字段类型、`mapping_relation` 受控词表、三栏公式、禁用措辞） |
| `02_R1_R2_MAPPING_SUPPLEMENT.md` | **件②** R1/R2 映射件补落盘说明（sha 表、生成方法、断言、未动已冻件的对账、必须披露的三件事） |
| `03_EPITHELIAL_CELL_RENAME_PROPOSAL.md` | **件③** `epithelial cell` 剩余叶改名提案（实际组成 + limbal CL 候选覆盖 + 能不能整叶映射的裁定 + 改名检查单） |
| `04_INDEPENDENT_ADJUDICATION_PLAN_v0.1.md` | 附：独立审定方案（盲评 22 叶、2 人 + 分歧第三人、2/2 一致定稿、分歧 fail-closed、不设 κ 线） |
| `tables/T01_BLIND_LEAF_DOSSIER_22LEAVES.tsv` | 22 叶盲评用叶档案（`CNV4:L01..L22`；**无任何得分列**） |
| `tables/T02_EPITHELIAL_RESIDUAL_COMPOSITION.tsv` | L12 剩余叶实际组成（抽样 1,500 + dev-20 池 31,872 两层；作者标签 / study / tissue） |
| `tables/T03_LIMBAL_CL_ANCHOR_CANDIDATES.tsv` | 角膜缘相关 CL 候选条目 + is_a 链 + EXACT 同义名 |
| `scripts/10_build_r1_r2_maps.py` | R1/R2 两件映射与归档子目录的生成脚本（确定性；可复算） |
| `scripts/11_epithelial_composition.py` | 组成与 CL 事实的只读取证脚本 |
| `scripts/12_manifest.py` | 本目录 MANIFEST 生成（两空格格式，排除自身） |
| `scripts/13_selfcheck.py` | 只读复核（归档 117 件零改动、R1/R2 断言、盲评底册无得分列等） |
| `work/r1_r2_build.json`、`work/epithelial_composition.json`、`work/selfcheck.json` | 取证与复核落盘件 |
| `MANIFEST.sha256` | 本目录逐文件 sha（`sha256sum -c` 验） |

**归档子目录（件② 落盘处）**：
`../CN_V4_CANDIDATE_ARCHIVE_20261223/R1_R2_MAPS_20261223/`
＝ `CN-v4__leaf_to_cl.R1_namemap.json`（sha `28f2b3c3…`）
＋ `CN-v4__leaf_to_cl.R2_concept_fallback.json`（sha `9624eb40…`）
＋ `R1_R2_SUPPLEMENT_README.md` ＋ `10_build_r1_r2_maps.py` 副本 ＋ 自己的 `MANIFEST.sha256`。

## 关键数字（每个都能从 `scripts/` 重跑出来）

- CN-v4 = 22 叶 / 27,040 参考细胞；R1 名称解析：**19 叶唯一命中、3 新叶 0 命中（unresolved）**，
  两套冻结 OBO（`cl.obo` 18,914 Term / `cl-base.obo` 3,540 Term）**22/22 同结论**；19 个继承叶逐叶复现
  `CN-v2__leaf_to_cl.json`；与评分脚本硬编码的 `leaf2cl_R1/R2` **22/22 一致**（补落盘不改任何读数）。
- `epithelial cell` 叶（`CNV4:L12`）实际组成 = 四条 `Limbus_*` 作者标签：基底 LSC/LPC 44.5%（池）/41.2%（抽样）、
  基底上 eTAC-ConjFate 34.8%/37.9%、表层 TDC-like 15.4%/15.9%、基底上 eTAC-CorFate 5.4%/5.1%
  （池 = dev-20 残差 31,872 细胞；抽样 = `cn_ref_v4` 1,500）。
- 冻结 CL 中唯一 limbal 专用条目 `CL:4033093`（limbal epithelial stem cell of cornea）只覆盖基底段，
  其 `is_a` 链为 `CL:4033093 → CL:0000036 → CL:0000255 → CL:0000000`，**不经 `CL:0000066`**；
  三候选（`CL:4033093`/`CL:1000432`/`CL:0000575`）LCA = `CL:0000255` eukaryotic cell。
  ⇒ 提案建议改名后该叶 `mapping_relation=unresolved`（fail-closed），并给出粗锚点并列选项。

## 边界与复算

- 本卡**没有**生成 `CN-v4__semantic_projection_v1.0.json`（只出设计与审定方案；落地另开卡）。
- 本卡**没有**给出三新叶与 L12 的锚点结论（那是审定者的活）。
- 复算：`python3 scripts/13_selfcheck.py`（只读）；重出映射件：`python3 scripts/10_build_r1_r2_maps.py`。
