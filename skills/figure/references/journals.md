# Journal figure specs and colour palettes

Collected 2026-12-04. **Verified** = checked on the publisher's own page that day. The other spec rows come
from the lab's journal table and were not re-checked (most publisher pages block scripted access); check the
current author guide before final submission.

![Palettes and their greyscale](journal_palettes.png)

## Specs

| Key | Journal | Single col | Double col | Font at final size | Resolution | Colour | Formats | Status |
|---|---|---|---|---|---|---|---|---|
| `nature` | Nature (Nature Portfolio) | 89 mm | 183 mm (max height 170 mm) | Arial/Helvetica 5–7 pt | 300 dpi halftone · 600 line/combination | RGB | AI, EPS, PDF, TIFF, PSD | **verified** |
| `science` | Science (AAAS) | 5.5 cm | 12 cm · full page 18.3 cm | Helvetica 6–8 pt | ≥300 dpi (more for line art) | RGB | AI, EPS, PDF, TIFF, JPEG | unverified |
| `cell` | Cell (Cell Press) | 85 mm | 174 mm | Arial/Helvetica ≥6 pt | 300 halftone · 500 combination · 1000 line | RGB | AI, EPS, PDF, TIFF, PSD | unverified |
| `pnas` | PNAS | 8.7 cm | 17.8 cm | sans-serif 6–12 pt | 300 halftone · 600–1200 line | RGB or CMYK | TIFF, EPS, PDF, AI | unverified |
| `lancet` | The Lancet | see guide | see guide | sans-serif, legible at reduction | ≥300 dpi | RGB | EPS, PDF, TIFF, PPT (editable) | unverified |
| `nejm` | NEJM | see guide | see guide | sans-serif, consistent across panels | ≥300 dpi | RGB | EPS, PDF, TIFF, PPT (editable) | unverified |
| `ieee` | IEEE Transactions | 3.5 in | 7.16 in | Times/Helvetica/Arial 8–10 pt | 300 colour/grey · 600 line | RGB; may print grey | EPS, PDF, PS, TIFF, PNG | resolution verified |
| `elsevier` | Elsevier journals | 90 mm | 190 mm (1.5 col 140 mm) | Arial/Helvetica/Courier/Times/Symbol | 300 halftone · 500 combination · 1000 line | RGB (web) | EPS, PDF, TIFF, JPEG | unverified |
| `plos` | PLOS ONE | 13.2 cm (min, as given) | 19.05 cm (max) | Arial/Times/Symbol 8–12 pt | 300–600 dpi | RGB | TIFF, EPS | unverified; "13.2 cm min" looks odd, check |
| `acs` | ACS journals | 3.25 in | 7 in | Arial/Helvetica ≥4.5 pt | 300 colour · 600 combination · 1200 line | RGB | TIFF, EPS, PDF, ChemDraw | unverified |
| `advmat` | Advanced Materials (Wiley) | 8.5 cm | 17.5 cm | Arial/Helvetica ≥7 pt | 300 halftone · 600 combination · 1200 line | RGB | TIFF, EPS, PDF, AI | unverified |
| `bioinformatics` | Bioinformatics (OUP) | 86 mm | 178 mm | sans-serif ≥6 pt | 300 halftone · 600 line | RGB | TIFF, EPS, PDF | unverified |

## Palettes

| Key | Palette | Provenance | Hex |
|---|---|---|---|
| `nature` | NPG (lab default) | derived: ggsci `npg`, from *Nature Reviews Cancer* figures | `#E64B35 #4DBBD5 #00A087 #3C5488 #F39B7F #8491B4 #91D1C2 #DC0000 #7E6148 #B09C85` |
| `nature` alt | Okabe-Ito | **official**: "Example colour palette optimized for colour-blind individuals", Nature research figure guide | `#000000 #E69F00 #56B4E9 #009E73 #F0E442 #0072B2 #D55E00 #CC79A7` |
| `science` | AAAS | derived: ggsci `aaas`, from *Science* figures. Nearly uniform in greyscale | `#3B4992 #EE0000 #008B45 #631879 #008280 #BB0021 #5F559B #A20056 #808180 #1B1919` |
| `nejm` | NEJM | derived: ggsci `nejm` | `#BC3C29 #0072B5 #E18727 #20854E #7876B1 #6F99AD #FFDC91 #EE4C97` |
| `lancet` | Lancet | derived: ggsci `lancet` (`lanonc`, *Lancet Oncology*) | `#00468B #ED0000 #42B540 #0099B4 #925E9F #FDAF91 #AD002A #ADB6B6 #1B1919` |
| `cell`, `pnas`, `ieee`, `elsevier`, `plos`, `acs`, `advmat`, `bioinformatics` | Okabe-Ito | fallback: no palette published by the journal (searched 2026-12-04) | as Nature alt |

What these publishers do say about colour (not a palette):
- **Nature:** avoid red/green combinations and rainbow scales; use keys rather than colour words in captions; avoid coloured text; RGB, not CMYK.
- **Elsevier:** avoid red-green and green-brown; blue-orange or blue-red work; rely on light-dark contrast; magenta instead of red in red/green fluorescence; check with Color Oracle.
- **IEEE:** colour must not be needed to read the figure; it may be printed in greyscale.
- **ACS (accessibility handout):** no red-green pairs; add symbols or line patterns.

Continuous scales for every journal: `viridis` or `cividis` sequential, `RdBu_r` diverging centred on zero.

## Sources

- Nature research figure guide, *Building and exporting figure panels*: https://research-figure-guide.nature.com/figures/building-and-exporting-figure-panels/ (sizes, fonts, Okabe-Ito table with hex/RGB/CMYK)
- Nature, *Preparing figures – our specifications*: https://research-figure-guide.nature.com/figures/preparing-figures-our-specifications
- ggsci palette source (derived palettes): https://github.com/nanxstats/ggsci/blob/master/R/palettes.R
- Okabe M, Ito K (2008) *Color Universal Design*; Wong B (2011) Points of view: Color blindness. *Nat Methods* 8:441. doi:10.1038/nmeth.1618
- Elsevier artwork instructions: https://www.elsevier.com/about/policies-and-standards/author/artwork-and-media-instructions ; https://www.elsevier.com/connect/in-the-eye-of-the-beholder
- IEEE Author Center, resolution and size: https://journals.ieeeauthorcenter.ieee.org/create-your-ieee-journal-article/create-graphics-for-your-article/resolution-and-size/
- ACS accessible science communication handout: https://acs.org/content/dam/acsorg/about/diversity/deir/resources/acs-fall-2024-accessible-science-communication.pdf
