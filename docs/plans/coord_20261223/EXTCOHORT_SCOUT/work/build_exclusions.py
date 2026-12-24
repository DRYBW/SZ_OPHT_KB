#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build EXCLUSIONS_20261223.tsv (screened-out records with reason + evidence)."""
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)

ROWS = [
    # ---- already used / in registry -----------------------------------
    ("D002 / 0f7d022a collection", "CELLxGENE collection 0f7d022a (9 studies: chakravarti_GSE218123, chen_cornea, chen_limbus, chen_pub_GSE153515, chen_sclera, dickman_GSE186433, lako_adult_GSE155683, li_GSE147979, shi_GSE157474)",
     "ALREADY_USED", "D002 ocular_surface baseline + CN-v2 build corpus (source of 7 studies)", "kb/baselines/ocular_surface.json; obs.study of D002_allcells_578K.h5ad"),
    ("GSE199013", "CELLxGENE collection 63d03351 / GSE199013 (van Zyl, anterior segment)", "ALREADY_USED",
     "evalset C-arm candidate (RULING_C_ARM_GSE199013_t_be247578_20260925); 4/5 cornea donors already in CN-v2 reference (leak 17.0%); CX13_central_cornea eval volume",
     "plans/evalset/RULING_C_ARM_GSE199013_t_be247578_20260925.md; cn_ref_audit/SOURCE_LABEL_SCAN.tsv"),
    ("GSE153515", "GSE153515 (chen_pub_GSE153515)", "ALREADY_USED", "CN-v2 reference corpus (chen_pub_GSE153515: 10,550 cells in D002); registered_union/toolbench", "CN_REF_V2_PER_LEAF.tsv; registered_union.txt"),
    ("GSE186433", "GSE186433 (dickman)", "ALREADY_USED", "D002 constituent (dickman_GSE186433 12,304 cells); EVALSET_FREEZE note (local counts only, no annotation)", "obs.study of D002; EVALSET_FREEZE_20260924.md"),
    ("GSE146276", "GSE146276 (corneal epithelial cells human/mouse/macaque)", "ALREADY_USED", "in registered_union + registered_toolbench", "registered_union.txt"),
    ("GSE299152", "GSE299152 (adult ocular surface glycocalyx; PMID 41245088)", "ALREADY_USED",
     "consumed by A4 external evaluation (pre-registered 2026-12-21/22; 3 donors; 22,042 cells)", "plans/coord_20261221/p0_4_prereg_20261221/INDEPENDENCE_REGISTRY_A4_filled.tsv"),
    # ---- spatial (not 10x 3' sc/snRNA input mode) ---------------------
    ("GSE262250", "limbus spatial transcriptomics (2 donors 51y/61y; PMID 40131296)", "REJECT_MODALITY",
     "spatial only (10x Visium-class); not a dissociated 10x 3' sc/snRNA study", "work/series_matrix/GSE262250.txt.gz"),
    ("GSE285060", "keratoconus cornea spatial + sc (PMID 39837422)", "REJECT_MODALITY_DISEASE",
     "spatial (filtered_feature_bc_matrix h5 = Visium-like); keratoconus disease", "work/series_matrix/GSE285060.txt.gz"),
    ("GSE303036", "keratoconus cornea spatial (13 samples)", "REJECT_MODALITY_DISEASE", "spatial; keratoconus", "work/series_matrix/GSE303036.txt.gz"),
    # ---- in vitro / organoid / iPSC / cultured ------------------------
    ("GSE249150", "RORA 3D epigenomics (limbal stem cells, primary in vitro)", "REJECT_IN_VITRO", "primary cultured LSCs + overexpression; not tissue", "work/series_matrix/GSE249150.txt.gz"),
    ("GSE248926", "RORA atlas RNA-seq (primary limbal stem cells)", "REJECT_IN_VITRO", "primary cultured LSCs", "work/series_matrix/GSE248926.txt.gz"),
    ("GSE248495/GSE248496/GSE248497", "hPSC-derived corneal limbal stem cells", "REJECT_IN_VITRO", "hPSC-derived", "GEO titles"),
    ("GSE240458", "corneal organoids (iPSC-derived C120)", "REJECT_IN_VITRO", "organoids", "work/series_matrix/GSE240458.txt.gz"),
    ("GSE227942", "primary cultured human corneal endothelial cells", "REJECT_IN_VITRO", "cultured", "GEO title"),
    ("GSE206923", "multi-omics corneal epithelial fate determination", "REJECT_IN_VITRO", "in vitro epithelial/ATAC multi-omics", "GEO title"),
    ("GSE348818", "ocular surface ectoderm from hESC", "REJECT_IN_VITRO", "hESC in vitro", "GEO title"),
    ("E-MTAB-13992", "iPSC-derived ocular surface epithelial cell sheets", "REJECT_IN_VITRO", "iPSC", "BioStudies"),
    # ---- age / species / bulk -----------------------------------------
    ("GSE230439", "infant cornea (100-day-old) limbal stem cells + immune", "REJECT_NOT_ADULT", "age=100-day-old", "work/series_matrix/GSE230439.txt.gz"),
    ("GSE197745", "diabetic NHP corneal epithelium scRNA", "REJECT_NOT_HUMAN", "non-human primate", "GEO title"),
    ("4ea9a90e (CXG)", "Zebrafish Atlas datasets with anterior segment tissue", "REJECT_NOT_HUMAN", "zebrafish", "cxg_ocularsurface_datasets_20261223.tsv"),
    ("GSE256242", "corneal endothelium ICE syndrome bulk RNA-seq", "REJECT_BULK_DISEASE", "bulk (ReadCount txt); disease", "work/series_matrix/GSE256242.txt.gz"),
    ("E-MTAB-1498", "Limbal Niche (LCM bulk, 1 eye, 4 compartments)", "REJECT_BULK", "bulk, n=1 eye", "BioStudies API"),
    ("HRA009568", "keratoconus cornea bulk (20 donors)", "REJECT_BULK_DISEASE", "bulk; disease", "12-16 round2 GSA-Human scan"),
    ("HRA013173", "inflamed cornea regeneration scRNA+ChIP", "REJECT_DISEASE_MODEL", "disease model", "12-16 round2 GSA-Human scan"),
    ("HRA005797", "corneal epithelium RORA differentiation atlas", "REJECT_SINGLE_LINEAGE", "single lineage, no paper", "12-16 round2 GSA-Human scan"),
    ("HRA000781", "human corneal endothelium scRNA", "REJECT_SINGLE_LAYER", "endothelium only", "12-16 round2 GSA-Human scan"),
    ("HRA000783", "human corneal endothelium (diabetic) scRNA", "REJECT_SINGLE_LAYER_DISEASE", "endothelium only; disease", "12-16 round2 GSA-Human scan"),
    ("HRA007655", "corneal epithelium long-term contact lens scRNA", "REJECT_SINGLE_LAYER_PERTURBATION", "epithelium only; perturbation", "12-16 round2 GSA-Human scan"),
    ("HRA000728", "central cornea KC + healthy controls", "REJECT_DISEASE_DOMINANT", "keratoconus dominant; 4 healthy control samples", "12-16 round2 GSA-Human scan"),
    ("PPR1258776", "limbus + central cornea epithelium CITE-seq + Visium HD (preprint)", "REJECT_PREPRINT_EPITHELIUM_ONLY", "epithelium only; 3 donors; preprint", "12-16 round2 GSA-Human scan"),
    ("HRA010793/HRA020828/HRA005329/HRA005328/HRA005002/HRA005003", "ocular surface microbiota / metagenome studies", "REJECT_NOT_SC", "microbiota, not single-cell human tissue", "NGDC HRA search 2026-12-23"),
]

HEAD = ["accession", "description", "exclusion_class", "reason", "evidence_pointer"]

with open(os.path.join(OUT, "EXCLUSIONS_20261223.tsv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, delimiter="\t")
    w.writerow(HEAD)
    w.writerows(ROWS)
print("exclusions", len(ROWS))
