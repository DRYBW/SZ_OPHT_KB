口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# REPORT_EXTCOHORT_SCOUT_20261223 — KB-EXTCOHORT-SCOUT 新独立外部卷筛查

- 卡：`t_bdb32149`（assignee=AGENT_ROLE，board=pi-briefing）｜产物根：`/mnt/D/EyeKB/plans/coord_20261223/EXTCOHORT_SCOUT/`
- 上游：`plans/coord_20261223/BRIEF_KB_EXTCOHORT_SCOUT_20261223.md` ＋ REVIEWER_LLM `OUT_CNV4_RULING_20261223.md` §6.4
- 纪律：**只读元数据；零下载（未取任何数据文件）；零评分；不改 kb/、不改树、不碰 A4**

## 0. 一句话结论

**合格候选 = 0。** 本轮在 GEO / CELLxGENE / GSA-Human / SRA / ArrayExpress 五条通道重扫成人眼表（cornea / conjunctiva / limbus），13 个候选进表，**没有一个同时满足**「成人 + 眼表 + 10x 3′/10x sc·snRNA + **公开可得的作者逐细胞标签** + **供者号** + 未用过」。

唯一在名义上凑齐「成人 + 供者号 + 作者标签」的是 **C08 Tabula Sapiens - Eye**（CXG `a0754256`）——但它是**多器官整卷、混合平台（10x 3′ v3 + Smart-seq2）、只有 4 个眼供者、无角膜缘专属类**，且 10-12 的 CXG 通道筛查已把它登记为「备选（须亚集）」→ **弱/条件候选，不算合格**。

照 REVIEWER_LLM §6.4 的 No-Go 条件：**第一周（2026-12-23 → 2026-12-30）结束仍无合格研究 ⇒ 停止扩搜，以现有 A4 ＋ 证据审计完成资源／方法学论文的收束版，不拿不匹配的数据凑第二份正向验证。**

## 1. 交付物（本目录）

| 文件 | 内容 |
|---|---|
| `EXTCOHORT_CANDIDATES_20261223.tsv` | **候选表**（13 行 × 23 列）：来源号、细胞数、供者数、平台/计数模式、标签粒度、体积、独立性与暴露、是否用过、verdict、qualifies |
| `INDEPENDENCE_EXTCOHORT_20261223.tsv` | **七维独立性 + 隐性循环表**（13 行 × **27 列，列名与 `INDEPENDENCE_REGISTRY_A4_filled.tsv` 逐字一致**） |
| `EXCLUSIONS_20261223.tsv` | 31 条已筛掉记录（已用/空间/体外/婴幼儿/非人/bulk/单层/池化/微生物组）+ 拒因 + 证据指针 |
| `SCREEN_SUMMARY_20261223.json` | 五通道检索计数（从快照直接算出，可复算） |
| `work/` | 全部脚本 + 元数据快照（GEO eutils、CXG 全量快照、series-matrix、SRA study 表、供者池 JSON） |
| `MANIFEST.sha256` | 本目录交付件 + 关键 work 件 sha256（`sha256sum -c` 可验） |

## 2. 通道与检索式（可复算）

### 2.1 CELLxGENE（`work/cxg_datasets_20261223.json`，10,079,584 B，sha256 `d7e5226d…ad8b6`）
- **2,311 个 dataset — 与 12-21 快照（`external_cohort_scout_20261221/work/cxg_datasets_20261221.json`）sha256 字节级相同 ⇒ 12-21 之后 CXG 无新增**。
- 眼表相关（cornea / cornea epithelium / conjunctiva / limbus / ocular surface region）：**15 dataset / 4 collection**：
  - `0f7d022a`（Human Ocular Surface Cell Atlas，4 dataset）→ **已用**（D002 baseline 母体、CN-v2 建库源）
  - `63d03351`（Cell atlas of the human ocular anterior segment，6 dataset）→ **GSE199013，已用**（evalset C 臂 + 4/5 供者已在 CN-v2 参考）
  - `4ea9a90e`（Zebrafish Atlas）→ 非人
  - `e5f58829`（Tabula Sapiens，多 dataset）→ **C08**（名义合格、实为弱/条件候选）

### 2.2 GEO（eutils esearch/esummary，2026-12-23 现取）
检索式（`work/s2_geo_os_search.py`，均 `Homo sapiens[Organism] AND gse[Entry Type]`）：
- `os_sn`（cornea/conjunctival/limbus/ocular surface × single-nucleus 词）→ 8
- `os_sc`（同上 × single-cell 词）→ 98
- `os_sc_all`（同上，不限模态词）→ 476
- 并集 **476** 个 series；esummary 476 行；**USED 21 / NEW 455**；NEW 中人类 418；NEW + 人类 + 单细胞词短名单 **27**（`work/geo_os_new_shortlist_20261223.tsv`）
- 交叉核：把 12-21 M1 的 eye 全量检索（503 series）与本轮 476 求差 → 仅 1 条含眼表关键词且不在本轮（GSE201446 美西螈，非人）⇒ **眼表检索无漏**

### 2.3 SRA（db=sra，1058 runs，取 1000 条 → 87 个 study，`work/sra_os_studies_20261223.json`）
- 87 个 study 里绝大部分是 GEO/BioProject 镜像；**唯一不在前四通道、且为成人眼表 scRNA 的新线索 = `SRP362101` / `PRJNA811717`**（Regeneron，6 个成人全角膜，144 runs FASTQ，无 GEO、**纯 raw**）→ C09

### 2.4 GSA-Human（NGDC 网页检索 db=hra，经 web 渲染，2026-12-23）
- `cornea` → 2：**HRA001548**（C04）、**HRA002647**（C06）
- `limbus` → 1：**HRA000729**（C05）
- `conjunctiva` → 0
- `"ocular surface"` → 6：全部为微生物组/宏基因组（HRA010793 / HRA020828 / HRA005329 / HRA005328 / HRA005002 / HRA005003）→ 拒
- 逐条页面取证：HRA007528（C03，4 男性 33/50/68/88 岁，8 角膜，25,604 细胞）、HRA007620（C07，同供者空间层）、HRA001548、HRA000729、HRA002647（4 正常 + 4 糖尿病，central/limbus/endo）
- 与 12-16 `val_coverage_20261216/EXTERNAL_CANDIDATES_ROUND2.tsv` 的 GSA-Human 扫描（12 条角膜 GSA 条目）对照：**结论一致，全部 INSUFFICIENT**（受控访问 + 无公开逐细胞标签表）；本轮新增复核 HRA002647 发布页（2026-06-25）与 HRA000729 供者页（无年龄字段）

### 2.5 ArrayExpress / BioStudies（BioStudies API，2026-12-23）
- `cornea` 110 / `conjunctiva` 23 / `limbus` 14 / `"ocular surface"` 19
- 绝大多数是 E-GEOD（GEO 镜像）或 bulk 芯片；**人眼表 scRNA 仅 `E-MTAB-11027`**（C13，804 个 PTPRC+ 免疫细胞、3 供者池化）；`E-MTAB-1498` 为 LCM bulk（1 眼）→ 拒

### 2.6 供者池（身份级核验输入，`work/pool_donors_20261223.json`）
- `cn_ref_v2` obs donor_id：**45** 个；`ref_CN-v3_raw`：**22** 个；`baseline_donors.tsv`：**341** 个
- 候选可核者：**C01 6 个供者代号 ∩ 三池 = 0**；**C08 TSP3/TSP5/TSP15/TSP21 ∩ 三池 = 0**；其余为匿名/池化（UNKNOWN，不可核）
- 附带发现（不影响本轮结论）：`D002_ocular_surface` obs 的 9 个 study 含 `chen_cornea / chen_limbus / chen_sclera`（institute=Baylor College of Medicine），与 HRA007528（Wenzhou Medical University Eye Hospital）不是同一机构来源 → C03 的供者与 D002 建库供者**不是同一批**的可能性高，但名字层无法证实

## 3. 候选一览（13 条；详见 `EXTCOHORT_CANDIDATES_20261223.tsv`）

| id | 来源 | 组织/阶段 | 供者 | 细胞 | 作者逐细胞标签 | lit_db | verdict | 合格？ |
|---|---|---|---|---:|---|---|---|---|
| C01 | GEO GSE326016 | 成人角膜缘（3 DM + 3 非 DM，6 供者代号） | 6 | 未报 | **无公开件**（GEO 仅 matrix） | 独立 | INSUFFICIENT_NO_PUBLIC_LABELS | NO |
| C02 | GEO GSE242382 | 结膜（4 供者池化 1 库）+ 类器官/ALI | 池化 4 | 未报 | **有**（LX237_clusters.tsv.gz） | 独立 | INSUFFICIENT_POOLED | NO |
| C03 | GSA-Human HRA007528 | 成人全角膜+3mm 巩膜/结膜缘（33/50/68/88 岁×4 男，8 眼） | 4 | 25,604 | **无公开件**（受控） | EXPOSED | INSUFFICIENT_CONTROLLED_NO_LABELS | NO |
| C04 | GSA-Human HRA001548 | 中央角膜分层（上皮+基质 3、内皮 3） | 3 | 34,530 | **无公开件**（受控） | EXPOSED（+marker 库） | INSUFFICIENT_CONTROLLED_NO_LABELS | NO |
| C05 | GSA-Human HRA000729 | 成人角膜缘（4 男，6 样本） | 4 | 未报 | **无公开件**（受控） | 独立 | INSUFFICIENT_CONTROLLED_NO_LABELS | NO |
| C06 | GSA-Human HRA002647 | 成人角膜（4 正常+4 糖尿病；中央/缘/内皮） | 8 | 未报 | **无公开件**（受控） | 独立 | INSUFFICIENT_DISEASE_CONTROLLED | NO |
| C07 | GSA-Human HRA007620 | 同 C03 供者，scStereo-seq **空间** | 4 | spots | 无 | EXPOSED | INSUFFICIENT_MODALITY | NO |
| C08 | CXG a0754256（Tabula Sapiens - Eye） | 成人全眼（含角膜/结膜/眼表区；4 供者 40–57 岁） | 4 | 34,273（全眼） | **有**（CXG cell_type 39 类） | 独立 | CONDITIONAL_WEAK | **BORDERLINE** |
| C09 | SRA SRP362101 / PRJNA811717 | 成人全角膜（6 眼） | 6 | 未报 | **无**（纯 raw，144 runs） | EXPOSED（+marker 库） | INSUFFICIENT_RAW_ONLY | NO |
| C10 | GEO GSE225355 | 成人角膜缘上皮 snRNA（10 样本池 1 库） | 池化 | 未报 | 无公开件 | EXPOSED | INSUFFICIENT_POOLED | NO |
| C11 | GEO GSE250294 | 角膜 AALlow/AALhigh 分选（2 样本） | 未报 | 未报 | 无 | 独立 | INSUFFICIENT_SORTED_SUBSET | NO |
| C12 | GEO GSE156524 | ABCB5+ LSC 分选（3 供者 28/46/59 岁） | 3 | 未报 | 无（DEGs only） | 独立 | INSUFFICIENT_SORTED_SUBSET | NO |
| C13 | ArrayExpress E-MTAB-11027 | 角膜缘 PTPRC+ 免疫细胞（3 供者池化 1 库） | 3 池化 | 804 | n/a | EXPOSED | INSUFFICIENT_POOLED_TINY | NO |

## 4. 为什么都不合格（逐条要点）

- **C01 GSE326016**（唯一「新 + 成人 + 角膜缘 + 6 个逐样本供者代号」的 GEO 卷）：GEO 补充件只有每样本 matrix（404 MB RAW.tar 内 18 个文件，**无任何标签文件**）；论文（Ocul Surf 2026，PMID 42880494）报 13 簇但**非开放获取**、SI 拿不到；年龄只写「age-matched」未报具体值；3/6 为糖尿病臂。→ **缺「公开可得的作者逐细胞标签」；年龄待核；需按疾病臂处理**。
- **C02 GSE242382**（唯一结膜组织卷）：组织库 `LX237` 由 4 个健康球结膜活检**池化**（无逐细胞供者号），另有类器官/ALI（体外）；**单一组织库、结膜单部位**（无角膜/缘）。
- **C03 HRA007528**：最强健康成人全角膜线索（33–88 岁 4 男、8 眼、25,604 细胞、10x 3′），但 **GSA-Human 受控访问**（DAC HDAC004091）、**无公开逐细胞标签表**（SI 只有图 + DEG xlsx）、供者匿名。
- **C04 HRA001548**：受控 + 无逐细胞标签表；且只做「中央角膜分层」（上皮+基质 / 内皮 3+3），4 类粗层；与 HRA000729/781/783/002647 共用山东同一供者命名系（彼此不独立）；其 snRNA 对照是已用的 GSE199013。
- **C05 HRA000729**：受控 + 无标签表 + 仅角膜缘 + 供者年龄不在 GSA 元数据。
- **C06 HRA002647**：4 正常 + 4 糖尿病，中央/缘/内皮全有，但**有疾病臂**、无发表、受控、无标签。
- **C07 HRA007620**：空间（scStereo-seq），与 10x 3′ 输入模式不匹配。
- **C08 Tabula Sapiens - Eye**：名义上成人（40/45/46/57）+ donor_id（TSP3/5/15/21）+ CXG cell_type（含 conjunctival epithelial cell、corneal epithelial cell、keratocyte），**但**：多器官整卷（须亚集）、**平台混合**（10x 3′ v3 + Smart-seq2）、仅 4 个眼供者、**无角膜缘专属类**、眼表亚集细胞数未报（全眼 34,273）、10-12 已登记备选（**不新**）。→ 条件候选，须 REVIEWER_LLM/PI 裁定是否接受，不作为「合格」计。
- **C09 SRP362101**：SRA-only、纯 raw（144 runs FASTQ，首 20 runs 10.9 GB，估总 ~78 GB）、无任何处理矩阵/标签；论文 16 簇只在文内；已进 lit DB（EXPOSED）。
- **C10 GSE225355**：单库池化 10 样本（无供者号）；snRNA；无标签文件。
- **C11 GSE250294**：2 个分选亚群样本（AALlow/high）；无供者号。
- **C12 GSE156524**：分选 ABCB5+ LSC（体外）、3 供者、无逐细胞标签。
- **C13 E-MTAB-11027**：804 个 PTPRC+ 免疫细胞、3 供者池化、单谱系。

## 5. 七维独立性 + 隐性循环（`INDEPENDENCE_EXTCOHORT_20261223.tsv`）

列名与 `INDEPENDENCE_REGISTRY_A4_filled.tsv` **逐字相同（27 列）**；状态词沿用 README 的 INDEPENDENT / EXPOSED / UNKNOWN / NA / TBD。

- **dim1（研究独立）**：13 条全部 **INDEPENDENT**（均不在 registered_union(247) / registered_toolbench(192) / EVALSET_FREEZE / CN-v2·CN-v3 建库语料 / baseline 名单）。
- **dim2（供者独立）**：仅 **C01、C08** 到「名字层 ∩ 三池 = 0」（可复算，`work/pool_donors_20261223.json`）；其余为 **UNKNOWN/TBD**（匿名或池化，无法核）。
- **dim3（真值独立）**：皆 **TBD**——没有任何一条能拿到公开逐细胞作者标签表来审（这正是全军落选的主因）。
- **dim4（知识暴露）**：**EXPOSED** 5 条（C03 40390022、C04 41060151、C07 同 C03、C10 38514716、C13 35280984、C09 34381080）；其余 **INDEPENDENT**（C01 42880494、C02 38215738、C05 33964410、C06 无发表、C08 abl4896、C11 39706176、C12 35947947 均不在 lit DB v3.1_2026-12）。
- **dim5 / dim6**：皆 **TBD**（未下载，C1/C2 未算；标签词表未验）。
- **dim7（版本独立）**：无冻结旧版 → NA/INDEPENDENT。
- **dim8（隐性循环）**：`kb/markers/*.json` 字面命中 2 条——C04（41060151 → `markers_membrane_v1.json`）、C09（34381080 → `markers_membrane_v1.json`）→ 该两条若放行须启用来源排除敏感性；其余 0 命中。
- `full_production_eval_allowed = NO`（13/13）；`origin_exclusion_sensitivity_required = NA`。

## 6. 「无合格候选」的边界与能翻盘的三条（不硬凑）

**边界**：本轮判定全靠元数据（GEO suppl 列表 / series-matrix / GSA 页面 / 论文摘要+全文 / CXG 快照），**未下载任何数据文件**；因此「标签不存在」的读数在措辞上是「**元数据层未见公开标签件**」。要翻盘只有三条路，且都要先过 PI 的下载/申请批准：

1. **HRA007528**（C03）——DAC 申请（HDAC004091）＋ 向作者要逐细胞标签表；若拿到，是唯一「新 + 健康成人 33–88 岁 + 全角膜含 3mm 结膜缘」的 10x 3′ scRNA 卷。风险：受控审批周期；匿名供者；标签表可能仍不给。
2. **GSE326016**（C01）——GEO 数据公开（404 MB，<1GB），但**标签表要向作者要**（Ocul Surf 2026）；且需确认年龄与疾病臂口径。这是**唯一不需要受控审批**的翻盘路。
3. **HRA001548**（C04）——DAC 申请；但只有中央角膜 4 个粗层，且同批山东供者系互相不独立 → 优先级最低。

（不建议：C09 SRP362101 需从 144 个 raw run 重跑+向作者要簇名，成本高且已 EXPOSED。）

## 7. 建议（按 REVIEWER_LLM §6.4 的 Go / No-Go）

> **Go**：找到适用域、输入模式、作者标注粒度、独立性均满足要求的数据，在接触评价结果前冻结完整协议。
> **No-Go**：若第一周结束仍无符合条件的研究，停止扩大搜索成本，以现有 A4 和证据审计完成资源／方法学论文的收束版，不拿不匹配的数据凑第二份正向验证。

- 本轮（12-23）扫完五条通道 → **无合格候选**。
- 建议 ①：**本周（至 2026-12-30）不再开新通道扩搜**；把 C08 的「条件候选」交 REVIEWER_LLM/PI 一句话裁定——若判「不算」（多器官 + 混合平台 + 仅 4 眼供者 + 不新），则**触发 No-Go**，按 REVIEWER_LLM 收束；
- 建议 ②（可选、需 PI 批）：若 PI 愿意走「向作者索要标签表 / DAC 申请」这两条低成本路，优先级 **C01（GEO 公开，只要标签） > C03（受控但质量最高） > C04**；任一条拿到标签表后再回到本表复评（dim3 解 TBD）——**未拿到前不要把其中任何一条写成「合格外部验证卷」**。
- 不建议：拿 Tabula Sapiens 眼表象集、GSE326016（无标签）或 GSE242382（池化）去「凑」第二份正向验证——正撞 REVIEWER_LLM 的 No-Go 红线。

## 8. 复算入口

```
cd /mnt/D/EyeKB/plans/coord_20261223/EXTCOHORT_SCOUT/work
python3 s1_cxg_ocularsurface.py        # CXG 快照 sha + 眼表 15 行
python3 s2_geo_os_search.py            # GEO esearch+esummary（三条检索式）
python3 s3_screen_geo.py               # 平表 + USED/NEW + 单细胞短名单
python3 s4_fetch_candidates.py GSE326016 GSE242382 GSE225355 GSE250294 ...   # series-matrix + suppl 列表
python3 build_deliverables.py          # 候选表 + 七维表 + SCREEN_SUMMARY
python3 build_exclusions.py            # 排除表
sha256sum -c MANIFEST.sha256
```

## 9. 局限

1. GEO 检索按关键词（cornea/conjunctival/limbus/ocular surface）＋ Human 过滤；已与 12-21 的 eye 全量检索交叉核（差集仅 1 条非人）→ 未见漏。
2. 「作者逐细胞标签可得性」只做**元数据层**判定：GEO 补充件文件清单、series-matrix 特性、GSA 页面、论文摘要/全文；**未下载任何数据行**；若作者把标签表只放在私人请求/审稿附件里，本轮看不到（列为待核）。
3. 「供者号」在多数卷里是匿名或池化（HRA 全匿名、GSE242382/GSE225355/E-MTAB-11027 池化），只能记 UNKNOWN；C01/C08 到名字层可比。
4. CXG 快照与 12-21 字节级相同（无 12-21→12-23 新增）；GEO 最新眼表条目是 2026-12-21 GSE360952（角膜上皮细胞 PEG-300 处理，体外实验，未纳入候选）。
5. 未修改 kb/、树、A4、评测脚本；本卡只写 `plans/coord_20261223/EXTCOHORT_SCOUT/`。
