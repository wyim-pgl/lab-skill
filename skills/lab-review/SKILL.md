---
name: lab-review
description: Use when the user asks to review a lab manuscript, grant proposal or report (DOCX, PDF or Markdown) - 랩리뷰, 원고 리뷰, 논문 검토, 숫자 체크, 그림 검토. Works from Claude Code, Codex and Gemini (agy). Splits the document into numbers, figures and sections, gives each part to a subagent on the right model tier (fastest model for number checks, an image-reading model for figures, one subagent per section), then the top model (Fable, GPT-6.2-Astra or Gemini 4 Hydrogen) verifies and merges everything into one final review saved under review_rounds/.
---

# Lab review

Review a lab document in parts, each on the model tier that fits the job, then verify everything with the top
model. Review only: do not edit the document unless the user asks after reading the review.

## Model tiers

From `references/models.json` (edit there; checked 2026-12-05):

| Tier | Job | Claude Code | Codex | Gemini (agy) |
|---|---|---|---|---|
| fast | number checks | `haiku` | `gpt-6-luna` | `gemini-4-hydrogen-low` |
| vision | figures (reads images) | `sonnet` | `gpt-6.1-terra` | `gemini-4-hydrogen-medium` |
| text | one section per subagent | `sonnet` | `gpt-6.2-sol` | `gemini-4-hydrogen-medium` |
| top | final review | `fable` | `gpt-6.2-astra` | `gemini-4-hydrogen-xhigh` |

## 1. Prepare

1. Check what is installed: `pandoc` (DOCX/MD) or poppler `pdftotext`/`pdftoppm` (PDF), and the CLI of the engine
   you will use (`claude`, `codex`, `agy`). If the lab wiki is available, the figure check follows
   `paper-format/FIGURE_STYLE_NATURE.md`.
2. Run `python3 <skill>/scripts/prepare_review.py <document> [--round v0.8]`. It makes
   `<document folder>/review_rounds/<round>_lab-review_<yyyy-mm-dd>/` (the lab's `review_rounds` convention)
   with `text.md`, `sections/`, `numbers.tsv`, `captions.tsv`, `figures/` and `manifest.json`. Pass a folder as
   the second argument to save elsewhere. Read the manifest; fix the split by hand if a section was missed (PDF
   headings are guessed).
3. Tell the user the plan in one short list: parts, number of subagents, model per part.

## 2. Run the parts and the final review

Same command in every tool; pick the engine you are running in (or another one you have):

```bash
python3 <skill>/scripts/run_review.py <round_dir> --engine claude   # or codex, agy
python3 <skill>/scripts/run_review.py <round_dir> --engine codex --dry-run   # show the plan only
```

It plans the parts (numbers in chunks of 150 rows on the fast model, 1-3 figures per vision part, one section
per text part with short sections batched by 3, References skipped), runs them in parallel through the
engine's own CLI (`claude -p`, `codex exec`, `agy -p`), then gives every findings file to the top model. Output in
the round folder:

- `findings_<part>.<model>.md` - each reviewer's findings table
- `FINAL.<model>.md` - the top model's review: verified findings, merged duplicates, re-graded severity,
  whole-document problems, dropped findings with reasons, parts not reviewed
- `parts.json` (plan, prompts) and `log.md` (part, tier, model, status, seconds)

Notes:
- In Claude Code you may instead launch the parts with the Agent tool (`model` per tier above) using the prompts
  in `references/prompts.md`; save outputs with the same file names so the final step can find them.
- `--step parts` / `--step final` rerun one stage. A failed part is listed in `log.md` and passed to the final
  reviewer as not reviewed; split it smaller and rerun rather than reporting it as reviewed.
- Running two engines into the same round folder is allowed (cross-model review): the final step reads every
  `findings_*.md`.
- Kimi has a short context; if used, give it one section or one chunk per call.

## 3. Report

Give the user: the overall assessment, the critical and major findings with location, counts per part, what was
dropped, anything not reviewed, and the web link of `FINAL.<model>.md` (commit and push first when the round
folder is in a GitHub repository) or its full path. Write the report in the user's language.

## Checks

`python3 -m unittest discover -s <skill>/scripts`.
