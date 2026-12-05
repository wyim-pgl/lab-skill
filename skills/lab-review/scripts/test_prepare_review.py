import csv
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / 'prepare_review.py'
DOC = """# Abstract

We sequenced 120 samples; 30 (25%) were resistant.

# Results

Of 120 samples, 31 were resistant (P = 0.003). See Figure 1.

![](fig1.png)

Figure 1. Resistance by group (n = 120).

# References

1. Smith 2020.
"""


def png(path):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(1, 1))
    ax.bar([0, 1], [30, 31])
    fig.savefig(path)
    plt.close(fig)


class PrepareReviewTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        (self.tmp / 'doc.md').write_text(DOC)
        png(self.tmp / 'fig1.png')

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def prepare(self, src):
        work = self.tmp / ('work_' + src.suffix[1:])
        subprocess.run([sys.executable, str(SCRIPT), str(src), str(work)], check=True, capture_output=True,
                       cwd=self.tmp)
        return work, json.loads((work / 'manifest.json').read_text())

    def test_markdown_is_split_into_sections_with_numbers_and_captions(self):
        work, man = self.prepare(self.tmp / 'doc.md')
        titles = [s['title'] for s in man['sections']]
        self.assertEqual(titles, ['Abstract', 'Results', 'References'])
        rows = list(csv.DictReader((work / 'numbers.tsv').read_text().splitlines(), delimiter='\t'))
        self.assertTrue(any('25%' in r['numbers'] and r['section'] == 'Abstract' for r in rows))
        self.assertTrue(any('31' in r['numbers'] and r['section'] == 'Results' for r in rows))
        caps = list(csv.DictReader((work / 'captions.tsv').read_text().splitlines(), delimiter='\t'))
        self.assertEqual([c['label'] for c in caps], ['Figure 1'])

    @unittest.skipUnless(shutil.which('pandoc'), 'pandoc not installed')
    def test_docx_images_are_extracted(self):
        docx = self.tmp / 'doc.docx'
        subprocess.run(['pandoc', 'doc.md', '-o', 'doc.docx'], check=True, cwd=self.tmp)
        work, man = self.prepare(docx)
        self.assertEqual(len(man['sections']), 3)
        self.assertTrue(any(f.endswith('.png') for f in man['figures']))

    @unittest.skipUnless(shutil.which('pdftotext') and shutil.which('pdftoppm'), 'poppler not installed')
    def test_pdf_headings_are_guessed_and_pages_rendered(self):
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        pdf = self.tmp / 'doc.pdf'
        fig = plt.figure(figsize=(8.5, 11))
        lines = ['Abstract', 'We sequenced 120 samples; 30 (25%) were resistant.', 'Results',
                 'Of 120 samples, 31 were resistant (P = 0.003).', 'Figure 1. Resistance by group (n = 120).']
        for i, t in enumerate(lines):
            fig.text(0.1, 0.9 - i * 0.05, t, fontsize=11)
        fig.savefig(pdf)
        plt.close(fig)
        work, man = self.prepare(pdf)
        self.assertEqual([s['title'] for s in man['sections']], ['Abstract', 'Results'])
        self.assertEqual(man['captions'], 1)
        self.assertTrue(any(f.startswith('figures/page') for f in man['figures']))

    def test_refuses_a_non_empty_work_dir(self):
        work = self.tmp / 'busy'
        work.mkdir()
        (work / 'x').write_text('keep')
        r = subprocess.run([sys.executable, str(SCRIPT), str(self.tmp / 'doc.md'), str(work)], capture_output=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual((work / 'x').read_text(), 'keep')


if __name__ == '__main__':
    unittest.main()
