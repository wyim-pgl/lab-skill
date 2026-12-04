---
name: figure
description: Use when drawing a figure for a paper, grant or report, or when the user names a target journal (Nature, Science, Cell, PNAS, Lancet, NEJM, IEEE, Elsevier, PLOS ONE, ACS, Advanced Materials, Bioinformatics) and asks for its figure size, fonts, resolution or colour palette. Triggers - figure, 그림, 저널 팔레트, journal palette, colour palette, 컬러 팔레트, figure size, seaborn, plottable, pheatmap.
---

# Figure (lab rules + journal specs and palettes)

Draw lab figures with the lab's tools and style, sized and coloured for the target journal.

## Before drawing

1. Read the lab wiki rules: `$PGL_WIKI/paper-format/README.md` ("Figure·table 파일 저장 규칙") and
   `$PGL_WIKI/paper-format/FIGURE_STYLE_NATURE.md`. If the wiki is not available, say so.
2. Ask for (or infer from the manuscript) the target journal. Unknown journal: Nature specs and the NPG palette.
3. Check what is installed (`python -c "import seaborn, plottable"`, `R -e 'library(pheatmap)'`). Install
   plottable only if missing, and record it in the wiki.

## Tools (lab rule)

| Figure | Tool |
|---|---|
| plots (scatter, bar, box, violin, line) | `seaborn` + wiki `nature_style.py` (`ns.apply()`, `ns.save()`) |
| a table shown as a figure | `plottable` |
| heatmap | R `pheatmap`; clustering with `clustering_method = "ward.D2"` |

## Size, fonts, palette

`scripts/journal_palettes.py` (Python) and `scripts/journal_palettes.R` (R) hold, per journal: column
widths, font rule, resolution, colour mode and palette. Full table with sources: `references/journals.md`;
swatches incl. greyscale: `references/journal_palettes.png`.

```python
import sys; sys.path[:0] = ['<skill>/scripts', '<wiki>/paper-format/nature-figures']
import nature_style as ns, journal_palettes as jp
ns.apply()                                   # Arial, line widths, no grid
cols = jp.use('science', n=4)                # seaborn palette + colour cycle
fig, ax = plt.subplots(figsize=jp.size('science', 'single', 60))
ns.save(fig, 'figures/fig1_x', 'fig1')       # PNG 300 dpi + PDF, no metadata
```

```r
source("<skill>/scripts/journal_palettes.R")
ann_colors <- list(Group = setNames(journal_palette("nejm", 3), c("A", "B", "C")))
pheatmap(m, clustering_method = "ward.D2", annotation_colors = ann_colors, color = viridisLite::viridis(100))
```

Rules:
- The lab default palette is NPG (`nature_style.NPG`). Use a journal palette only when the user asks for
  the target journal's look; say which palette was used and its provenance.
- Only Nature publishes a palette (Okabe-Ito, in its figure guide). Science, Lancet and NEJM palettes are
  *derived* from published figures (ggsci), not endorsed by the journal. Other journals publish none; they get
  Okabe-Ito. Never call a derived palette "official".
- One colour per category, fixed across all figures of a paper. Do not exceed the palette length; merge
  categories instead of recycling colours.
- Continuous values: `viridis`/`cividis` sequential, `RdBu_r` diverging centred on zero. No rainbow/jet.
- No red/green pairs as the only contrast. Check the greyscale swatch: the Science palette is nearly
  uniform dark grey, so add markers or line styles. IEEE figures must read in greyscale.
- Specs marked unverified in `journals.md` came from the lab's table; check the journal's current author
  guide before final submission and update the file when they differ.

## Files

One folder per figure: `input/`, the script, PNG (300 dpi; 600+ for line art when the journal asks) and PDF.
The script regenerates the outputs from `input/` only.

## Checks

`python -m unittest discover -s <skill>/scripts` (palette hex, sizes, R/Python parity).
`python <skill>/scripts/swatches.py <dir>` redraws the swatches after a palette change.
