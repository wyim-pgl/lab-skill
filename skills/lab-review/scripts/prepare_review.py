"""Split a document into review parts: sections, numbers and figures.

    python prepare_review.py <document.docx|.pdf|.md> [work_dir] [--round v0.8]

Default work_dir: <document folder>/review_rounds/[<round>_]lab-review_<yyyy-mm-dd>/ (the lab's
review_rounds convention). Writes to work_dir:
  text.md              full text (pandoc for DOCX/MD, pdftotext for PDF)
  sections/NN_slug.md  one file per top-level section
  numbers.tsv          every sentence that contains a number: section, line, numbers, sentence
  figures/             DOCX: embedded images; PDF: one PNG per page (page-NNN.png, 150 dpi)
  captions.tsv         figure/table captions found in the text
  manifest.json        what was made, for the review plan
Needs pandoc (DOCX/MD) or poppler pdftotext/pdftoppm (PDF).
"""
import csv
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

SECTION_WORDS = ('abstract', 'summary', 'introduction', 'background', 'results', 'discussion', 'conclusion',
                 'conclusions', 'methods', 'materials and methods', 'references', 'acknowledgements',
                 'acknowledgments', 'supplementary', 'specific aims', 'research strategy', 'significance',
                 'innovation', 'approach', 'data availability', 'figure legends')
NUMBER = re.compile(r'(?<![\w.])[-−+]?\d[\d,]*(?:\.\d+)?(?:\s?[%×])?(?:\s?[x×]\s?10\^?[-−]?\d+)?')
CAPTION = re.compile(r'^\s*\**\s*((?:Supplementary |Extended Data )?(?:Fig(?:ure)?|Table)\.?\s*S?\d+[a-z]?)\b[.:|]?\s*(.*)', re.I)


def run(cmd):
    subprocess.run(cmd, check=True, capture_output=True, text=True)


def to_text(src, work):
    out = work / 'text.md'
    figs = work / 'figures'
    figs.mkdir(parents=True, exist_ok=True)
    suffix = src.suffix.lower()
    if suffix == '.pdf':
        run(['pdftotext', '-layout', str(src), str(out)])
        run(['pdftoppm', '-r', '150', '-png', str(src), str(figs / 'page')])
    elif suffix in ('.docx', '.md', '.markdown'):
        fmt = 'docx' if suffix == '.docx' else 'markdown'
        run(['pandoc', '-f', fmt, '-t', 'gfm', '--wrap=none', f'--extract-media={figs}', '-o', str(out), str(src)])
    else:
        raise SystemExit(f'unsupported file type: {src.suffix} (use .docx, .pdf or .md)')
    return out.read_text(encoding='utf-8', errors='replace')


def is_heading(line):
    s = line.strip()
    if re.match(r'^#{1,2}\s+\S', s):
        return re.sub(r'^#+\s*', '', s).strip('* ')
    bare = re.sub(r'^[\d.IVX]+\s+', '', s).strip('*: ').lower()
    if bare in SECTION_WORDS and len(s) < 60:
        return s.strip('*: ')
    return None


def split_sections(text):
    sections, title, buf, start = [], 'front matter', [], 1
    for i, line in enumerate(text.splitlines(), 1):
        h = is_heading(line)
        if h:
            if any(x.strip() for x in buf):
                sections.append((title, start, buf))
            title, buf, start = h, [line], i
        else:
            buf.append(line)
    if any(x.strip() for x in buf):
        sections.append((title, start, buf))
    return sections


def slug(s):
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')[:40] or 'section'


def sentences(lines, start):
    for k, line in enumerate(lines):
        for sent in re.split(r'(?<=[.;!?])\s+(?=[A-Z(])', line.strip()):
            if sent:
                yield start + k, sent


def main(src, work):
    src, work = Path(src), Path(work)
    if work.exists() and any(work.iterdir()):
        raise SystemExit(f'{work} is not empty; choose a new work dir')
    work.mkdir(parents=True, exist_ok=True)
    text = to_text(src, work)
    sec_dir = work / 'sections'
    sec_dir.mkdir()
    secs = split_sections(text)
    manifest = {'source': str(src), 'sections': [], 'figures': [], 'numbers': 0, 'captions': 0}
    with open(work / 'numbers.tsv', 'w', newline='') as nf, open(work / 'captions.tsv', 'w', newline='') as cf:
        nw, cw = csv.writer(nf, delimiter='\t'), csv.writer(cf, delimiter='\t')
        nw.writerow(['section', 'line', 'numbers', 'sentence'])
        cw.writerow(['section', 'line', 'label', 'caption'])
        for n, (title, start, lines) in enumerate(secs, 1):
            name = f'{n:02d}_{slug(title)}.md'
            (sec_dir / name).write_text('\n'.join(lines) + '\n', encoding='utf-8')
            manifest['sections'].append({'file': f'sections/{name}', 'title': title, 'line': start,
                                         'chars': sum(len(x) + 1 for x in lines)})
            for k, line in enumerate(lines):
                m = CAPTION.match(line)
                if m:
                    cw.writerow([title, start + k, m.group(1), m.group(2)[:300]])
                    manifest['captions'] += 1
            for ln, sent in sentences(lines, start):
                nums = [x.strip() for x in NUMBER.findall(sent)]
                if nums:
                    nw.writerow([title, ln, ' | '.join(nums), sent[:600]])
                    manifest['numbers'] += 1
    manifest['figures'] = sorted(str(p.relative_to(work)) for p in (work / 'figures').rglob('*') if p.is_file())
    (work / 'manifest.json').write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding='utf-8')
    print(f"{len(manifest['sections'])} sections, {manifest['numbers']} number sentences, "
          f"{len(manifest['figures'])} figure files, {manifest['captions']} captions -> {work}")


def default_work(src, round_name=None):
    import datetime
    tag = f"{round_name}_" if round_name else ''
    return Path(src).resolve().parent / 'review_rounds' / f"{tag}lab-review_{datetime.date.today():%Y-%m-%d}"


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('document')
    ap.add_argument('work_dir', nargs='?')
    ap.add_argument('--round', help='round or manuscript version, e.g. v0.8')
    a = ap.parse_args()
    for tool in ('pandoc', 'pdftotext', 'pdftoppm'):
        if shutil.which(tool) is None:
            print(f'warning: {tool} not found', file=sys.stderr)
    main(a.document, a.work_dir or default_work(a.document, a.round))
