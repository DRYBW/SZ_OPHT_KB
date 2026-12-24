#!/usr/bin/env python3
"""KB-PARA-RETEST step 20: mechanical consistency check of the report's headline numbers against the
JSON/TSV artifacts, plus counts of rows/files. Exits non-zero if any check fails."""
import csv
import json
from pathlib import Path

OUT = Path("/mnt/D/EyeKB/plans/coord_20261223/PARA_RETEST")
R = (OUT / "REPORT_KB_PARA_RETEST_20261223.md").read_text(encoding="utf-8")
D = json.load(open(OUT / "part2_dpanel/DPANEL_METRICS.json"))
H = json.load(open(OUT / "part3_hpanel/HPANEL_METRICS.json"))
C = json.load(open(OUT / "part1_ceiling/CEILING_SUMMARY.json"))
S = json.load(open(OUT / "part1_ceiling_supp/CEILING_SUPP_SUMMARY.json"))
CAL = json.load(open(OUT / "part3_hpanel/CALIBRATION_PACK/CALIBRATION_PACK_SUMMARY.json"))
P2 = json.load(open(OUT / "part2_dpanel/P2_GENE_ARM_D_PANEL_SUMMARY.json"))

checks = []


def chk(name, cond, detail=""):
    checks.append((name, bool(cond), detail))


def pct(x):
    return f"{x*100:.1f}%"


n = H["new"]; o = H["old"]
chk("H new text 100/100", n["text_return_rate"]["numerator"] == 100 and n["text_return_rate"]["denominator"] == 100,
    "report has 100/100 = 100%")
chk("H old text 51/100", o["text_return_rate"]["numerator"] == 51 and o["text_return_rate"]["denominator"] == 100)
chk("H new e2e direct 0/100", n["end_to_end_direct_support_rate"]["numerator"] == 0 and
    n["end_to_end_direct_support_rate"]["denominator"] == 100)
chk("H old e2e direct 0/100", o["end_to_end_direct_support_rate"]["numerator"] == 0)
chk("H new CP upper 3.62%", abs(n["end_to_end_direct_support_rate"]["cp_two_sided_95"][1]-0.036217)<1e-6 and "3.62%" in R)
chk("H old text CP 40.8-61.1", "0.408036" in str(o["text_return_rate"]["cp_two_sided_95"]))
chk("H paired p=1.0", H["paired_direct_mcnemar_exact_p"] == 1.0)
chk("H new verdicts", n["verdict_distribution"] == {"Direct": 0, "Partial": 3, "Context only": 58,
                                                     "Contradictory": 0, "Unverifiable": 39})
chk("H old verdicts", o["verdict_distribution"] == {"Direct": 0, "Partial": 2, "Context only": 28,
                                                     "Contradictory": 0, "Unverifiable": 70})
chk("H new loc 100/100, raw 88", n["locatability_rate_given_text"]["unweighted"] == 1.0 and
    n["locatability_detail_raw_vs_norm"]["raw_hit"] == 88)
chk("H new adjud 41", n["agreement"]["adjudicated"] == 41 and o["agreement"]["adjudicated"] == 19)
chk("H same snippet 21", H["snippet_identity"]["same_snippet_units"] == 21)
chk("H pool 1338", H["sampling"]["pool_units"] == 1338 and H["sampling"]["n_strata"] == 28)
chk("D found 100, empty 0, v1 empty 23.91%", D["mechanical"]["n_new_found"] == 100 and
    D["mechanical"]["n_new_empty_paragraph"] == 0 and abs(D["mechanical"]["v1_empty_rate_among_citation"] - 0.2391) < 1e-4)
chk("D new verdicts", D["verdict_distribution_new"] == {"Unverifiable": 52, "Context only": 45, "Partial": 3})
chk("D v1 verdicts", D["verdict_distribution_v1"] == {"Unverifiable": 74, "Context only": 21, "Partial": 5})
chk("D n_changed 37", D["unit_level_change_v1_to_new"]["n_changed_verdict"] == 37)
chk("D loc 100/100 raw 87", D["locatability_rate_given_text"]["unweighted"] == 1.0 and
    D["locatability_rate_given_text"]["detail_raw_vs_norm"]["raw_hit"] == 87)
chk("C ceiling 1/25", C["ceiling_estimate_direct_exists"]["numerator"] == 1 and
    C["ceiling_estimate_direct_exists"]["denominator"] == 25)
chk("C bottleneck B1a 1", C["bottleneck_distribution"].get("B1a_source_has_direct_but_not_detected") == 1)
chk("S combined 1/70", S["combined70"]["ceiling_estimate_direct_exists"]["numerator"] == 1 and
    S["combined70"]["ceiling_estimate_direct_exists"]["denominator"] == 70)
chk("CAL 1/15/10", CAL == {"A": 1, "B": 15, "C": 10, "total": 26})
chk("P2 default 5/89 -> gene 14/89", P2["default_arm_v1_frozen"]["claims_with_any_mention"] == 5 and
    P2["gene_arm_new"]["claims_with_any_mention"] == 14)

# textual spot checks in the report
for sub in ["1/25 = 4.0%", "1/70 = 1.4%", "0/100 = 0%", "51/100 = 51.0%", "100/100 = 100%",
            "22/92 = 23.9%", "5/89", "14/89", "McNemar 精确双侧 p = 1.0", "26 条"]:
    chk("report contains %r" % sub, sub in R)

bad = [c for c in checks if not c[1]]
for name, ok, detail in checks:
    print(("PASS " if ok else "FAIL ") + name + (" | " + detail if detail else ""))
print("checks:", len(checks), "failed:", len(bad))
raise SystemExit(1 if bad else 0)
