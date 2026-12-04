import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import journal_palettes as jp  # noqa: E402

HEX = re.compile(r'^#[0-9A-F]{6}$')


class JournalPalettesTest(unittest.TestCase):
    def test_every_palette_is_valid_hex(self):
        for key, j in jp.JOURNALS.items():
            for c in j['palette'] + (j['alt'] or []):
                self.assertRegex(c, HEX, key)

    def test_nature_alt_is_the_okabe_ito_palette_from_the_nature_guide(self):
        self.assertEqual(jp.palette('nature', alt=True)[:3], ['#E69F00', '#56B4E9', '#009E73'])

    def test_requesting_more_colours_than_the_palette_raises(self):
        with self.assertRaises(ValueError):
            jp.palette('nejm', n=9)

    def test_size_converts_column_width_mm_to_inches(self):
        w, h = jp.size('nature', 'single', 50.8)
        self.assertAlmostEqual(w, 89 / 25.4)
        self.assertAlmostEqual(h, 2.0)

    def test_size_raises_when_journal_has_no_fixed_width(self):
        with self.assertRaises(ValueError):
            jp.size('lancet')

    def test_r_file_has_same_values_as_python(self):
        r = (Path(__file__).parent / 'journal_palettes.R').read_text()
        for key in ('nature', 'science', 'nejm', 'lancet'):
            for c in jp.JOURNALS[key]['palette']:
                self.assertIn(f'"{c}"', r, key)


if __name__ == '__main__':
    unittest.main()
