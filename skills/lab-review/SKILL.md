---
name: lab-review
description: Use when the user asks to review a lab manuscript, grant proposal or report (DOCX, PDF or Markdown) - 랩리뷰, 원고 리뷰, 논문 검토, 숫자 체크, 그림 검토. Splits the document into numbers, figures and sections, delegates each part to a subagent on the right model tier (fastest model for number checks, an image-reading model for figures, one subagent per section), then has the top model verify and merge everything into one final review.
---

# Lab review

Review a lab document in parts, each on the model that fits the job, then verify everything with the top model.
Review only: do not edit the document unless the user asks after reading the review.

## 1. Prepare

1. Check what is installed: `pandoc` (DOCX/MD) or poppler `pdftotext`/`pdftoppm` (PDF), and whether subagents
   are available in this tool. If the lab wiki is available, note `paper-format/FIGURE_STYLE_NATURE.md` and
   `paper-format/LAB_DOCX_STYLE.md` for the figure and style checks.
2. Work directory: `<repo>/mydocs/feedback/review-<yyyymmdd>-<doc>/` when the project has `mydocs/`, otherwise
   `review-<yyyymmdd>-<doc>/` next to the document. Never inside the document's own source folder of figures.
3. Run `python3 <skill>/scripts/prepare_review.py <document> <work>`. It writes `text.md`, `sections/`,
   `numbers.tsv`, `captions.tsv`, `figures/` and `manifest.json`. Read the manifest, and fix the split by hand
   if a section was missed (PDF headings are guessed).
4. Tell the user the plan in one short list: parts, subagent count and model per part.

## 2. Delegate (parallel)

Create `<work>/review/`. Launch the parts below in one message so they run in parallel. Prompts and the
finding format are in `references/prompts.md`; give each subagent its exact files, not the whole document.

| Part | Model tier | Claude Code `model` | Split |
|---|---|---|---|
| numbers | fastest | `haiku` | `numbers.tsv` in chunks of about 150 rows |
| figures | reads images | `sonnet` | 1-3 figure files (or PDF pages with figures) per subagent |
| sections | strong text model | `sonnet` (or agent type `paper-scientific-critic` when installed) | one subagent per section; skip References |
| final | top model | `opus`, or this session if it already runs the top model | one, after all parts finish |

- Every section can be delegated; short sections may be batched (2-3 per subagent) to save cost.
- Codex: use its subagent feature if available with the matching models from the user's config; otherwise run
  the parts in sequence in this session and say that model tiers could not be separated.
- Kimi has a short context: give it at most one section or one chunk per call.
- A part that fails or times out is split smaller and rerun; never report it as reviewed.

## 3. Final review

When every part has returned, run the final prompt (references/prompts.md) on the top model. It verifies each
finding against the document, drops false ones with a reason, merges duplicates, re-grades severity, adds
whole-document problems, and writes `<work>/review/FINAL.md`.

## 4. Report

Give the user: the overall assessment, the critical and major findings (with location), counts per part, what
was dropped, anything not reviewed, and the path or web link of `FINAL.md` (commit and push first when the work
dir is in a GitHub repository). Write the report in the user's language.

## Checks

`python3 -m unittest discover -s <skill>/scripts`.
