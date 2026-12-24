口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# CN-v4 · R1 / R2 叶→CL 映射件补件（2026-12-23，卡 t_10e03e68）

补件性质：**归档缺口补件**。REVIEWER_LLM 12-23 回执 §T2 与 `ARCHIVE_README.md` §已知缺口 1 点名：CN-v4 的
R1/R2 两套映射件当时只写在脚本/报告里、没有独立落盘的机器可读文件。本目录补齐这两件。
**未改动归档已冻 117 件**（`../MANIFEST.sha256` 仍 117/117 OK，`../ARCHIVE_FREEZE.sha256` 仍 OK，逐件见
`CL_SEMANTICS_R3/work/selfcheck.json` 的开工/收尾对拍）。

## 两件

| 文件 | 读法 | 内容 | sha256 |
|---|---|---|---|
| `CN-v4__leaf_to_cl.R1_namemap.json` | R1 名称解析 | 22 叶逐叶重跑 W7 程序：19 叶唯一命中（与 CN-v2 逐叶一致），3 新叶 0 命中 → unresolved | `28f2b3c3b5c73aaad3a6d4b569a9885e247d6e9f11642a6d674f2ca634d0f930` |
| `CN-v4__leaf_to_cl.R2_concept_fallback.json` | R2 概念回退 | R1 + 3 新叶 → CL:0000575（post-hoc dev 回退） | `9624eb40d611db6b8efa7c10f6255af9476183c8d11c4b4199dc4098b04aaf68` |

- 词表：`cl.obo`（`releases/2026-06-08`，18914 Term，sha `7e19b4aef8e7fe7720b0c4474c6a5b8713c904ea9ab7b7d5d96f2cb28b8fc51f`）——与 W7 建
  `CN-v2__leaf_to_cl.json` 同一文件；另用评测基底 `cl-base.obo`（3540 Term，sha
  `c6274fb65cdf740b983a06b74cb678814249d7f8e580c2ec9de54bf204a2b1c7`）逐叶交叉核对，**22/22 结论一致**。
- 三新叶名（`Corneal_superficial_TDC` / `Corneal_suprabasal_PMC` / `Corneal_basal_lTAC`）在冻结 CL 词表
  首选名与 EXACT 同义名中均无命中（两套 OBO 同结论）：R1 下 unresolved，不是「类型不存在」的断言。
- 19 个继承叶逐叶复现 `CN-v2__leaf_to_cl.json` 的 cl_id（assert，见 `work/r1_r2_build.json` 的
  `checks`）。
- 与评分脚本（`../scripts/03_score_a4_cn_v4.py`、`04_score_reg8.py`、`06_score_reg28.py`）里硬编码的
  `leaf2cl_R1` / `leaf2cl_R2` 语义逐叶对拍一致（22/22 assert）——这两件映射不改变任何既有读数，只是把
  当时的隐式映射显式落盘。
- ⚠ `epithelial cell` 这一叶：**名字解析仍给 CL:0000066**（名字逐字匹配），但其内容在 CN-v4 已变成
  Limbus_* 余集（见 `CL_SEMANTICS_R3/03_EPITHELIAL_CELL_RENAME_PROPOSAL.md`）。这是 R1/R2 的已知语义
  错配，属下一语义版本（R3）要解决的问题；本补件不改名解析结论，只登记事实。

## 不允许的用法（照 REVIEWER_LLM T2）

- 不得把 R1 或 R2 **任一个**写成 CN-v4 已被独立验证优于 CN-v2 的主证据；冻结主结果仍是 CN-v2 原表。
- R2 的 CL:0000575 不得写成「局部细分叶获得精确验证」；只能写「投影至规范 CL 类型后的一致」。
- 本目录不是 release 件，不覆盖 `TREE_REGISTRY.*`，不进 kb/，不改生产路由。

## 复算

`python3 /mnt/D/EyeKB/plans/coord_20261223/CL_SEMANTICS_R3/scripts/13_selfcheck.py`（只读复核）
或 `python3 /mnt/D/EyeKB/plans/coord_20261223/CN_V4_CANDIDATE_ARCHIVE_20261223/R1_R2_MAPS_20261223/10_build_r1_r2_maps.py`（重出本目录；输出确定，逐字节可复现）。
