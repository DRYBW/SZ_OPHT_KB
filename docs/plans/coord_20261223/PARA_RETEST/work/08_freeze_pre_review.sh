#!/bin/bash
# Freeze pre-review hashes: protocol + prompts + scripts + selection tables (before any review cell).
cd /mnt/D/EyeKB/plans/coord_20261223/PARA_RETEST || exit 1
{
  echo "# KB-PARA-RETEST FREEZE_PRE_REVIEW — hashes taken before any review LLM call ($(date -Is))"
  sha256sum PROTOCOL_PARA_RETEST_v1.0.md PROMPT_CEILING_v1.0.txt PROMPT_CEILING_ADJUDICATE_v1.0.txt \
    /mnt/D/EyeKB/plans/coord_20261221/PARA_EVIDENCE_AUDIT_M1_20261221/PROMPT_REVIEW_v1.0.txt \
    /mnt/D/EyeKB/plans/coord_20261221/PARA_EVIDENCE_AUDIT_M1_20261221/PROMPT_ADJUDICATE_v1.0.txt \
    work/00_freeze_old_repro.py work/01_frame_v2.py work/02_hpanel_sample.py work/03_ceiling_prep.py \
    work/04_dpanel_build.py work/04b_dpanel_items.py work/05_hpanel_paired_build.py work/06_review_main.py work/07_review_ceiling.py \
    work/old_core_dump.py work/reviewlib.py work/08_freeze_pre_review.sh \
    part1_ceiling/diag_subset_25.tsv part1_ceiling/ceiling_candidates.json \
    part2_dpanel/dpanel_units_new.tsv part2_dpanel/review_items_d.jsonl part2_dpanel/id_map_d.json \
    part3_hpanel/frame_claims_v2.tsv part3_hpanel/units_frame_v2.tsv \
    part3_hpanel/sample_100_units_h.tsv part3_hpanel/sample_100_allocation_h.json \
    part3_hpanel/paired_units.tsv part3_hpanel/review_items_h.jsonl part3_hpanel/id_map_h.json
} > FREEZE_PRE_REVIEW.sha256
wc -l FREEZE_PRE_REVIEW.sha256
