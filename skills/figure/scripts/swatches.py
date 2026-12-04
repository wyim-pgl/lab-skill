"""Draw every journal palette as swatches, as seen normally and in greyscale.

    python swatches.py <out_dir>      -> <out_dir>/journal_palettes.png and .pdf

Greyscale uses luminance (0.299 R + 0.587 G + 0.114 B): colours with close grey values
cannot be told apart in a black-and-white print or by some colour-blind readers.
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb

sys.path.insert(0, str(Path(__file__).resolve().parent))
import journal_palettes as jp  # noqa: E402


def grey(hex_colour):
    r, g, b = to_rgb(hex_colour)
    y = 0.299 * r + 0.587 * g + 0.114 * b
    return (y, y, y)


def main(out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    rows = [('okabe_ito', 'Okabe-Ito (Nature guide; fallback)', jp.OKABE_ITO)]
    rows += [(k, f"{j['name']} - {j['provenance'].split(';')[0]}", j['palette'])
             for k, j in jp.JOURNALS.items() if j['palette'] is not jp.OKABE_ITO]
    fig, axes = plt.subplots(len(rows), 2, figsize=(183 / 25.4, 0.42 * len(rows) + 0.3))
    for (key, label, cols), (ax_c, ax_g) in zip(rows, axes):
        for i, c in enumerate(cols):
            ax_c.add_patch(plt.Rectangle((i, 0), 0.95, 1, color=c))
            ax_c.text(i + 0.47, -0.25, c.upper(), ha='center', va='top', fontsize=4)
            ax_g.add_patch(plt.Rectangle((i, 0), 0.95, 1, color=grey(c)))
        for ax in (ax_c, ax_g):
            ax.set_xlim(0, 10)
            ax.set_ylim(-0.7, 1)
            ax.axis('off')
        ax_c.set_title(label, fontsize=6, loc='left', pad=2)
        ax_g.set_title('greyscale', fontsize=6, loc='left', pad=2)
    fig.tight_layout()
    for ext in ('png', 'pdf'):
        fig.savefig(out / f'journal_palettes.{ext}', dpi=300, metadata={'Creator': None, 'Producer': None} if ext == 'pdf' else None)
    print(out / 'journal_palettes.png')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
