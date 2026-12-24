口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# R13 【KB-EVALMAP-LAND】评测映射件落地 —— 索引 + 引数溯源

卡：`t_b140830b`（assignee AGENT_ROLE）｜2026-12-22｜PI 批准原话「其他的都可以」
交付目录：`/mnt/D/EyeKB/plans/coord_20261222/evalmap_land/`
上游设计：`../cl_eval_mapping/02_EVAL_MAPPING_SPEC_v0.1.md`（列 + 评分规则）、`03_ADJUDICATION_PLAN_v0.1.md`（审定方案）、
`04_CANDIDATE_UNIVERSE_WORKLIST.tsv`（91 行盲评底册）、`06_WORDING_AND_BOUNDARY.md`（措辞）

## 一句话结论

盲评 91 候选 + 10 真值行（两名独立审定者，一致率 88/91 = 96.70%，κ 0.8607 描述性；3 行分歧经匿名 R3 裁定，0 unresolved）
→ 落地 `markers_cl_eval_mapping_v1.0.tsv`（7 必填列 + 8 审计列，ontology_version 固定为当前 `cl-base.obo` 版本）
→ 用它在 A4 上算 post-hoc 单列（KB 簇级 38.89%→50.00%，基线 27.78%→55.56%，树臂不变；冻结主表未改一字）。
性质 = **评测体系修订**，不是 KB 能力提高，不是 errata。

## 文件清单

| 文件 | 内容 |
|---|---|
| `REPORT_EVALMAP_LAND_20261222.md` | 主报告（审定执行、映射件、A4 post-hoc 读数、措辞边界、限制段、38 条验收） |
| `markers_cl_eval_mapping_v1.0.tsv` | **EVAL_MAPPING_v1.0**（91 行；7 必填列 + 8 审计列） |
| `markers_cl_eval_mapping_v1.0.meta.json` | 版本清单 meta（sha256、票型分布、一致率/κ、盲评包哈希、冻结源 sha、`supersedes: none`） |
| `eval_truth_map_A4_v1.0.tsv` | 真值侧同规则配套件（10 行；与冻结 `LABEL_MAP_A4_v1.tsv` 逐值相同，未改真值映射） |
| `adjudication_log.tsv` | 3 条分歧裁定记录（匿名 option A/B、R3 决定与证据、记录号、日期） |
| `05_A4_POSTHOC_EVALMAP_V1_READINGS.tsv` | A4 post-hoc 单列读数（4 臂 × 2 权重 × 2 reading = 16 行） |
| `06_GUARD_HOP_CHECK_V1.tsv` | 4 个 subsumed 对的 `is_a` 跳数 / 根级阻断名单 / 守卫 PASS |
| `07_EVALMAP_TOUCHED_LABELS.tsv` | 7 行「评测映射 ≠ 生产映射」清单 |
| `PRECHECK.sha256` / `POSTCHECK.sha256` | 31 个冻结/R11 输入开工与收尾 sha（逐行相同 = 冻结件零改写） |
| `blind_pack/` | 盲评包（底册/真值标签/对齐记录/规则摘录/schema/CL 索引/模板）+ `votes/` 两名审定者原票与 attestation + 包 manifest |
| `r3_pack/` | 匿名裁定包（请求表、R3 决定、attestation）+ 包 manifest |
| `checks/` | `blind_pack_hash.txt`、`r3_pack_hash.txt`、`tally_stats.json`、`mapping_build.json`、`rescore_v1.json`、`VALIDATION_REPORT.txt` |
| `scripts/01..06_*.py` | 复算脚本（只读输入、幂等；说明见主报告 §8） |
| `MANIFEST.sha256` | 本目录全量产物 sha256（最后生成；**排除自身**与 `checks/VALIDATION_REPORT.txt`、`checks/POSTCHECK.sha256` 这两个运行期重写件） |

## 复算入口

```bash
cd /mnt/D/EyeKB/plans/coord_20261222/evalmap_land
/usr/bin/python3 scripts/03_tally.py          # 机械对票（断言 + 一致率/κ + 匿名分歧包）
/usr/bin/python3 scripts/03b_build_r3_pack.py # 匿名 R3 包
/usr/bin/python3 scripts/04_build_mapping.py  # EVAL_MAPPING_v1.0 + truth map + meta + adjudication_log
/usr/bin/python3 scripts/05_rescore_a4.py     # A4 post-hoc 读数（先自证：冻结复算 == 盘上冻结读数）
/usr/bin/python3 scripts/06_checks.py         # 38 条验收断言 + POSTCHECK.sha256
sha256sum -c MANIFEST.sha256                  # cwd 必须在本目录
```

`scripts/02_build_blind_pack.py` 会重建盲评包并重算包哈希 —— **只在需要重新走一次盲评时跑**（会要求先备份已有票表）。

## 关键数字溯源（速查）

| 数字 | 脚本 | 源 |
|---|---|---|
| 一致率 88/91 = 0.9670；κ 0.8607；分歧 3 | `03_tally.py` | `blind_pack/votes/*.tsv` |
| 7 行 `resolved_by_review`；79 `same_as_production`；5 `no_acceptable_cl_mapping` | `04_build_mapping.py` | 票表 + `04_CANDIDATE_UNIVERSE_WORKLIST.tsv` |
| PV 非空 86 / 空 5；真值 8 / 2 | `04_build_mapping.py` | 同上 |
| KB 9/18 50.00%、15,424 69.98%；基线 10/18 55.56%、17,070 77.44% | `05_rescore_a4.py` | `PER_CLUSTER.tsv`、`truth_per_cell.tsv`、`cell_cluster.tsv`、`LABEL_MAP_A4_v1.tsv`、`markers_cl_eval_mapping_v1.0.tsv`、`cl-base.obo` |
| 守卫 0 影响、4 对全 2 跳 | `05_rescore_a4.py` | `cl-base.obo` `is_a:` → `06_GUARD_HOP_CHECK_V1.tsv` |
| 38/38 PASS；冻结零改写 | `06_checks.py` | `checks/VALIDATION_REPORT.txt`、`PRECHECK/POSTCHECK.sha256` |
