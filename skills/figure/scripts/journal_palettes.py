"""Journal figure specs and colour palettes for lab figures.

Use with the lab wiki's nature_style.py (fonts, lines, metadata-free save):

    import nature_style as ns, journal_palettes as jp
    ns.apply()                       # lab Nature style
    jp.use('science')                # seaborn palette + matplotlib colour cycle
    fig = plt.figure(figsize=jp.size('science', 'single', 60))

Palette provenance (see references/journals.md):
  official  - published by the journal/publisher itself
  derived   - colours sampled from the journal's published figures (ggsci); not endorsed
  fallback  - the journal publishes no palette; Okabe-Ito (colour-blind safe) is used
"""
import sys

MM_PER_IN = 25.4

# Okabe & Ito (2008); printed as the colour-blind palette in Nature's research figure guide.
OKABE_ITO = ['#E69F00', '#56B4E9', '#009E73', '#F0E442', '#0072B2', '#D55E00', '#CC79A7', '#000000']

# ggsci 'npg' nrc: from Nature Reviews Cancer figures. Lab default (nature_style.NPG).
NPG = ['#E64B35', '#4DBBD5', '#00A087', '#3C5488', '#F39B7F',
       '#8491B4', '#91D1C2', '#DC0000', '#7E6148', '#B09C85']
# ggsci 'aaas': from Science figures.
AAAS = ['#3B4992', '#EE0000', '#008B45', '#631879', '#008280',
        '#BB0021', '#5F559B', '#A20056', '#808180', '#1B1919']
# ggsci 'nejm': from NEJM figures.
NEJM = ['#BC3C29', '#0072B5', '#E18727', '#20854E', '#7876B1', '#6F99AD', '#FFDC91', '#EE4C97']
# ggsci 'lancet' lanonc: from Lancet Oncology figures.
LANCET = ['#00468B', '#ED0000', '#42B540', '#0099B4', '#925E9F',
          '#FDAF91', '#AD002A', '#ADB6B6', '#1B1919']

# width_mm: (single, double); None where the journal gives no fixed value.
# 'verified' marks specs checked on the publisher's page; others come from the lab's
# journal table (2026-12-04) and must be checked against the current author guide.
JOURNALS = {
    'nature':         dict(name='Nature (Nature Portfolio)', palette=NPG, alt=OKABE_ITO, provenance='derived (NPG, lab default); official alt Okabe-Ito',
                           width_mm=(89, 183), font='Arial/Helvetica 5-7 pt', dpi='300 halftone, 600 line/combination', color='RGB', verified=True),
    'science':        dict(name='Science (AAAS)', palette=AAAS, alt=OKABE_ITO, provenance='derived',
                           width_mm=(55, 120), font='Helvetica 6-8 pt', dpi='300 min', color='RGB', verified=False),
    'cell':           dict(name='Cell (Cell Press)', palette=OKABE_ITO, alt=None, provenance='fallback',
                           width_mm=(85, 174), font='Arial/Helvetica >=6 pt', dpi='300 halftone, 500 combination, 1000 line', color='RGB', verified=False),
    'pnas':           dict(name='PNAS', palette=OKABE_ITO, alt=None, provenance='fallback',
                           width_mm=(87, 178), font='sans-serif 6-12 pt', dpi='300 halftone, 600-1200 line', color='RGB or CMYK', verified=False),
    'lancet':         dict(name='The Lancet', palette=LANCET, alt=OKABE_ITO, provenance='derived',
                           width_mm=(None, None), font='sans-serif, legible at reduction', dpi='300 min', color='RGB', verified=False),
    'nejm':           dict(name='NEJM', palette=NEJM, alt=OKABE_ITO, provenance='derived',
                           width_mm=(None, None), font='sans-serif, consistent', dpi='300 min', color='RGB', verified=False),
    'ieee':           dict(name='IEEE Transactions', palette=OKABE_ITO, alt=None, provenance='fallback; must read in grayscale',
                           width_mm=(88.9, 181.9), font='Times/Helvetica/Arial 8-10 pt', dpi='300 colour/grey, 600 line', color='RGB', verified=False),
    'elsevier':       dict(name='Elsevier journals', palette=OKABE_ITO, alt=None, provenance='fallback; Elsevier advises blue-orange/blue-red, no red-green',
                           width_mm=(90, 190), font='Arial/Helvetica/Times', dpi='300 halftone, 500 combination, 1000 line', color='RGB', verified=False),
    'plos':           dict(name='PLOS ONE', palette=OKABE_ITO, alt=None, provenance='fallback',
                           width_mm=(132, 190.5), font='Arial/Times 8-12 pt', dpi='300-600', color='RGB', verified=False),
    'acs':            dict(name='ACS journals', palette=OKABE_ITO, alt=None, provenance='fallback',
                           width_mm=(83, 178), font='Arial/Helvetica >=4.5 pt', dpi='300 colour, 600 combination, 1200 line', color='RGB', verified=False),
    'advmat':         dict(name='Advanced Materials (Wiley)', palette=OKABE_ITO, alt=None, provenance='fallback',
                           width_mm=(85, 175), font='Arial/Helvetica >=7 pt', dpi='300 halftone, 600 combination, 1200 line', color='RGB', verified=False),
    'bioinformatics': dict(name='Bioinformatics (OUP)', palette=OKABE_ITO, alt=None, provenance='fallback',
                           width_mm=(86, 178), font='sans-serif >=6 pt', dpi='300 halftone, 600 line', color='RGB', verified=False),
}

# Continuous scales: not journal specific.
SEQUENTIAL = 'viridis'      # or 'cividis' (identical for colour-blind readers)
DIVERGING = 'RdBu_r'        # centre on zero


def palette(journal, n=None, alt=False):
    """Hex list for a journal; alt=True gives the Okabe-Ito alternative where one exists."""
    j = JOURNALS[journal.lower()]
    cols = (j['alt'] or j['palette']) if alt else j['palette']
    if n is not None and n > len(cols):
        raise ValueError(f"{journal}: palette has {len(cols)} colours, {n} requested; merge categories or use alt")
    return list(cols if n is None else cols[:n])


def use(journal, n=None, alt=False):
    """Set seaborn palette and the matplotlib colour cycle; return the hex list."""
    import seaborn as sns
    import matplotlib as mpl
    cols = palette(journal, n, alt)
    sns.set_palette(cols)
    mpl.rcParams['axes.prop_cycle'] = mpl.cycler(color=cols)
    return cols


def size(journal, width='single', height_mm=60):
    """(width_in, height_in) at final print size."""
    single, double = JOURNALS[journal.lower()]['width_mm']
    w = single if width == 'single' else double if width == 'double' else float(width)
    if w is None:
        raise ValueError(f"{journal}: no fixed column width; check the journal's guide and pass width in mm")
    return w / MM_PER_IN, height_mm / MM_PER_IN


if __name__ == '__main__':
    for key, j in JOURNALS.items():
        print(f"{key:15s} {j['provenance']:55s} {' '.join(j['palette'])}")
    sys.exit(0)
