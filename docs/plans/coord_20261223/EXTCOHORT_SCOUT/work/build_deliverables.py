#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build deliverables for card t_bdb32149 (KB-EXTCOHORT-SCOUT, 2026-12-23).

Inputs (all read-only snapshots written this card, work/):
  cxg_datasets_20261223.json            CELLxGENE curation/v1/datasets snapshot (sha d7e5226d...)
  cxg_ocularsurface_datasets_20261223.tsv
  geo_os_ids_20261223.json              GEO esearch id lists (3 queries)
  geo_os_esummary_20261223.json         GEO esummary (476 series)
  geo_os_screen_20261223.tsv            flattened + USED/NEW
  geo_os_new_shortlist_20261223.tsv     NEW human ocular-surface single-cell shortlist (27)
  sra_os_studies_20261223.json          SRA study list (87 studies from 1000 runs)
  series_matrix/*.txt.gz                GEO series-matrix metadata fetched for candidates
  pool_donors_20261223.json             cn_ref_v2 45 + cn_ref_v3 22 + baseline 341 donor name pools

Outputs (parent dir):
  EXTCOHORT_CANDIDATES_20261223.tsv     candidate table (23 cols, 13 rows)
  INDEPENDENCE_EXTCOHORT_20261223.tsv   seven-dim + hidden circularity (same cols as A4)
  SCREEN_SUMMARY_20261223.json          channel counts
"""
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)

CAND_COLS = [
    "cand_id", "source_db", "accession", "secondary_accession", "paper_pmid", "paper_doi",
    "species", "tissue", "stage", "modality", "capture_tech", "author_percell_labels",
    "n_donors", "n_cells", "eyekb_used", "in_build_corpus_or_markerlib",
    "knowledge_exposure_litdb", "size_label", "c1c2_prelim", "verdict", "qualifies",
    "notes", "evidence_pointer",
]

IND_COLS = [
    "cand_id", "accession", "query_study",
    "dim1_study_independence_status", "dim1_study_independence_evidence",
    "dim2_donor_independence_status", "dim2_donor_independence_evidence",
    "dim3_truth_independence_status", "dim3_truth_independence_evidence",
    "dim4_knowledge_exposure_status", "dim4_knowledge_exposure_evidence",
    "dim5_technical_comparability_status", "dim5_technical_comparability_evidence",
    "dim6_label_comparability_status", "dim6_label_comparability_evidence",
    "dim7_version_independence_status", "dim7_version_independence_evidence",
    "dim8_hidden_circularity_paper_in_marker_lib_or_prior_status",
    "dim8_hidden_circularity_paper_in_marker_lib_or_prior_evidence",
    "full_production_eval_allowed", "origin_exclusion_sensitivity_required",
    "overall_independence_class", "status_rule", "pending_checks_postdownload",
    "filled_by", "filled_at", "source_prereg",
]

FILLED_BY = "AGENT_ROLE (card t_bdb32149, 2026-12-23)"
FILLED_AT = "2026-12-23"
STATUS_RULE = ("INDEPENDENT / EXPOSED / UNKNOWN / NA / TBD（同 "
               "INDEPENDENCE_REGISTRY_A4_filled.tsv 用语）；任一维度 TBD/UNKNOWN/EXPOSED ⇒ "
               "不得写「完整独立外部验证」，照实写「有限独立 + 披露」")
SOURCE_PREREG = ("plans/coord_20261223/BRIEF_KB_EXTCOHORT_SCOUT_20261223.md + "
                 "plans/coord_20261221/p0_4_prereg_20261221/INDEPENDENCE_REGISTRY_A4_filled.tsv（列沿用）")

# ---------------------------------------------------------------- candidates
CANDS = [
    dict(
        cand_id="C01", source_db="GEO", accession="GSE326016", secondary_accession="PRJNA1442837",
        paper_pmid="42880494", paper_doi="10.1016/j.jtos.2026.10.003", species="Homo sapiens",
        tissue="corneal limbus (corneolimbal epithelium)",
        stage="adult (6 age-matched donors; ages not stated in GEO)",
        modality="scRNA (whole cell)",
        capture_tech="10x-style Cell Ranger triplet (barcodes/features/matrix); NovaSeq 6000; kit not stated",
        author_percell_labels="NO public file (GEO suppl = per-sample matrices only; paper reports 13 clusters, SI subscription-only)",
        n_donors="6 (3 DM + 3 non-DM; per-sample donor codes DM19_56, DM20_01, DM20_20, N19_02, N19_52, N19_55)",
        n_cells="not reported (GEO; matrix not downloaded)",
        eyekb_used="NO", in_build_corpus_or_markerlib="NO", knowledge_exposure_litdb="NO (PMID 42880494 not in v3.1_2026-12)",
        size_label="404 MB (GSE326016_RAW.tar)",
        c1c2_prelim="not computed (no download)",
        verdict="INSUFFICIENT_NO_PUBLIC_LABELS: adult limbus scRNA with 6 donor-coded libraries, but NO author per-cell label file in public metadata; age not reported; 3 DM (disease) + 3 non-DM arms",
        qualifies="NO",
        notes="new (2026-10-22 GEO; PMID 42880494 Ocul Surf 2026). Paper: 6 age-matched donors (3N/3DM), 13 clusters. If author annotation table were obtained (private request), could become a candidate subject to age verification + disease-arm handling.",
        evidence_pointer="work/geo_os_esummary_20261223.json; work/series_matrix/GSE326016.txt.gz; GEO suppl filelist (18 files, no label file); PubMed 42880494 abstract",
    ),
    dict(
        cand_id="C02", source_db="GEO", accession="GSE242382", secondary_accession="PRJNA1013334",
        paper_pmid="38215738", paper_doi="10.1016/j.stem.2023.12.008", species="Homo sapiens",
        tissue="conjunctiva (4 pooled healthy bulbar conjunctiva biopsies) + conjunctiva organoids / ALI cultures",
        stage="healthy donors; age not stated in GEO",
        modality="scRNA", capture_tech="10x-style Cell Ranger triplet; NovaSeq 6000",
        author_percell_labels="YES for tissue sample (LX237_clusters.tsv.gz author clusters); organoid/ALI libraries listed without per-cell label file",
        n_donors="pooled 4 (tissue library); organoids from donor 4 and donor 16",
        n_cells="not reported", eyekb_used="NO", in_build_corpus_or_markerlib="NO",
        knowledge_exposure_litdb="NO (PMID 38215738 not in v3.1_2026-12)",
        size_label="813 MB (GSE242382_RAW.tar)", c1c2_prelim="not computed (no download)",
        verdict="INSUFFICIENT_POOLED: tissue library pools 4 donors (no per-cell donor ID); conjunctiva only (no cornea/limbus); one tissue library only",
        qualifies="NO",
        notes="only adult conjunctiva scRNA with author clusters found in this scan; organoid/ALI arms out of scope",
        evidence_pointer="work/series_matrix/GSE242382.txt.gz; GEO suppl filelist (LX237_clusters.tsv.gz); PubMed 38215738",
    ),
    dict(
        cand_id="C03", source_db="GSA-Human", accession="HRA007528", secondary_accession="PRJCA026086",
        paper_pmid="40390022", paper_doi="10.1186/s13073-025-01475-z", species="Homo sapiens",
        tissue="whole cornea + 3-mm rim of sclera and conjunctiva",
        stage="adult (4 male donors aged 33/50/68/88; n=8 corneas)",
        modality="scRNA", capture_tech="10x Genomics Chromium Single-Cell 3'",
        author_percell_labels="NO public per-cell table (SI = figure docx + DEG xlsx); paper 19 clusters / 10 major types",
        n_donors="4", n_cells="25604", eyekb_used="NO", in_build_corpus_or_markerlib="NO",
        knowledge_exposure_litdb="YES (EXPOSED; PMID 40390022 in v3.1_2026-12)",
        size_label="controlled access (GSA-Human); ~0.211 GB (scRNA) / +1.827 GB (spatial, HRA007620)",
        c1c2_prelim="not computed (no download)",
        verdict="INSUFFICIENT_CONTROLLED_NO_LABELS: best healthy adult cornea lead (4 donors 33-88y), but controlled access and no public per-cell author label table",
        qualifies="NO",
        notes="Wenzhou Medical University Eye Hospital; donors anonymous (no public donor IDs); already INSUFFICIENT in 12-16 round2 scan",
        evidence_pointer="GSA-Human browse HRA007528 (web, 2026-12-23); PMC12087038 full text; plans/val_coverage_20261216/EXTERNAL_CANDIDATES_ROUND2.tsv row 5",
    ),
    dict(
        cand_id="C04", source_db="GSA-Human", accession="HRA001548", secondary_accession="(unknown)",
        paper_pmid="41060151", paper_doi="10.1167/iovs.66.13.11", species="Homo sapiens",
        tissue="central cornea compartments (scRNA epithelium+stroma n=3; scRNA endothelium n=3)",
        stage="healthy human donors (age not stated in metadata)",
        modality="scRNA", capture_tech="10x scRNA",
        author_percell_labels="NO public per-cell table (SI = docx + 9 xlsx DEG/pathway tables); paper 4 layer clusters",
        n_donors="3", n_cells="34530", eyekb_used="NO", in_build_corpus_or_markerlib="NO",
        knowledge_exposure_litdb="YES (EXPOSED; PMID 41060151 in v3.1_2026-12; marker_refs markers_membrane_v1.json)",
        size_label="controlled access (GSA-Human); ~1.08 GB", c1c2_prelim="not computed (no download)",
        verdict="INSUFFICIENT_CONTROLLED_NO_LABELS: controlled access; no per-cell label table; layer-restricted compartments; Shandong group shares donor series with HRA000729/781/783/002647 (not independent of each other)",
        qualifies="NO",
        notes="paper uses its own scRNA (34,530 cells) + public snRNA GSE199013 (Van Zyl, already used); 4 clusters only",
        evidence_pointer="PMC12517360 full text; plans/val_coverage_20261216/EXTERNAL_CANDIDATES_ROUND2.tsv row 7",
    ),
    dict(
        cand_id="C05", source_db="GSA-Human", accession="HRA000729", secondary_accession="PRJCA004737",
        paper_pmid="33964410 (likely associated; GSA record has no pub link)", paper_doi="10.1016/j.jtos.2021.04.010",
        species="Homo sapiens", tissue="human corneal limbus",
        stage="adult? (4 male donors: Y13_L, Y53_LR, Y64_LR, Y95_L; ages not in GSA metadata)",
        modality="scRNA", capture_tech="scRNA (10x; GSA run table says bulkRNA-Seq field - metadata inconsistency)",
        author_percell_labels="NO public annotation table",
        n_donors="4", n_cells="not reported (6 samples)", eyekb_used="NO", in_build_corpus_or_markerlib="NO",
        knowledge_exposure_litdb="NO (PMID 33964410 not in v3.1_2026-12)",
        size_label="controlled access (GSA-Human); 0.437 GB", c1c2_prelim="not computed (no download)",
        verdict="INSUFFICIENT_CONTROLLED_NO_LABELS: limbus only; controlled access; no public per-cell labels; donor ages unverified",
        qualifies="NO",
        notes="Shandong First Medical University (Wang Qun); same donor-series family as HRA001548/HRA002647",
        evidence_pointer="GSA-Human browse HRA000729 (web, 2026-12-23); plans/val_coverage_20261216/EXTERNAL_CANDIDATES_ROUND2.tsv row 10",
    ),
    dict(
        cand_id="C06", source_db="GSA-Human", accession="HRA002647", secondary_accession="PRJCA010311",
        paper_pmid="NONE", paper_doi="NONE", species="Homo sapiens",
        tissue="cornea (central + limbus + endothelium); disease = diabetes mellitus",
        stage="adult (normal donors 64y/95y/96y... + 4 diabetic donors)",
        modality="scRNA", capture_tech="scRNA (Illumina NovaSeq 6000)",
        author_percell_labels="NONE public",
        n_donors="8 (4 normal + 4 diabetic)", n_cells="not reported", eyekb_used="NO",
        in_build_corpus_or_markerlib="NO", knowledge_exposure_litdb="NO (no publication)",
        size_label="controlled access (GSA-Human); 1.771 GB", c1c2_prelim="not computed (no download)",
        verdict="INSUFFICIENT_DISEASE_CONTROLLED: 4 normal + 4 diabetic donors across central/limbus/endo, but disease arm, controlled access, no labels, no publication",
        qualifies="NO",
        notes="release 2026-06-25; Shandong First Medical University (Zhou Qingjun)",
        evidence_pointer="GSA-Human browse HRA002647 (web, 2026-12-23)",
    ),
    dict(
        cand_id="C07", source_db="GSA-Human", accession="HRA007620", secondary_accession="PRJCA026086",
        paper_pmid="40390022", paper_doi="10.1186/s13073-025-01475-z", species="Homo sapiens",
        tissue="cornea (scStereo-seq spatial)", stage="adult (same 4 donors as HRA007528)",
        modality="spatial (scStereo-seq, bin50 25um)", capture_tech="Stereo-seq",
        author_percell_labels="NO public per-cell/spatial label table",
        n_donors="4 (same as HRA007528)", n_cells="not reported (spots)", eyekb_used="NO",
        in_build_corpus_or_markerlib="NO", knowledge_exposure_litdb="YES (EXPOSED; PMID 40390022)",
        size_label="controlled access (GSA-Human); 1.827 GB", c1c2_prelim="not computed",
        verdict="INSUFFICIENT_MODALITY: spatial only; input-modality mismatch to 10x 3' CN-v2 queries",
        qualifies="NO", notes="spatial layer of the same cornea aging atlas (same project PRJCA026086)",
        evidence_pointer="GSA-Human browse HRA007620; plans/val_coverage_20261216/EXTERNAL_CANDIDATES_ROUND2.tsv row 6",
    ),
    dict(
        cand_id="C08", source_db="CELLxGENE", accession="a0754256-f44b-4c4a-962c-a552e47d3fdc",
        secondary_accession="collection e5f58829-1a66-40b5-a624-9046778e74f5 (Tabula Sapiens - Eye)",
        paper_pmid="N/A", paper_doi="10.1126/science.abl4896", species="Homo sapiens",
        tissue="whole eye: anterior segment, conjunctiva, cornea, ocular surface region, retina, eyelid, lacrimal, sclera",
        stage="adult (4 donors 40/45/46/57y)", modality="scRNA (mixed 10x 3' v3 + Smart-seq2)",
        capture_tech="10x 3' v3 + Smart-seq2 (mixed)",
        author_percell_labels="YES: CXG cell_type 39 classes incl conjunctival epithelial cell, corneal epithelial cell, keratocyte (author-submitted CL mapping)",
        n_donors="4 (TSP3, TSP5, TSP15, TSP21)", n_cells="34273 (whole-eye dataset; ocular-surface subset size not reported)",
        eyekb_used="NO", in_build_corpus_or_markerlib="NO",
        knowledge_exposure_litdb="NO (Tabula Sapiens 10.1126/science.abl4896 not in v3.1_2026-12)",
        size_label="1.39 GB h5ad (CXG asset 1,386,005,287 B)",
        c1c2_prelim="not computed (no download)",
        verdict="CONDITIONAL_WEAK: adult + donor_id + author labels at face value, but multi-organ whole-eye atlas (mixed tissue, mixed platform), 4 eye donors only, no limbus-specific class, ocular-surface subset size unknown; not a dedicated matched ocular-surface study; already known in 10-12 CXG route screen (not new)",
        qualifies="BORDERLINE",
        notes="only dataset meeting adult+labels+donor_id superficially; needs REVIEWER_LLM/PI adjudication before any use; 10-12 screen suggestion was 登记备选（多器官整卷，须亚集后方可入卷）",
        evidence_pointer="work/cxg_datasets_20261223.json (dataset a0754256); work/cxg_ocularsurface_datasets_20261223.tsv; plans/newvol_route_20261012/evidence/cxg_channel_rows.tsv",
    ),
    dict(
        cand_id="C09", source_db="SRA", accession="SRP362101", secondary_accession="PRJNA811717",
        paper_pmid="34381080", paper_doi="10.1038/s41598-021-94933-8", species="Homo sapiens",
        tissue="adult human cornea (whole cornea, 6 corneas)", stage="adult",
        modality="scRNA", capture_tech="10x (NextSeq 500, paired)",
        author_percell_labels="paper reports 16 clusters; NO processed matrix / per-cell label file (raw FASTQ only, 144 runs)",
        n_donors="6 (six adult corneas; no BioSample donor links)", n_cells="not reported",
        eyekb_used="NO", in_build_corpus_or_markerlib="NO",
        knowledge_exposure_litdb="YES (EXPOSED; PMID 34381080 in v3.1_2026-12; marker_refs markers_membrane_v1.json)",
        size_label="144 runs FASTQ (first 20 runs ~10.9 GB; est. total ~78 GB)",
        c1c2_prelim="not computed (no download)",
        verdict="INSUFFICIENT_RAW_ONLY: SRA-only raw reads (no GEO record, no processed matrix, no annotation), EXPOSED",
        qualifies="NO", notes="Regeneron Pharmaceuticals; Sci Rep 2021",
        evidence_pointer="NCBI SRA PRJNA811717 (web, 144 runs); work/sra_os_studies_20261223.json",
    ),
    dict(
        cand_id="C10", source_db="GEO", accession="GSE225355", secondary_accession="PRJNA935339",
        paper_pmid="38514716", paper_doi="10.1038/s41598-024-57242-4", species="Homo sapiens",
        tissue="limbal epithelium (limbus)", stage="adult (cataract patients)",
        modality="snRNA (10x)", capture_tech="10x snRNA (NextSeq 500)",
        author_percell_labels="NO public per-cell file (GEO suppl RAW.tar only)",
        n_donors="10 samples pooled into 1 library (no donor IDs)", n_cells="not reported",
        eyekb_used="NO", in_build_corpus_or_markerlib="NO",
        knowledge_exposure_litdb="YES (EXPOSED; PMID 38514716 in v3.1_2026-12)",
        size_label="19 MB (GSE225355_RAW.tar)", c1c2_prelim="not computed",
        verdict="INSUFFICIENT_POOLED: single pooled library (10 samples), no donor IDs, no label file",
        qualifies="NO", notes="",
        evidence_pointer="work/series_matrix/GSE225355.txt.gz",
    ),
    dict(
        cand_id="C11", source_db="GEO", accession="GSE250294", secondary_accession="PRJNA1053313",
        paper_pmid="39706176", paper_doi="10.1016/j.stemcr.2024.11.008", species="Homo sapiens",
        tissue="cornea (sorted AALlow / AALhigh basal cells)", stage="adult? (not stated)",
        modality="scRNA (2 samples)", capture_tech="NextSeq 500",
        author_percell_labels="NO (suppl RAW.tar only)",
        n_donors="not stated", n_cells="not reported", eyekb_used="NO",
        in_build_corpus_or_markerlib="NO", knowledge_exposure_litdb="NO (PMID 39706176 not in v3.1_2026-12)",
        size_label="45 MB (GSE250294_RAW.tar)", c1c2_prelim="not computed",
        verdict="INSUFFICIENT_SORTED_SUBSET: 2 sorted subpopulation libraries, no donor numbers",
        qualifies="NO", notes="limbal niche glycan study; sorted basal cells only",
        evidence_pointer="work/series_matrix/GSE250294.txt.gz",
    ),
    dict(
        cand_id="C12", source_db="GEO", accession="GSE156524", secondary_accession="PRJNA658246",
        paper_pmid="35947947", paper_doi="10.1016/j.celrep.2022.111166", species="Homo sapiens",
        tissue="limbal stem cells (FACS-sorted ABCB5+ LSC)", stage="adult (ages 28/46/59)",
        modality="scRNA", capture_tech="10x scRNA (NextSeq 500)",
        author_percell_labels="NO per-cell annotation file (suppl DEGs.csv.gz only)",
        n_donors="3", n_cells="not reported", eyekb_used="NO",
        in_build_corpus_or_markerlib="NO", knowledge_exposure_litdb="NO (PMID 35947947 not in v3.1_2026-12)",
        size_label="small (<50 MB)", c1c2_prelim="not computed",
        verdict="INSUFFICIENT_SORTED_SUBSET: sorted LSC subset in vitro (not a tissue atlas); 3 donors",
        qualifies="NO", notes="",
        evidence_pointer="work/series_matrix/GSE156524.txt.gz",
    ),
    dict(
        cand_id="C13", source_db="ArrayExpress", accession="E-MTAB-11027", secondary_accession="(BioStudies)",
        paper_pmid="35280984", paper_doi="10.3389/fimmu.2022.798346", species="Homo sapiens",
        tissue="human limbus, PTPRC+ hematopoietic (immune) cells", stage="adult? (healthy donors, male)",
        modality="scRNA", capture_tech="10x 3' v2 (NovaSeq 6000)",
        author_percell_labels="n/a (sorted immune cells; paper cell types)",
        n_donors="3 (pooled in 1 library)", n_cells="804", eyekb_used="NO",
        in_build_corpus_or_markerlib="NO", knowledge_exposure_litdb="YES (EXPOSED; PMID 35280984 in v3.1_2026-12)",
        size_label="small (processed csv)", c1c2_prelim="not computed",
        verdict="INSUFFICIENT_POOLED_TINY: 804 sorted immune cells, 3 donors pooled, single lineage",
        qualifies="NO", notes="found in HOSCA_raw earlier; BioStudies record confirms 1 library",
        evidence_pointer="BioStudies E-MTAB-11027 (API 2026-12-23)",
    ),
]


def main():
    assert len(CANDS) == 13
    for c in CANDS:
        assert list(c.keys()) == CAND_COLS, (c["cand_id"], list(c.keys()))

    # --- independence seven-dim rows -------------------------------------
    def ind(cid, acc, study, d1, d1e, d2, d2e, d3, d3e, d4, d4e, d5, d5e, d6, d6e,
            d7, d7e, d8, d8e, cls, pending):
        return {
            "cand_id": cid, "accession": acc, "query_study": study,
            "dim1_study_independence_status": d1, "dim1_study_independence_evidence": d1e,
            "dim2_donor_independence_status": d2, "dim2_donor_independence_evidence": d2e,
            "dim3_truth_independence_status": d3, "dim3_truth_independence_evidence": d3e,
            "dim4_knowledge_exposure_status": d4, "dim4_knowledge_exposure_evidence": d4e,
            "dim5_technical_comparability_status": d5, "dim5_technical_comparability_evidence": d5e,
            "dim6_label_comparability_status": d6, "dim6_label_comparability_evidence": d6e,
            "dim7_version_independence_status": d7, "dim7_version_independence_evidence": d7e,
            "dim8_hidden_circularity_paper_in_marker_lib_or_prior_status": d8,
            "dim8_hidden_circularity_paper_in_marker_lib_or_prior_evidence": d8e,
            "full_production_eval_allowed": "NO",
            "origin_exclusion_sensitivity_required": "NA",
            "overall_independence_class": cls,
            "status_rule": STATUS_RULE,
            "pending_checks_postdownload": pending,
            "filled_by": FILLED_BY, "filled_at": FILLED_AT, "source_prereg": SOURCE_PREREG,
        }

    ind_rows = [
        ind("C01", "GSE326016", "single-cell atlas of diabetes-associated remodeling in the human corneal limbus (Ocul Surf 2026; PMID 42880494)",
            "INDEPENDENT",
            "not in registered_union(247) / registered_toolbench(192) [grep 0]; not in EVALSET_FREEZE members; not in CN-v2 7-study corpus (chen_cornea/chen_limbus/chen_sclera/chen_pub_GSE153515/chen_snrna/sanes_cornea_GSE199013/sanes_csw_GSE199013) nor CN-v3 (chen_snrna)",
            "INDEPENDENT_NAME_LEVEL",
            "6 donor-coded samples (DM19_56/DM20_01/DM20_20/N19_02/N19_52/N19_55); intersection with cn_ref_v2 45 donor names=0, cn_ref_v3 22=0, baseline pool 341=0 [recomputed work/pool_donors_20261223.json]; identity proof pending download",
            "TBD",
            "paper reports 13 clusters from author markers; per-cell table NOT public (GEO suppl = matrices only) -> truth column not verifiable in metadata",
            "INDEPENDENT",
            "PMID 42880494 not in literature_db v3.1_2026-12 (papers.jsonl); kb/markers/*.json PMID literal hit 0",
            "TBD", "whole-cell scRNA vs CN-v2 (mixed snRNA_intron/scRNA_exon); C1/C2 not computed (no download)",
            "TBD", "label strings unknown (no label file); paper uses 13 cluster names",
            "INDEPENDENT", "new dataset (GEO 2026-10-22) - no prior Frozen version",
            "INDEPENDENT", "PMID 42880494 not in marker library / priors",
            "INSUFFICIENT_NO_PUBLIC_LABELS",
            "① author per-cell label file obtainable (private request) ② donor age verification ③ DM arm handling (use non-DM arm or disclose) ④ C1/C2"),
        ind("C02", "GSE242382", "Single-cell characterization of human conjunctiva tissue, organoids and air-liquid interface cultures (Cell Stem Cell 2024; PMID 38215738)",
            "INDEPENDENT", "not in registered_union/toolbench; not in evalset; not in CN-v2/CN-v3 corpus",
            "UNKNOWN", "tissue library pools 4 donors (no per-cell donor ID); organoids donor 4/16 -> donor-level independence unverifiable",
            "TBD", "LX237_clusters.tsv.gz present (author clusters) for tissue sample; organoid files no label file",
            "INDEPENDENT", "PMID 38215738 not in literature_db v3.1_2026-12; marker literal hit 0",
            "TBD", "10x-style scRNA; C1/C2 not computed",
            "TBD", "cluster names unknown (file not downloaded)",
            "INDEPENDENT", "no prior frozen version",
            "INDEPENDENT", "PMID 38215738 not in marker library",
            "INSUFFICIENT_POOLED", "① donor-resolved re-sequencing impossible from GEO ② age metadata ③ conjunctiva-only coverage"),
        ind("C03", "HRA007528", "Spatiotemporal single-cell analysis elucidates the cellular and molecular dynamics of human cornea aging (Genome Med 2025; PMID 40390022)",
            "INDEPENDENT", "not in registered_union/toolbench (not GEO accession; not in collection list 0f7d022a/63d03351/e5f58829); not in evalset; not in CN-v2/CN-v3 corpus; not in D002 nine studies",
            "UNKNOWN", "4 male donors (33/50/68/88y) from Wenzhou Medical University Eye Bank; donor IDs not public (contrast: D002 chen_* studies are Baylor College of Medicine); name-level overlap unverifiable",
            "TBD", "paper 19 clusters / 10 major types (author labels in paper); no public per-cell table",
            "EXPOSED", "PMID 40390022 in literature_db v3.1_2026-12 (papers.jsonl hit); marker literal 0",
            "TBD", "10x 3' scRNA; C1/C2 not computed",
            "TBD", "label vocabulary unknown (no per-cell file)",
            "NA", "no frozen version",
            "EXPOSED", "paper in lit DB (RAG-retrievable) -> knowledge exposed; not in marker library",
            "INSUFFICIENT_CONTROLLED_NO_LABELS",
            "① DAC access (HDAC004091) ② per-cell label table ③ donor-ID mapping ④ C1/C2"),
        ind("C04", "HRA001548", "Comparative Transcriptomic Profiling of Corneal Compartments Using Single-Cell and Single-Nucleus Sequencing (IOVS 2025; PMID 41060151)",
            "INDEPENDENT", "not in registered_union/toolbench; not in evalset; not in CN-v2/CN-v3 corpus (its snRNA comparator GSE199013 IS used)",
            "UNKNOWN", "3 donors per 12-16 round2 scan; Shandong group donor-series shares names with HRA000729/HRA000781/HRA000783/HRA002647 -> those are not mutually independent; actual donor IDs not public",
            "TBD", "paper 4 layer clusters; no public per-cell table",
            "EXPOSED", "PMID 41060151 in literature_db v3.1_2026-12; marker_refs: markers_membrane_v1.json",
            "TBD", "scRNA 10x; C1/C2 not computed",
            "TBD", "label vocabulary unknown",
            "NA", "no frozen version",
            "EXPOSED", "PMID 41060151 appears in kb/markers/markers_membrane_v1.json",
            "INSUFFICIENT_CONTROLLED_NO_LABELS", "① DAC access ② per-cell labels ③ donor IDs ④ C1/C2"),
        ind("C05", "HRA000729", "Molecular identity of human limbal heterogeneity involved in corneal homeostasis and privilege (Ocul Surf 2021; PMID 33964410; GSA record has no pub link)",
            "INDEPENDENT", "not in registered_union/toolbench; not in evalset; not in CN-v2/CN-v3 corpus",
            "UNKNOWN", "4 male donors (Y13_L, Y53_LR, Y64_LR, Y95_L); ages not in GSA metadata; donor ID naming differs from CN ref pools (name-level check inconclusive: pool names are BCM_*/Atlanta_*/Hu*)",
            "TBD", "no public annotation table",
            "INDEPENDENT", "PMID 33964410 not in literature_db v3.1_2026-12; marker literal 0",
            "TBD", "scRNA; C1/C2 not computed",
            "TBD", "label vocabulary unknown",
            "NA", "no frozen version",
            "INDEPENDENT", "not in marker library",
            "INSUFFICIENT_CONTROLLED_NO_LABELS", "① DAC access (HDAC000440) ② per-cell labels ③ ages ④ C1/C2"),
        ind("C06", "HRA002647", "Human diabetic cornea study (GSA-Human; no publication)",
            "INDEPENDENT", "not in registered_union/toolbench; not in evalset; not in CN-v2/CN-v3 corpus",
            "UNKNOWN", "8 donors (4 normal 64/95/96y + 4 diabetic); no donor ID names in public metadata",
            "TBD", "no labels public",
            "INDEPENDENT", "no publication -> not in lit DB",
            "TBD", "scRNA; C1/C2 not computed",
            "TBD", "label vocabulary unknown",
            "NA", "no frozen version",
            "INDEPENDENT", "no paper",
            "INSUFFICIENT_DISEASE_CONTROLLED", "① DAC access (HDAC000918) ② labels ③ disease arm handling ④ C1/C2"),
        ind("C07", "HRA007620", "Spatial study of human corneal cells (Genome Med 2025; PMID 40390022)",
            "INDEPENDENT", "same project as HRA007528 (PRJCA026086); not in used lists",
            "UNKNOWN", "same 4 donors as HRA007528",
            "TBD", "no public per-cell/spatial label table",
            "EXPOSED", "PMID 40390022 in lit DB",
            "NA", "spatial scStereo-seq not comparable to 10x 3' input modality",
            "NA", "spatial", "NA", "no frozen version",
            "EXPOSED", "paper in lit DB",
            "INSUFFICIENT_MODALITY", "none - modality mismatch (spatial)"),
        ind("C08", "a0754256 (CXG; coll e5f58829)", "Tabula Sapiens - Eye (Science 2022; doi 10.1126/science.abl4896)",
            "INDEPENDENT", "CXG collection e5f58829 not in registered prefix/collection used tables (used_collection=零命中 in cxg_channel_rows.tsv); not in evalset/CN corpus/baseline",
            "INDEPENDENT", "4 eye donors TSP3/TSP5/TSP15/TSP21; intersection with cn_ref_v2 45 = 0, cn_ref_v3 22 = 0, baseline 341 = 0 (recomputed)",
            "TBD", "CXG cell_type (39 classes) is author-submitted CL mapping but not an independent truth audit; ocular-surface subset labels exist ('conjunctival epithelial cell', 'corneal epithelial cell', 'keratocyte')",
            "INDEPENDENT", "doi 10.1126/science.abl4896 and 'Tabula' not in literature_db v3.1_2026-12; marker literal 0",
            "TBD", "mixed 10x 3' v3 + Smart-seq2; C1/C2 not computed",
            "TBD", "multi-organ whole eye; labels include non-ocular-surface classes; no limbus-specific class",
            "INDEPENDENT", "CXG dataset version pinned by dataset_id",
            "INDEPENDENT", "not in marker library",
            "CONDITIONAL_WEAK", "① ocular-surface subset size ② per-donor cell counts ③ platform split ④ REVIEWER_LLM adjudication of multi-organ atlas acceptability ⑤ C1/C2"),
        ind("C09", "SRP362101", "Molecular characteristics and spatial distribution of adult human corneal cell subtypes (Sci Rep 2021; PMID 34381080)",
            "INDEPENDENT", "SRA-only (no GEO series); not in registered_union/toolbench; not in evalset/CN corpus",
            "UNKNOWN", "6 adult corneas; no BioSample donor links -> donor IDs not retrievable from metadata",
            "TBD", "paper 16 clusters; raw FASTQ only (no processed matrix/annotation)",
            "EXPOSED", "PMID 34381080 in literature_db v3.1_2026-12; marker_refs markers_membrane_v1.json",
            "TBD", "raw reads only; C1/C2 not computed",
            "TBD", "no label file",
            "NA", "no frozen version",
            "EXPOSED", "PMID 34381080 in markers_membrane_v1.json",
            "INSUFFICIENT_RAW_ONLY", "① raw processing needed (>70GB) ② labels ③ donor IDs ④ C1/C2"),
        ind("C10", "GSE225355", "Single nuclei transcriptomics of the in situ human limbal stem cell niche (Sci Rep 2024; PMID 38514716)",
            "INDEPENDENT", "not in registered_union/toolbench; not in evalset/CN corpus",
            "UNKNOWN", "10 samples pooled in 1 library -> no donor IDs",
            "TBD", "no public label file",
            "EXPOSED", "PMID 38514716 in literature_db v3.1_2026-12",
            "TBD", "snRNA; C1/C2 not computed",
            "TBD", "no label file",
            "NA", "no frozen version",
            "EXPOSED", "paper in lit DB",
            "INSUFFICIENT_POOLED", "none - pooled single library"),
        ind("C11", "GSE250294", "Low fucosylation defines the glycocalyx of progenitor cells and melanocytes in the human limbal stem cell niche (Stem Cell Reports 2025; PMID 39706176)",
            "INDEPENDENT", "not in registered_union/toolbench; not in evalset/CN corpus",
            "UNKNOWN", "donors not stated; 2 samples",
            "TBD", "no public label file",
            "INDEPENDENT", "PMID 39706176 not in literature_db v3.1_2026-12",
            "TBD", "scRNA; C1/C2 not computed",
            "TBD", "no label file",
            "NA", "no frozen version",
            "INDEPENDENT", "not in marker library",
            "INSUFFICIENT_SORTED_SUBSET", "none - sorted subpopulation, 2 samples"),
        ind("C12", "GSE156524", "Limbal BCAM expression identifies a proliferative progenitor population (Cell Rep 2022; PMID 35947947)",
            "INDEPENDENT", "not in registered_union/toolbench; not in evalset/CN corpus",
            "INDEPENDENT", "3 donors (ages 28/46/59); donor names 'donor 1/2/3' generic -> cannot match pools (name-level check 0)",
            "TBD", "no per-cell label file (DEGs only)",
            "INDEPENDENT", "PMID 35947947 not in literature_db v3.1_2026-12",
            "TBD", "scRNA; C1/C2 not computed",
            "TBD", "no label file",
            "NA", "no frozen version",
            "INDEPENDENT", "not in marker library",
            "INSUFFICIENT_SORTED_SUBSET", "none - sorted LSC subset"),
        ind("C13", "E-MTAB-11027", "Molecular Characteristics and Distribution of Adult Human Corneal Immune Cell Types (Front Immunol 2022; PMID 35280984)",
            "INDEPENDENT", "not in registered_union/toolbench; not in evalset/CN corpus",
            "UNKNOWN", "3 donors pooled into 1 library",
            "TBD", "n/a (sorted immune cells, 804)",
            "EXPOSED", "PMID 35280984 in literature_db v3.1_2026-12",
            "TBD", "10x 3' v2; C1/C2 not computed",
            "TBD", "single lineage",
            "NA", "no frozen version",
            "EXPOSED", "paper in lit DB",
            "INSUFFICIENT_POOLED_TINY", "none - 804 cells pooled"),
    ]
    for r in ind_rows:
        assert list(r.keys()) == IND_COLS, r["cand_id"]

    with open(os.path.join(OUT, "EXTCOHORT_CANDIDATES_20261223.tsv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAND_COLS, delimiter="\t")
        w.writeheader(); w.writerows(CANDS)
    with open(os.path.join(OUT, "INDEPENDENCE_EXTCOHORT_20261223.tsv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=IND_COLS, delimiter="\t")
        w.writeheader(); w.writerows(ind_rows)

    # --- screen summary (computed from snapshots) -------------------------
    ids = json.load(open(os.path.join(HERE, "geo_os_ids_20261223.json")))
    esum = json.load(open(os.path.join(HERE, "geo_os_esummary_20261223.json")))
    scr = list(csv.DictReader(open(os.path.join(HERE, "geo_os_screen_20261223.tsv")), delimiter="\t"))
    sl = list(csv.DictReader(open(os.path.join(HERE, "geo_os_new_shortlist_20261223.tsv")), delimiter="\t"))
    sra = json.load(open(os.path.join(HERE, "sra_os_studies_20261223.json")))
    cxg = json.load(open(os.path.join(HERE, "cxg_datasets_20261223.json")))
    cxg_os = list(csv.DictReader(open(os.path.join(HERE, "cxg_ocularsurface_datasets_20261223.tsv")), delimiter="\t"))
    summary = {
        "card": "t_bdb32149",
        "generated": "2026-12-23",
        "cxg": {
            "n_datasets": len(cxg),
            "snapshot_sha256": "d7e5226dba036f725b34c059e05bcf8d35279b693ef433ad1279290fd13ad8b6",
            "identical_to_20261221": True,
            "n_ocular_surface_datasets": len(cxg_os),
            "collections": sorted({r["collection_id"] for r in cxg_os}),
        },
        "geo": {
            "query_counts": {k: len(v) for k, v in ids.items()},
            "unique_ids": len(set(sum(ids.values(), []))),
            "esummary_rows": len([k for k in esum if k != "uids"]),
            "new": len([r for r in scr if r["USED"] == "NEW"]),
            "used": len([r for r in scr if r["USED"] == "USED"]),
            "new_human_single_cell_shortlist": len(sl),
        },
        "sra": {"unique_studies": len(sra)},
        "gsa_human_web_queries": {"cornea": ["HRA001548", "HRA002647"], "limbus": ["HRA000729"],
                                  "conjunctiva": [], "ocular surface": ["HRA010793", "HRA020828", "HRA005329",
                                                                        "HRA005328", "HRA005002", "HRA005003"]},
        "arrayexpress_biostudies": {"cornea": 110, "conjunctiva": 23, "limbus": 14, "ocular surface": 19,
                                     "human_scRNA_ocular_surface_entries": ["E-MTAB-11027"]},
        "candidates_scored": len(CANDS),
        "qualified": 0,
        "borderline": ["C08 Tabula Sapiens - Eye"],
    }
    json.dump(summary, open(os.path.join(OUT, "SCREEN_SUMMARY_20261223.json"), "w"), ensure_ascii=False, indent=1)
    print("wrote candidates", len(CANDS), "independence", len(ind_rows))
    print(json.dumps(summary, ensure_ascii=False)[:800])


if __name__ == "__main__":
    main()
