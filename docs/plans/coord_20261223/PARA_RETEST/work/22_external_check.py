#!/usr/bin/env python3
"""One-shot external consistency check of REPORT_KB_PARA_RETEST_20261223.md against the BRIEF and
REVIEWER_LLM §4.2-4.5 (gpt-6.1-sol). Advisory only; output saved, no automatic edits."""
import sys, json, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import reviewlib as RL

OUT = Path("/mnt/D/EyeKB/plans/coord_20261223/PARA_RETEST")
brief = open("/mnt/D/EyeKB/plans/coord_20261223/BRIEF_KB_PARA_RETEST_20261223.md", encoding="utf-8").read()
rep = open(OUT / "REPORT_KB_PARA_RETEST_20261223.md", encoding="utf-8").read()
aux = open("/mnt/D/EyeKB/plans/coord_20261223/REVIEWER_LLM/OUT_CNV4_RULING_20261223.md", encoding="utf-8").read()
sec = aux[aux.find("# T4．"):aux.find("# T5．")]
prompt = f"""你是独立复核者。下面是一份执行报告、对应任务 BRIEF、以及上游 REVIEWER_LLM 裁决 §4.2–4.5 原文。
只基于这些文本，列「必须修的问题」：①三项是否都做了（缺项/半成品）②报告里的数字是否自相矛盾或与 BRIEF 要求的口径冲突
③是否出现 REVIEWER_LLM §4.5「目前不能写」的表述 ④区间/分母/权重口径是否照 §4.4 写清。
不要复述报告，只列问题（每条一行，≤15 条）；没有问题就写 NONE。不要建议新分析。

==== BRIEF ====
{brief}

==== REVIEWER_LLM §4.2–4.5 ====
{sec}

==== REPORT ====
{rep}
"""
t0 = time.time()
try:
    out = RL.chat(RL.ADJ_PROVIDER, "gpt-6.1-sol", [{"role": "user", "content": prompt}],
                  temperature=0.0, max_tokens=2000, timeout=900)
except Exception as e:
    out = f"ERROR {type(e).__name__}: {e}"
(OUT / "work/EXTERNAL_CHECK_sol.md").write_text(
    f"# one-shot external consistency check (gpt-6.1-sol, advisory)\n\n{out}\n", encoding="utf-8")
print(out[:4000]); print("elapsed", round(time.time() - t0, 1))
