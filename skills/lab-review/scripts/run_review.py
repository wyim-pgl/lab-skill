"""Run a lab review with Claude Code, Codex or Gemini (agy): parts in parallel, then the top model.

    python run_review.py <work_dir> --engine claude|codex|agy [--doctype manuscript] [--jobs 4]
                         [--step plan|parts|final|all] [--dry-run]

<work_dir> is the folder made by prepare_review.py (review_rounds/<round>_lab-review_<date>/).
Writes, inside <work_dir>:
  parts.json                          the plan: one entry per part with tier, files, prompt, output
  findings_<part>.<model>.md          each reviewer's findings
  FINAL.<model>.md                    the top model's verified review
  log.md                              who reviewed what, with which model, how long, and failures
Models per tier come from ../references/models.json. Prompts come from ../references/prompts.md.
Nested Claude runs disable hooks (no Slack alerts, no indexing of the work folder).
"""
import argparse
import csv
import datetime
import json
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
NUM_ROWS = 150          # numbers.tsv rows per fast-model part
FIGS_PER_PART = 3
SMALL_SECTION = 1500    # characters; smaller sections are batched
SECTION_BATCH = 3
SKIP_SECTIONS = re.compile(r'^(references|bibliography|literature cited|acknowledg)', re.I)
IMAGE = re.compile(r'\.(png|jpe?g|gif|tiff?|bmp|webp)$', re.I)
TIMEOUT = 3600


def load_prompts():
    text = (SKILL / 'references' / 'prompts.md').read_text(encoding='utf-8')
    out = {}
    for m in re.finditer(r'^## (\w+)[^\n]*\n.*?```\n(.*?)```', text, re.S | re.M):
        out[m.group(1).lower()] = m.group(2).strip()
    missing = {'finding', 'numbers', 'figures', 'section', 'final'} - set(out)
    if missing:
        raise SystemExit(f'prompts.md lacks blocks: {sorted(missing)}')
    return out


def load_models(engine):
    models = json.loads((SKILL / 'references' / 'models.json').read_text())
    if engine not in models:
        raise SystemExit(f'unknown engine {engine}; models.json has {[k for k in models if not k.startswith("_")]}')
    return models[engine]


def plan(work, doctype, prompts):
    man = json.loads((work / 'manifest.json').read_text())
    parts = []

    def add(pid, tier, kind, files, extra, prefix):
        body = prompts[kind].format(doctype=doctype, work=work, files=', '.join(files), **extra)
        fmt = prompts['finding'].format(prefix=prefix)
        parts.append({'id': pid, 'tier': tier, 'kind': kind, 'files': files,
                      'images': [f for f in files if IMAGE.search(f)], 'prompt': body + '\n\n' + fmt})

    rows = sum(1 for _ in csv.reader((work / 'numbers.tsv').open(), delimiter='\t')) - 1
    for i, start in enumerate(range(1, rows + 1, NUM_ROWS), 1):
        end = min(start + NUM_ROWS - 1, rows)
        add(f'numbers_{i:02d}', 'fast', 'numbers', ['numbers.tsv'], {'rows': f'{start}-{end}'}, f'N{i}.')
    figs = [f for f in man['figures'] if IMAGE.search(f)]
    for i, k in enumerate(range(0, len(figs), FIGS_PER_PART), 1):
        add(f'figures_{i:02d}', 'vision', 'figures', figs[k:k + FIGS_PER_PART], {}, f'F{i}.')
    batch, n = [], 0
    secs = [s for s in man['sections'] if not SKIP_SECTIONS.match(s['title'])]
    for j, s in enumerate(secs):
        batch.append(s['file'])
        last = j == len(secs) - 1
        if s['chars'] >= SMALL_SECTION or len(batch) == SECTION_BATCH or last:
            n += 1
            add(f'section_{n:02d}', 'text', 'section', batch, {}, f'S{n}.')
            batch = []
    return parts


def command(engine, model, part, work, out):
    if engine == 'claude':
        return ['claude', '-p', '--model', model, '--settings', '{"disableAllHooks": true}',
                '--allowedTools', 'Read,Grep,Glob', '--add-dir', str(work)], None
    if engine == 'codex':
        cmd = ['codex', 'exec', '-m', model, '-s', 'read-only', '-C', str(work), '--skip-git-repo-check',
               '--ephemeral', '-o', str(out)]
        for img in part.get('images', []):
            cmd += ['-i', str(work / img)]
        return cmd + ['-'], out
    if engine == 'agy':
        # plan mode only writes an implementation plan; default mode reads files, prompts forbid edits
        return ['agy', '--model', model, '--add-dir', str(work), '-p', part['prompt']], None
    raise SystemExit(engine)


def run_part(engine, models, part, work, dry):
    model = models[part['tier']]
    out = work / f"findings_{part['id']}.{model}.md" if part['kind'] != 'final' else work / f'FINAL.{model}.md'
    cmd, file_out = command(engine, model, part, work, out)
    t0 = time.time()
    if dry:
        return {**part, 'model': model, 'output': out.name, 'status': 'dry-run', 'seconds': 0, 'cmd': cmd[:6]}
    env = {**os.environ, 'CLAUDE_SLACK_NOTIFY_OFF': '1', 'CLAUDE_RESUME_HOOK': '1'}
    stdin = None if engine == 'agy' else part['prompt']
    try:
        r = subprocess.run(cmd, input=stdin, capture_output=True, text=True, cwd=work, env=env, timeout=TIMEOUT)
        text = out.read_text() if file_out and out.exists() else r.stdout
        ok = r.returncode == 0 and text.strip()
        if not file_out or not out.exists():
            out.write_text(text if ok else f'FAILED (exit {r.returncode})\n\n{r.stderr[-3000:]}\n')
        status = 'ok' if ok else f'failed (exit {r.returncode})'
    except subprocess.TimeoutExpired:
        out.write_text(f'FAILED: timeout after {TIMEOUT} s\n')
        status = 'timeout'
    return {**part, 'model': model, 'output': out.name, 'status': status, 'seconds': round(time.time() - t0)}


def write_log(work, engine, results):
    lines = [f'# lab-review log ({engine}, {datetime.datetime.now():%Y-%m-%d %H:%M})', '',
             '| part | tier | model | files | status | seconds | output |', '|---|---|---|---|---|---|---|']
    for r in results:
        files = ', '.join(r['files'])[:80]
        lines.append(f"| {r['id']} | {r['tier']} | {r['model']} | {files} | {r['status']} | {r['seconds']} | {r['output']} |")
    log = work / 'log.md'
    old = log.read_text() + '\n' if log.exists() else ''
    log.write_text(old + '\n'.join(lines) + '\n')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('work_dir')
    ap.add_argument('--engine', required=True, choices=['claude', 'codex', 'agy'])
    ap.add_argument('--doctype', default='manuscript')
    ap.add_argument('--jobs', type=int, default=4)
    ap.add_argument('--step', default='all', choices=['plan', 'parts', 'final', 'all'])
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    work = Path(a.work_dir).resolve()
    prompts, models = load_prompts(), load_models(a.engine)
    parts_file = work / 'parts.json'
    if a.step in ('plan', 'all') or not parts_file.exists():
        parts = plan(work, a.doctype, prompts)
        parts_file.write_text(json.dumps(parts, indent=1, ensure_ascii=False))
        print(f'{len(parts)} parts planned -> {parts_file}')
    parts = json.loads(parts_file.read_text())
    results = []
    had_graft = (work / 'graft').exists()
    if a.step in ('parts', 'all'):
        with ThreadPoolExecutor(a.jobs) as ex:
            results = list(ex.map(lambda p: run_part(a.engine, models, p, work, a.dry_run), parts))
        for r in results:
            print(f"{r['id']:14s} {r['model']:26s} {r['status']}")
    if a.step in ('final', 'all'):
        outs = sorted(p.name for p in work.glob('findings_*.md'))
        failed = [p.name for p in work.glob('findings_*.md') if p.read_text().startswith('FAILED')]
        final = {'id': 'final', 'tier': 'top', 'kind': 'final', 'files': outs, 'images': [],
                 'prompt': prompts['final'].format(doctype=a.doctype, work=work, files=', '.join(outs),
                                                   failed=', '.join(failed) or 'none')}
        r = run_part(a.engine, models, final, work, a.dry_run)
        results.append(r)
        print(f"final          {r['model']:26s} {r['status']} -> {r['output']}")
    if not had_graft and (work / 'graft').is_dir():
        # a code-index hook in the nested CLI session indexed the round folder; it is not review output
        import shutil
        shutil.rmtree(work / 'graft')
    if results and not a.dry_run:
        write_log(work, a.engine, results)
    return 0 if all(r['status'] in ('ok', 'dry-run') for r in results) else 1


if __name__ == '__main__':
    sys.exit(main())
