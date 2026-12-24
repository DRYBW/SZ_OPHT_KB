口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# 【KB-B1-BOUNDARY】B1 胎期单核「适用边界研究」协议 + 域适配闸 · 报告

卡 `t_b2f40c4a`（assignee AGENT_ROLE，board=pi-briefing，2026-12-24）｜协调者：AGENT_ROLE
上层任务书：`/mnt/D/EyeKB/plans/coord_20261224/BRIEF_KB_B1_BOUNDARY_20261224.md`
上游裁决：`DECISION_RECORD_20261224_qwen_kb_decisions.md`（qwen3.8-max Q2 = **B**；复裁维持 B、依据重写）
预注册（口径以本件为准，FROZEN v1.0）：`/mnt/D/EyeKB/plans/coord_20261221/p0_4_prereg_20261221/PREREG_EXTERNAL_B1_CXG_c8cba7d2_v1.0.md`
数据（只读）：`/mnt/D/EyeKB/plans/p0_4_external_run/01_download/B1/97fc8fab-39b6-4a99-b1e2-2c9bf260cc96.h5ad`
产出目录：`/mnt/D/EyeKB/plans/coord_20261224/B1_BOUNDARY/`

---

## 0. 一页结论（先给）

**判定 = `OUT_OF_DOMAIN`**（由主臂 DEV-RET-v1 的 **C1 ∧ C2** 决定）→ 按预注册 §3.5：如实记 `OUT_OF_DOMAIN`、**停在此卷**、只出降级披露；**B1 不进主准确率表**（不参与主表汇总/加权/模型选择/放行阈值）。

| 臂 | 角色 | C1（阈 ≥0.90） | C2（阈 ≤0.25） | C3（只记录，阈 ≥0.60） | 判决 |
|---|---|---|---|---|---|
| B1 × **DEV-RET-v1** | **PRIMARY** | **0.960** ✅ | **0.449** ❌ | 0.584（BELOW，仅记录） | **OUT_OF_DOMAIN** |
| B1 × **DEV-EYE-v1** | SECONDARY（并列，不替代主臂） | 0.753 ❌ | 0.825 ❌ | 0.962（PASS，仅记录） | OUT_OF_DOMAIN |

- 一句话：**基因检出谱**这一维与发育视网膜参考高度一致（C1 0.960），但**核糖体蛋白检出**这一维差了 0.449（查询侧核糖体检出中位仅 0.135，参考 0.584）→ 预注册判决式 C1 ∧ C2 不成立 ⇒ `OUT_OF_DOMAIN`。这是**核悬液输入**的直接指纹（同族核参考 RET-v1 的核糖体检出中位也只有 0.268；`EVAL_PROTOCOL` §5.1）。
- **不是**「注释器在胎期失效已证实」：闸是**预定义的计数谱可比性筛查规则**，不是已验证的适用域预测器（预注册 §3.4）。对外只能写「为限制跨计数谱比较的解释范围，系统预先规定了基于基因检出谱与核糖体蛋白检出差异的技术可比性规则」。
- **悬液类型核实（任务书点名要核）**：既有过闸的 3′ 视网膜臂**均为 whole-cell**（`ref_RET3P_raw.h5ad` obs `suspension_type = cell` 15,990/15,990，本卡实测；`EVAL_PROTOCOL` §5.1 登记 GSE155288 = `whole_cell` + `3prime`；TRIAL_REPORT 第 63 行记 GSE196235 因 `suspension_type=nucleus` 被排除）⇒ **不删**「核悬液输入」措辞，按上游给定名称：
  「**B1 胎期单核 10x 3′ v3 适用边界研究：跨发育期（胎期 9–15 pcw）+ 核悬液输入**」。
  （并列披露：盘上另有同核计数谱族的 `COMPATIBLE` 臂 `RET-v1 × GSE226108`，但仅覆盖 10 类中的 5 个易类；故「核悬液」只相对主表 3′ 细胞臂成立。）
- **ST-B1-1..3 全未触发**：`n_obs` = 402,993（dev 0.0000%）；全卷检出率分块算完（未遇内存不可承受）；B1 目录仅 1 个 h5ad（另两卷未下、未读、未并表）。
- **本卡未做**：未评分、未建盲件、未跑 KB `query_marker`、未跑任何树的注释、未下载、未改树/`kb/`/冻结主表、**未写出任何 B1 的主表准确率数字**。

上游口径的 3 条差异（登记，不改上游文件）：D1 悬液核实=保留措辞；D2「B1 是 snRNA」已被上游复裁更正；**D3「22 叶→10 粗类」在盘上不存在**（DEV-RET-v1 = 61 叶 / 8 粗类，DEV-EYE-v1 = 33 叶 / 19 粗类；22 叶属角膜 CN-v4）→ 按盘上实录写叶数，约束本体不变。详见 `b1_boundary_protocol.md` §6。

---

## 1. 读数表（逐闸：定义 / 实测 / 阈值 / 判）

**表体**：`tables/B1_DOMAIN_GATE_READINGS.tsv`（机读：`tables/B1_DOMAIN_GATE.json`）

| 臂 | 项 | 定义 | 实测 | 阈值 | 判 |
|---|---|---|---|---|---|
| DEV-RET-v1（PRIMARY） | gate_applicable | 有表达矩阵可算逐基因检出率 | APPLICABLE（402,993×35,458） | — | APPLICABLE |
| 同上 | 基因空间对齐 | B1 `var_names`=Ensembl，参考=`feature_name` 型符号名；按共用基因更多者选一 | feature_name 35,443 / gene_symbols 23,199 → 取 **feature_name**（重复名折叠 7 个，取 max） | 共用基因 ≥100 | shared_genes = **35,443** |
| 同上 | **C1** | 共用基因上基因检出率 Spearman | **0.960080** | ≥ 0.90 | **PASS** |
| 同上 | **C2** | \|ribo_ref − ribo_query\|（核糖体基因 `^RP[LS]\d`/`^RPLP\d`/`^RPSA$`，各 ≥10） | **0.448842**（ref 0.583582 / q 0.134739；n_ref 109 / n_q 109） | ≤ 0.25 | **FAIL** |
| 同上 | C3 | 参考侧核糖体检出中位（只记录） | 0.583582 | ≥ 0.60 | BELOW（仅记录） |
| 同上 | gate_state | C1 ∧ C2 | — | — | **OUT_OF_DOMAIN** |
| DEV-EYE-v1（SECONDARY） | 基因空间对齐 | 同上 | feature_name 16,947 / gene_symbols 17,582 → 取 **gene_symbols**（折叠 0 个） | ≥100 | shared_genes = **17,582** |
| 同上 | **C1** | 同上 | **0.753141** | ≥ 0.90 | **FAIL** |
| 同上 | **C2** | 同上 | **0.824948**（ref 0.961819 / q 0.136871；n_ref 99 / n_q 103） | ≤ 0.25 | **FAIL** |
| 同上 | C3 | 参考侧核糖体检出中位（只记录） | 0.961819 | ≥ 0.60 | PASS（仅记录） |
| 同上 | gate_state | C1 ∧ C2 | — | — | **OUT_OF_DOMAIN** |

**敏感性（只披露，不作判决）**
- **对齐列敏感性**（`tables/B1_GATE_ALIGNMENT_SENSITIVITY.json`）：DEV-RET-v1 臂换成 `gene_symbols` 对齐（共用 23,199）→ C1 = 0.960446、C2 = 0.446711 ⇒ 仍 `OUT_OF_DOMAIN`。**结论不依赖对齐列选择**。
- **QC 近似子集**（n_genes ≥ 200 且 MT% ≤ 20，冻结 pipeline 默认门槛）：keep **402,993 / 402,993**（空操作，上游已过滤）⇒ 读数与主一致（C1 0.960080 / C2 0.448842）。
- **检出层等价**：`X`（归一化 float64）与 `raw/X`（计数 float32）两遍检出率 **max|Δ| = 0**（显式零 0/0）。原脚本读 `a.X`，故主读数取 X，结论不受层选择影响。

**ST-B1 停止规则**（`tables/B1_STOP_RULES_CHECK.tsv`）

| # | 实测 | 判 |
|---|---|---|
| ST-B1-1 | n_obs = 402,993（dev 0.0000%） | NOT_TRIGGERED |
| ST-B1-2 | 闸分块算完全卷（Stage A 本卡未跑） | NOT_TRIGGERED |
| ST-B1-3 | B1 下载目录 h5ad 件数 = 1 | NOT_TRIGGERED |

---

## 2. 六条硬约束（若未来任何一步要进准确率表，逐条必守）

| # | 约束 | 盘上实测（本卡现算） | 状态 |
|---|---|---|---|
| H1 | 统计单位 = **30 供者**；36 样本嵌套在 30 供者内；不按核/样本独立；区间必须供者级 | donor 30 / sample 36；跨 >1 供者的样本 0；6 供者各 2 样本；每供者核 1,199–48,204（中位 11,990） | ✅ 已写进协议 |
| H2 | **只用 `author_cell_type` 10 粗类**；43 匿名簇不得作评价终点（仅失效/拒判分析） | 10 类实测计数（RGC 173,346 … Lens 286）；`cluster` 43 | ✅ |
| H3 | 叶→粗类映射**运行前冻结且可查**；不可映射叶标 `UNMAPPABLE`；宽口径只作敏感性 | 叶→CL 件已冻结：DEV-RET-v1 **61 叶**、DEV-EYE-v1 **33 叶** | ✅（叶数按盘上实录；见 D3） |
| H4 | 输入层：`raw/X` = 整数 counts（float32），`X` = 归一化（≈log1p(CP10k)）——不得当 counts | 实测 dtype/显式零/两遍检出等价 | ✅ |
| H5 | 必须披露：无 QC 列 ／ 无预处理记录 ／ exon-intron 计数定义 `unknown` | obs 23 列无 QC 列；`uns` 无 preprocessing/method 键 | ✅ |
| H6 | 低支撑类单列 + 剔除/保留双敏感性 | `Lens` 286 核 / 11 供者 / ≥10 核 3 供者 / ≥100 核 1 供者 | ✅ |

---

## 3. 披露清单（boundary 报告与论文段必带，共 10 条）

1. 测序化学**同族**（10x 3′ v3 / EFO:0009922），跨化学/跨端**不成立**。
2. 输入实体 = `nucleus`（402,993/402,993）；相对主表 3′ **细胞**臂成立，相对 `RET-v1 × GSE226108` 同核族臂不成立。
3. 发育期 = 胎期 9–15 pcw（+ Carnegie 18–22，12 个标签）⇒ 与成人 3′ 视网膜臂**不同域**。
4. 无 QC 列 ／ 无预处理记录 ／ `D2` 计数定义（exon/intron）= `unknown`。
   （补充实测：由 `raw/X` 复算可得 `n_genes` 250–9,911（中位 1,031）、MT% 最大 5.00% ⇒ 冻结 pipeline 的 `--min-genes 200`/`--max-pct-mt 20` 在本卷是空操作；但这是**本卡复算**的描述量，**不是**作者交付的 QC，不能替代上一条披露。）
5. 标签仅 10 粗类；43 匿名簇不入评价终点；`Lens` 低支撑（286 核）。
6. 供者 30（**不是** 36 样本、**不是** 402,993 核）；6 供者各 2 样本（N/T）。
7. `var_names` = **Ensembl**（`ENSG…`）《≠》参考树符号名；`feature_name` 与 `gene_symbols` 两列不等价（12,254 / 35,458 行不同）⇒ 任何跨卷比较必须显式基因空间对齐并登记所选列。
8. 三卷同 collection 同 30 供者（另两卷 `72d789d6` / `02c49c0f` 未下、未读、未并表）。
9. 无 DOI/PMID（未发表 HCA collection）⇒ 独立性只写「有限独立 + 披露」，不得写「完整独立外部验证」。
10. 上游文本差异 3 条（D1/D2/D3，见协议 §6）。

---

## 4. 处置（按预注册 §3.5 的 OUT_OF_DOMAIN 行）

- 如实记 `OUT_OF_DOMAIN` 并**停在此卷**；只出「域外压力测试 · 降级披露」；**不得称准确率**；**不得据此写对 KB/树的否定结论**。
- **不**换参考树（不把 DEV-EYE-v1 提成主臂）、**不**调 top-k、**不**改阈值、**不**换候选卷硬凑。
- B1 **不进主表**；即使将来判 `PASS` 也不自动进主表（需预注册修正案 + 先停车）。
- **需协调者/PI 注意**：本卡结论 = 边界研究**终止在 OUT_OF_DOMAIN**。若仍要继续消耗 B1 做「失效模式 / 拒判行为」描述性分析（不做准确率），属另一张卡的范畴（本卡未做）。

---

## 5. sha256（输入件现算 + 交付件）

输入（`tables/B1_GATE_INPUTS_SHA256.tsv`，与冻结记录逐字一致）：

| 件 | bytes | sha256 |
|---|---:|---|
| B1 主卷 h5ad | 2,472,259,098 | `2adadce0a8e8737ff4e53943be9b7cd3628a87380db8357dfa6d036000af512b` |
| DEV-RET-v1 参考 | 241,897,744 | `d9d318743d83ff20de3a9bf1388745e7edf3ee61b7f5548b93801a56fca5c83b` |
| DEV-EYE-v1 参考 | 231,686,108 | `8ab8c628ff678a27fceeadfa9060d95975934ef134142555cc7d5cdac6754a52` |
| `gate_comparability.py` | 4,167 | `d76bff1819f06bcdb3edfc7ab720289763a7faa31d83902fd0afae0702a15df6` |

交付件哈希见 `MANIFEST.sha256`（本目录；`sha256sum -c MANIFEST.sha256` 于本目录可复核）。

---

## 6. 自审（本卡自己核过的项，逐条可复算）

| # | 检查 | 结果 |
|---|---|---|
| 1 | 4 个输入件 sha256 现算 vs 冻结记录（预筛/`SHA_FROZEN_INPUTS.tsv`） | 4/4 一致 |
| 2 | `n_obs` vs 预注册 [B11-97fc8fab] 402,993 | 一致（dev 0.0000%）→ ST-B1-1 未触发 |
| 3 | 三卷并表 / 另两卷 | B1 目录 h5ad 件数 = 1；无并表 → ST-B1-3 未触发 |
| 4 | 闸未改原脚本：`gate_comparability.py` import 其 `detection()/ribo_median()/阈值常量`，sha 与冻结值一致 | 一致（本轮未改脚本） |
| 5 | 唯一增补（基因空间对齐）是否会影响结论 | 两套对齐列均 OUT_OF_DOMAIN（C1 0.960 / 0.960；C2 0.449 / 0.447） |
| 6 | 检出层 X vs raw/X 等价 | max\|Δ\| = 0 |
| 7 | QC 门槛是否改变读数 | 空操作（keep 402,993/402,993）→ 读数同主 |
| 8 | 脚本两次运行一致性（run1 / run2 日志） | 数值逐项相同（C1/C2/C3/shared 一致），rc=0；输出已去掉 `generated_at/elapsed_s` 以保证逐字节可复跑 |
| 9 | 写入足迹 | 只写 `B1_BOUNDARY/`；全盘 `find /mnt/D/EyeKB -newermt 11:40` 之外仅有兄弟卡 `KB_RULING_Q1Q3/` 产物（非本卡）。导入 gate 模块产生的瞬态 `__pycache__/gate_comparability.cpython-314.pyc` **已删**（并已在脚本里 `sys.dont_write_bytecode=True` 防再生） |
| 10 | 未写出主表准确率数字 | 本目录无任何 B1 准确率/macro-F1 数字（已把同核族臂的既有读数 0.9992 从协议中删去，只留定性披露） |
| 11 | `kb/`、树、冻结主表未触碰 | 本卡无任何写入；`kb/` 目录 mtime 仍为 2026-12-11 |
| 12 | 未下载 | 无任何网络调用（脚本只读本地盘） |

**已知局限（诚实登记）**
1. 本卡闸跑在**全量主卷矩阵**（402,993 核）上，未先做盲件构建（自聚类/簇 marker）——预注册 §3.1 写的就是「vs B1 主卷查询矩阵」，且闸只看检出谱（与聚类无关）。若未来建盲件（Stage A 的 QC 门槛），本卡已证该门槛在此卷为空操作 ⇒ 检出谱不会变。
2. 核糖体基因集合按名字正则（`^RP[LS]\d`/`^RPLP\d`/`^RPSA$`）在各命名列下略有差异（109 vs 103 个），故 C2 在两套命名下为 0.4488 / 0.4467 —— 均远超阈值，不影响结论。
3. DEV-EYE-v1 参考的 `feature_name` 与 `gene_symbols` 覆盖差异（16,947 vs 17,582）说明该参考是作者符号体系构建；已按「共用更多」规则选列并登记，未做主观挑选。

---

## 7. 产物清单与复算入口

```
b1_boundary_protocol.md                       # 协议：boundary-only 定位 + 六条硬约束 + 命名口径 + 差异登记
BOUNDARY_PARAGRAPH_DRAFT.md                   # 论文边界段：英文一句 + 中文对照 + 展开版 + 必带数字
REPORT_KB_B1_BOUNDARY_20261224.md             # 本件
MANIFEST.sha256                               # 交付件哈希（本目录内 sha256sum -c）
tables/B1_DOMAIN_GATE_READINGS.tsv            # 逐闸读数（定义/实测/阈值/判）
tables/B1_DOMAIN_GATE.json                    # 机器可读读数（两臂 + 敏感性 + STOP 检查）
tables/B1_GATE_GENE_DETECTION_DEV_RET_v1.tsv  # 主臂逐基因检出率（gene/det_ref/det_q/det_diff，35,443 行）
tables/B1_GATE_GENE_DETECTION_DEV_EYE_v1.tsv  # 副臂逐基因检出率（17,582 行）
tables/B1_GATE_ALIGNMENT_SENSITIVITY.json     # 对齐列敏感性
tables/B1_STOP_RULES_CHECK.tsv                # ST-B1-1..3
tables/B1_GATE_INPUTS_SHA256.tsv              # 输入件 sha256
tables/B1_QC_APPROX_SUMMARY.json              # raw/X 复算的 QC 描述量（空操作证明）
scripts/01_run_domain_gate.py                 # 域适配闸（主脚本，rc=0，~110 s）
scripts/02_gate_alignment_sensitivity.py      # 对齐列敏感性
logs/01_run_domain_gate_run1.log / run2.log   # 两次运行日志（数值一致）
work/                                         # （无：本卡未建盲件/未算评分）
```
