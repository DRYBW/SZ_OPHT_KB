# KB-K1-ABLATION（卡 t_9e84cab0 / R9）

口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

**这是什么**：把外审（`OUT_REVIEW_FIX_A4_20261222.md` §1.2）指出的两项独立改动——K1a（在位者按库声明组织作用域过滤）
与 K1b（弱在位者不设 margin 门槛，实际 3→2）——做成 **2×2 消融**（K0 现状 / K1a / K1b / K1ab），在
**A4（GSE299152，18 簇）** 与 **28 卷回归集（721 簇）** 上做**配对影子重放**。独立实验分支：不改默认、不改
`/mnt/D/EyeKB` 任何冻结件、不 commit 到 main、不新增 marker、不改聚类/对齐/平票。

**先读**：`REPORT_K1_ABLATION_20261222.md`（结论与全部读数）→ `REPORT_K1_ABLATION_20261222.md` §6 的正确上限表 →
`NEXT_EXTERNAL_VALIDATION_PLAN_GSE199013_Pt14.md`（下一份外部验证计划）。

## 目录

- `scripts/`：00 公共（四版本守卫重放）→ 01 A4 2×2（含 K0 身份门断言）→ 02 28 卷回归 → 03 辅助表 → 04 矩阵 → 05 run_meta+manifest
- `tables/`：T01–T16（见报告 §9 清单）
- `work/`：`a4_2x2_summary.json`、`corpus28_2x2_summary.json`、`aux_summary.json`、`run_meta.json`
- `logs/`：01/02 运行日志
- `MANIFEST.sha256`：本目录全部文件（不含自身）逐件 sha256

## 复算

```
cd scripts
for f in 01_a4_k1_2x2.py 02_corpus28_k1_2x2.py 03_aux_tables.py 04_matrices.py 05_run_meta.py; do
  /usr/bin/python3 $f
done
```

只读、幂等；`01` 内含 K0 身份门（18/18 与冻结 A4 响应逐项相同，不符即 abort）。总耗时约 40 s。
校验：`cd .. && sha256sum -c MANIFEST.sha256`
