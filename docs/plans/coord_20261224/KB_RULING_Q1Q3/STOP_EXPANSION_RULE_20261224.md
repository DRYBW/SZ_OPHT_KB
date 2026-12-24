口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# 扩搜 No-Go 冻结规则 · STOP_EXPANSION_RULE（2026-12-24）

- 裁决来源：`/mnt/D/EyeKB/plans/coord_20261224/DECISION_RECORD_20261224_qwen_kb_decisions.md` §Q3（qwen3.8-max thinking=max，**裁决 = A（照 No-Go 执行）**）
- qwen 回稿原文：`/mnt/D/EyeKB/plans/coord_20261224/OUT_QWEN_KB_DECISIONS_20261224.md` 正文 Q3
- 上游 No-Go 原文：`/mnt/D/EyeKB/plans/coord_20261223/REVIEWER_LLM/OUT_CNV4_RULING_20261223.md` §6.4「Go / No-Go」（第 395–398 行）
- 候选读数源件：`/mnt/D/EyeKB/plans/coord_20261223/EXTCOHORT_SCOUT/REPORT_EXTCOHORT_SCOUT_20261223.md`（§0、§3、§4、§5、§6、§7）
- 冻结候选表副本：本目录 `EXTCOHORT_CANDIDATES_FROZEN_20261224.tsv`（原样复制）
- 性质：**预注册停止规则 + 文档件（零重算、零下载）**。未改 `kb/`、未改 repo 生产码、未改任何冻结件；未下载任何数据文件。

---

## 1. 冻结读数（截至 2026-12-24）

**合格候选 = 0。**

- 五条通道（GEO / CELLxGENE / GSA-Human / SRA / ArrayExpress）重扫成人眼表（cornea / conjunctiva / limbus），**13 个候选进表**
  （`EXTCOHORT_CANDIDATES_FROZEN_20261224.tsv`，13 行）；
- 合格判准 = 同时满足「成人 + 眼表 + 10x 3′/10x sc·snRNA + **公开可得的作者逐细胞标签** + **供者号** + **未用过**」；
- 13 条 `qualifies` 列读数：**12 条 NO + 1 条 BORDERLINE**（C08 Tabula Sapiens - Eye，`verdict = CONDITIONAL_WEAK`）——
  **无一同时满足**上述条件（REPORT_EXTCOHORT_SCOUT §0、§3）。
- **C08 不计合格**：多器官整卷（须亚集）、平台混合（10x 3′ v3 + Smart-seq2）、仅 4 个眼供者、无角膜缘专属类、
  10-12 的 CXG 通道筛查已登记为备选（不新）（REPORT_EXTCOHORT_SCOUT §0、§4；候选表 verdict 列）。
- 其余 12 条拒因分类（候选表 verdict 列）：无公开逐细胞标签 / 受控访问无标签 / 池化无供者号 / 分选亚群 / 纯 raw / 疾病臂 / 空间模态。

---

## 2. 停止规则（R1–R8，硬约束）

| 编号 | 条款 |
|---|---|
| **R1** | 截至 2026-12-24，**合格候选 = 0**（判定以 `EXTCOHORT_CANDIDATES_FROZEN_20261224.tsv` 的 `verdict` / `qualifies` 两列为准）。 |
| **R2** | 扩搜**截止时刻 = 2026-12-30 23:59**（北京时间）。 |
| **R3** | **到期裁定**：到期仍无合格候选 ⇒ 落 **`STOP_EXPANSION` 标记件**（本目录，文件名 `STOP_EXPANSION_<日期>.md`；内容须含：到期时刻、合格候选数 = 0、取证指针、收束版入口），并**转收束版**——以现有 A4 ＋ 证据审计完成资源／方法学论文，**不拿不匹配的数据凑第二份正向验证**（REVIEWER_LLM §6.4 No-Go 原文）。 |
| **R4** | **截止前不得启动 C08 Tabula Sapiens Eye 亚集**（含亚集试探、亚集方案、下载、评分、以亚集为目的的预处理/预注册方案）；亦不得开新通道扩搜。 |
| **R5** | 截止前**任何新任务**（新通道 / 新候选筛查 / C08 亚集试探 / 下载 / 新算力）**需项目负责人书面豁免**；书面 = 落盘 comment 或文件，口头不算；未获书面豁免不得建卡或开跑。 |
| **R6** | 扩搜只保留**最低限度候选表更新 + 12-30 终审**，**不投入新算力**（qwen Q3 原话：不投入新算力，不做 C08 亚集试验）。 |
| **R7** | **反证条件**：只有 12-30 前出现真正合格候选才可翻转（见 §3 六条，须同时满足）。 |
| **R8** | 本规则是**预注册停止规则**，须作为论文适用范围边界的一部分如实写出（qwen Q3：把它作为预注册停止规则和收束版设计的一部分，而不是隐藏）。 |

---

## 3. 反证条件（qwen Q3 原话，六条须同时满足）

> 只有 12-30 前出现真正合格候选，才可翻转。合格候选必须同时满足：
> 1. 通过冻结六门，或仅有可立即闭合且不依赖主观清洗的轻微条件；
> 2. 眼表/眼组织相关，且与训练、基线、已有资源独立；
> 3. 统计单位可落到供者，并有足够供者支撑；
> 4. 标签可映射到现有本体，且不依赖大量人工重命名；
> 5. 输入矩阵、平台、计数定义可审计；
> 6. 域适配闸可计算。
>
> C08 只有在能形成可冻结眼表亚集、供者数/平台/标签/输入定义全部达标后才可重启；否则不做。

---

## 4. 不作 / 不建议（照 EXTCOHORT_SCOUT §7）

- 不建议：拿 Tabula Sapiens 眼表亚集、GSE326016（无公开标签）、GSE242382（池化）去「凑」第二份正向验证——正撞 REVIEWER_LLM §6.4 No-Go 红线。
- 三条低成本翻盘路径（**须先过 PI 的下载/申请批准，未获批准前不得动手**；排序照 scout §6）：
  1. **C01 GSE326016**（GEO 公开，只要向作者要标签表）＞ 2. **C03 HRA007528**（受控，质量最高，需 DAC 申请 + 标签）
  ＞ 3. **C04 HRA001548**（受控，仅中央角膜 4 粗层，同批山东供者系互不独立）。
- 任一条拿到公开逐细胞标签表后再回候选表复评（dim3 解 TBD）；**未拿到前不得把其中任何一条写成合格外部验证卷**。

---

## 5. 冻结候选表副本

| 项 | 值 |
|---|---|
| 文件 | `/mnt/D/EyeKB/plans/coord_20261224/KB_RULING_Q1Q3/EXTCOHORT_CANDIDATES_FROZEN_20261224.tsv` |
| 来源 | `/mnt/D/EyeKB/plans/coord_20261223/EXTCOHORT_SCOUT/EXTCOHORT_CANDIDATES_20261223.tsv` |
| 字节数 | 10,294 |
| sha256（副本 = 源件） | `ed68d28b76ce45dd2401eea72cf538ca9e27c4014ce0f7f0315b800813d64c27` |
| 校验 | `cmp` 源件与副本 → 逐字节相同；`sha256sum` 两件同值 |

复验命令：

```bash
cd /mnt/D/EyeKB/plans/coord_20261224/KB_RULING_Q1Q3
sha256sum EXTCOHORT_CANDIDATES_FROZEN_20261224.tsv
cmp EXTCOHORT_CANDIDATES_FROZEN_20261224.tsv \
    /mnt/D/EyeKB/plans/coord_20261223/EXTCOHORT_SCOUT/EXTCOHORT_CANDIDATES_20261223.tsv && echo IDENTICAL
```

---

## 6. 引数溯源

| 数字 / 判词 | 源件 | 定位 |
|---|---|---|
| 合格候选 = 0；13 个候选；五通道 | `coord_20261223/EXTCOHORT_SCOUT/REPORT_EXTCOHORT_SCOUT_20261223.md` | §0、§2、§3 表 |
| C08 = CONDITIONAL_WEAK / BORDERLINE（多器官整卷、混合平台 10x 3′ v3 + Smart-seq2、4 眼供者、无角膜缘专属类、10-12 已登记、不新） | 同上；候选表 | §0、§4；候选表 C08 行 verdict 列 |
| No-Go 原文（第一周结束仍无合格 ⇒ 停止扩搜、转收束版、不凑第二份正向验证） | `coord_20261223/REVIEWER_LLM/OUT_CNV4_RULING_20261223.md` | §6.4「Go / No-Go」第 395–398 行 |
| 12-30 23:59 截止、不启动 C08 亚集、书面豁免、最低限度维护、反证条件六条 | `coord_20261224/DECISION_RECORD_20261224_qwen_kb_decisions.md` | §Q3；`OUT_QWEN_KB_DECISIONS_20261224.md` 正文 Q3 |
| 三条翻盘路径（C01 ＞ C03 ＞ C04） | `coord_20261223/EXTCOHORT_SCOUT/REPORT_EXTCOHORT_SCOUT_20261223.md` | §6 |

---

## 7. 局限（如实登记）

1. 「合格候选 = 0」是**元数据层**读数（GEO suppl 列表 / series-matrix / GSA 页面 / 论文摘要全文 / CXG 快照）；**未下载任何数据文件**，
   故「标签不存在」的措辞是「元数据层未见公开标签件」（REPORT_EXTCOHORT_SCOUT §6、§9 条 2）。
2. 本轮未新扫其他数据库（如 dbGaP/EGA/Tissue Atlas 门户）；按 qwen Q3「不投入新算力、不延扩搜」，不再开新通道。
3. 本规则不改变任何既有冻结件、不改变 A4 主表、不改变 CN-v4 归档身份；只登记停止规则与候选表冻结副本。
