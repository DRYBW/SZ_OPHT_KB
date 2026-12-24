# KB-M1-P1 verification report

Verifier: `scripts/90_verify.py` (independent re-read of every source file).

```
PASS  V1    MAIN_RESULT_TABLE.tsv == FIVE_CATEGORY (6 rows, five counts sum to denom, pct recomputed)
PASS  V2    main-table anchors == disk (commit 4c1782ee, core 21418c65, prereg e3934d9c, protocol 4b3e50c6, source 0254c56a)
PASS  V3    SENSITIVITY: R0 == FIVE_CATEGORY; R1/R2 recomputed from truth+labelmap (kb cluster 9/18, cell 15424/22042; baseline auxiliary consistent)
PASS  V3b   kb R1 headline: cluster 9/18 = 50.0%, cell 15424/22042 = 69.98%
PASS  V4    NUMBER_TO_SOURCE.tsv: 21 rows, every source sha matches disk and every value recomputes from its field
PASS  V5    bar length invariant (S6): bar/track == wide_pct/100 for 3 arms; printed readings == FIVE_CATEGORY
PASS  V6    vis_fill on lineage.png: rc=0, S4 PASS
--- vis_fill stdout ---
# fill / craft gate - lineage.png
  canvas      : 4251x1440 px = 180.0x61.0 mm
  margins mm  : {'top': 3.6, 'bottom': 3.09, 'left': 3.13, 'right': 3.05}
  extent      : x 0.966  y 0.890
  ink         : 69.8 %
  empty bands : h 0 tot 0.0 % widest 0.00 mm | v 0 tot 0.0 % widest 0.00 mm
  F1_margin       : PASS  widest margin 3.60 mm vs <= 5.0
  F2_balance      : PASS  margin spread 0.55 mm vs <= 2.0
  F3_empty_band   : PASS  widest empty band 0.00 mm vs <= 4.0
  F4_extent       : PASS  content extent x 0.966 / y 0.890 vs >= 0.88
  F5_ink          : PASS  ink 69.8 % vs >= 6 %
  F6_no_dead_cell : PASS  0 of 24 grid cells empty []
  A1_one_origin   : PASS  1 bar origin(s) [103.6] with sizes [3] (one origin per drawn column, 2 columns max)
  verdict     : S4 PASS
--- end vis_fill ---
PASS  V7    LINEAGE_NODES.tsv: 30 artifacts exist and every recorded sha == disk sha
```

Overall: **ALL PASS**
