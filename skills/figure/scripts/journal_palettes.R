# Journal palettes for R (pheatmap annotation_colors, ggplot2 scale_*_manual).
# Same values and provenance as journal_palettes.py; see references/journals.md.
okabe_ito <- c("#E69F00", "#56B4E9", "#009E73", "#F0E442", "#0072B2", "#D55E00", "#CC79A7", "#000000")
journal_palettes <- list(
  nature = c("#E64B35", "#4DBBD5", "#00A087", "#3C5488", "#F39B7F", "#8491B4", "#91D1C2", "#DC0000", "#7E6148", "#B09C85"),
  science = c("#3B4992", "#EE0000", "#008B45", "#631879", "#008280", "#BB0021", "#5F559B", "#A20056", "#808180", "#1B1919"),
  nejm = c("#BC3C29", "#0072B5", "#E18727", "#20854E", "#7876B1", "#6F99AD", "#FFDC91", "#EE4C97"),
  lancet = c("#00468B", "#ED0000", "#42B540", "#0099B4", "#925E9F", "#FDAF91", "#AD002A", "#ADB6B6", "#1B1919"),
  cell = okabe_ito, pnas = okabe_ito, ieee = okabe_ito, elsevier = okabe_ito,
  plos = okabe_ito, acs = okabe_ito, advmat = okabe_ito, bioinformatics = okabe_ito,
  okabe_ito = okabe_ito
)
journal_palette <- function(journal, n = NULL) {
  cols <- journal_palettes[[tolower(journal)]]
  if (is.null(cols)) stop("unknown journal: ", journal)
  if (!is.null(n)) {
    if (n > length(cols)) stop(journal, ": palette has ", length(cols), " colours, ", n, " requested")
    cols <- cols[seq_len(n)]
  }
  cols
}
# Example: pheatmap annotation colours for 3 groups
#   ann_colors <- list(Group = setNames(journal_palette("science", 3), c("A", "B", "C")))
#   pheatmap(m, clustering_method = "ward.D2", annotation_colors = ann_colors, ...)
