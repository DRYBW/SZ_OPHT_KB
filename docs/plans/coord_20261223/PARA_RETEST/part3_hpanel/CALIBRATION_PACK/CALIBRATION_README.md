# PI 人类专家校准包（KB-PARA-RETEST）

本包是给 PI/领域专家做**独立盲审校准**用的（REVIEWER_LLM §4.3 第三点）：模型间一致性不等于判据有效性。
请**只看每条给的段落文本**判断，不要查外部知识；拿不准就写 Unverifiable。

## 判据（与 v1.0 冻结 rubric 逐字一致）

Q1 verdict（5 级，恰选 1 个）：
- **Direct**：段落直接支持该主张（该基因被点名为该细胞类型的 marker / characteristic / 表达特征，
  且所述组织、阶段上下文一致）。
- **Partial**：段落支持主张的一部分，但组织、阶段、特异性或细胞类型层级不完全匹配。
- **Context only**：段落主题相关，但不支持这条具体主张。
- **Contradictory**：段落与所声称的关系相反。
- **Unverifiable**：从该段落无法核实该主张（或来源无法定位）。

Q2 scope（4 择 1）：
- **expression_only**：该细胞类型（被报道）表达该基因；不涉及能否区分它。
- **specific_discrimination**：该基因能区分/标识该细胞类型（特异性、富集、独占或定义性 marker）。
- **none**：无支持。
- **not_applicable**：Q1 = Context only / Contradictory / Unverifiable。

## 怎么填
`vote_sheet.tsv` 每行一条：在 `verdict_vote` 填 Direct|Partial|Context only|Contradictory|Unverifiable；
`scope_vote` 填 expression_only|specific_discrimination|none|not_applicable；`reason_vote` 一句话（≤30 词）。
**不要看 `notes` 列以外的提示**（`notes` 列只给该条的所属分区，如 A 阳性 / B 边界 / C 随机盲审）。
