#!/usr/bin/env Rscript
# P0-4 A4: rds meta 列清单 + 逐细胞 meta 导出（RUNBOOK §3.2；只读，不改 rds）
suppressPackageStartupMessages(library(Seurat))
RUN <- "/mnt/D/EyeKB/plans/p0_4_external_run"
f <- file.path(RUN, "01_download/A4/GSE299152_hCornea.joint.paper.clean.rds")
x <- readRDS(f)
m <- x@meta.data
cat("DIM\t", dim(x)[1], "\t", dim(x)[2], "\n")
cat("ASSAYS\t", paste(names(x@assays), collapse=";"), "\n")
cat("REDUCTIONS\t", paste(names(x@reductions), collapse=";"), "\n")
cat("COLNAMES\t", paste(colnames(m), collapse=";"), "\n")
summ <- data.frame(
  col = names(m),
  n_unique = sapply(m, function(z) length(unique(z))),
  cls = sapply(m, function(z) class(z)[1]),
  top5 = sapply(m, function(z) paste(head(names(sort(table(as.character(z)), decreasing=TRUE)), 5), collapse=";")),
  stringsAsFactors = FALSE
)
write.table(summ, file = file.path(RUN, "02_audit/A4_rds_meta_cols.tsv"),
            sep = "\t", quote = FALSE, row.names = FALSE)
out <- data.frame(cell_id = rownames(m), m, check.names = FALSE, stringsAsFactors = FALSE)
gz <- gzfile(file.path(RUN, "02_audit/A4_rds_cellmeta.tsv.gz"), "w")
write.table(out, file = gz, sep = "\t", quote = FALSE, row.names = FALSE)
close(gz)
cat("WROTE meta cols + cellmeta\n")
print(summ)
