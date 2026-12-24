口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# 02 · R1 / R2 映射件补落盘说明（归档缺口补件）

- 卡：`t_10e03e68`；日期 2026-12-23
- 落位：`/mnt/D/EyeKB/plans/coord_20261223/CN_V4_CANDIDATE_ARCHIVE_20261223/R1_R2_MAPS_20261223/`
- 生成脚本：`CL_SEMANTICS_R3/scripts/10_build_r1_r2_maps.py`（同 sha 副本已随补件进归档子目录）
- 依据：`ARCHIVE_README.md` §已知缺口 1（R1/R2 两套映射件未独立落盘）+ REVIEWER_LLM 12-23 §T2

## 1. 缺口 → 补了什么

| 缺口（原登记） | 补件 | sha256 |
|---|---|---|
| R1 只有"沿用 CN-v2 建法"的说法，盘上无 CN-v4 的文件 | `CN-v4__leaf_to_cl.R1_namemap.json`（22 叶，19 唯一命中 / 3 unresolved） | `28f2b3c3b5c73aaad3a6d4b569a9885e247d6e9f11642a6d674f2ca634d0f930` |
| R2 只写在评分脚本/报告里（FALLBACK_CL 常量），盘上无独立文件 | `CN-v4__leaf_to_cl.R2_concept_fallback.json`（R1 + 3 新叶 → CL:0000575） | `9624eb40d611db6b8efa7c10f6255af9476183c8d11c4b4199dc4098b04aaf68` |
| 补件说明 | `R1_R2_SUPPLEMENT_README.md` | `dbf25c051673546655a78f483b15ef0651d423681de2c5bb310f3cfc1f0a2dd4` |
| 生成脚本副本 | `10_build_r1_r2_maps.py`（与 `CL_SEMANTICS_R3/scripts/` 同名件 sha 相等） | `ec7ad1b6feed1c3d33499c39ee689200f51e4e2ce6854f2c0929e9d3b0a9e953` |
| 子目录清单 | `MANIFEST.sha256`（4 件，两空格格式，`sha256sum -c` 4/4 OK） | `850eb3ac680a1846336721334abb3e7a6c71d456fbc29c668d620564f9b64bd3` |

## 2. 怎么生成的（与既有程序一致，非新造口径）

1. **R1**：逐叶重跑 W7 建 `CN-v2__leaf_to_cl.json` 的同一程序
   （`plans/w7_leaf_cl_20261206/tools/build_sidecars.py` + `cl_lookup.py`）——叶名去 `tissue::` 前缀、
   `norm()` 后与 CL **首选名 / EXACT 同义名**逐字比对；唯一命中 → `cl_id`，0 命中 → unresolved，
   >1 命中 → 报歧义不猜（本树 0 例）。
   - 词表：`cl.obo`（`releases/2026-06-08`，18,914 Term，sha `7e19b4aef8e7fe7720b0c4474c6a5b8713c904ea9ab7b7d5d96f2cb28b8fc51f`）
     ——与建 CN-v2 映射时同一文件。
   - 交叉核对：评测基底 `cl-base.obo`（3,540 Term，sha `c6274fb65cdf740b983a06b74cb678814249d7f8e580c2ec9de54bf204a2b1c7`）
     逐叶重跑，**22/22 结论一致**。
   - 断言：19 个继承叶逐叶复现 `CN-v2__leaf_to_cl.json` 的 `cl_id`；3 新叶（`Corneal_superficial_TDC` /
     `Corneal_suprabasal_PMC` / `Corneal_basal_lTAC`）在两套 OBO 均 **0 命中 → unresolved**。
2. **R2**：= R1 + 3 新叶的 dev 概念回退 `CL:0000575`（corneal epithelial cell），逐叶标注
   `is_posthoc=true` / `evidence=dev_concept_fallback_posthoc`。
3. **与评分脚本对拍**：`03_score_a4_cn_v4.py` / `04_score_reg8.py` / `06_score_reg28.py` 里硬编码的
   `leaf2cl_R1` / `leaf2cl_R2` 与两件映射逐叶一致（22/22 assert，见 `work/r1_r2_build.json`）。
   ⇒ **补落盘不改变任何既有读数**，只是把隐式映射显式化。
4. **未动已冻件**：归档 `MANIFEST.sha256` 117 件保持 117/117 OK，`ARCHIVE_FREEZE.sha256`（README +
   MANIFEST）保持 OK——对拍记录见 `work/selfcheck.json`（开工前/收尾两次快照）。

## 3. 必须同时披露的三件事（照 REVIEWER_LLM §2.2/§2.3）

1. R1 的 `unresolved` 是**名称解析器没命中**，不是「CL 里没有这种类型」、不是「该叶不属于角膜上皮」、
   也不是「模型判错了」。
2. R2 的 `CL:0000575` 是**开发期事后**回退；它只能写「投影至规范 CL 类型后的一致」，不能写「三个细分
   参考叶获得精确验证」。
3. `epithelial cell` 这一叶在 R1/R2 下仍按名解析给 **CL:0000066**，但其内容在 CN-v4 已变成 Limbus_*
   余集（组成见 `tables/T02_EPITHELIAL_RESIDUAL_COMPOSITION.tsv`）——这是名字与内容的错配，本补件
   **不改**该结论，只登记；改名与重新锚定走下一语义版本（见 `03_EPITHELIAL_CELL_RENAME_PROPOSAL.md`）。

## 4. 复算

```bash
# 重出归档子目录（确定性输出，逐字节可复现）
python3 /mnt/D/EyeKB/plans/coord_20261223/CL_SEMANTICS_R3/scripts/10_build_r1_r2_maps.py
# 只读复核全部
python3 /mnt/D/EyeKB/plans/coord_20261223/CL_SEMANTICS_R3/scripts/13_selfcheck.py
```
