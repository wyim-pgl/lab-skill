# Reviewer prompts

Fill `<...>` and pass each prompt to its own subagent. Every reviewer writes **only** its own output file and
returns one line: the file path and the number of findings. Reviewers read files; they do not edit the
document.

## Finding format (all reviewers)

Write a Markdown table, one row per finding, most severe first:

| id | where | severity | problem | evidence | suggested fix |
|---|---|---|---|---|---|

- `id`: `N1`, `F2`, `S3` ... (N = numbers, F = figures, S = sections). Number them in your own part only.
- `where`: section file and line, figure file, or caption label.
- `severity`: `critical` (wrong result, claim not supported, data mismatch), `major` (unclear or inconsistent
  enough that a referee would object), `minor` (wording, style, typo).
- `evidence`: quote the exact text or value; for a figure, describe what you see. No evidence, no finding.
- If you find nothing, write `No findings.` and what you checked.

## Numbers (fastest model)

```
You check numbers in a <manuscript|grant|report>. Read <work>/numbers.tsv rows <from>-<to>
(columns: section, line, numbers, sentence) and, for context, <work>/captions.tsv. Report:
- the same quantity given different values in different places (abstract vs results vs figure legend vs table);
- percentages or proportions that do not match their counts, totals that do not add up, ranges with min > max;
- n, sample sizes, P values, fold changes and units that are inconsistent or impossible (P > 1, negative counts);
- decimal places or significant figures that change for the same quantity;
- numbers in the text that refer to a figure/table panel that does not exist.
Do arithmetic explicitly and show it in `evidence`. Do not judge the science. Write <work>/review/numbers_<part>.md
using the finding format in <skill>/references/prompts.md.
```

## Figures (model that reads images)

```
You review figures in a <manuscript|grant|report>. Open these image files: <list>. Their captions are in
<work>/captions.tsv and the text that cites them is in <work>/sections/. For each figure report:
- whether the image matches its caption and the claims made about it in the text (panel letters, axes, groups, n);
- unreadable text (too small, overlapping), missing axis labels or units, missing scale bars;
- colour problems: red/green as the only contrast, rainbow/jet scales, colours that change meaning between panels;
- values visible in the figure that disagree with the text or tables;
- lab style (if <wiki>/paper-format/FIGURE_STYLE_NATURE.md exists): Arial 5-7 pt, no grid, panel letters.
Write <work>/review/figures_<part>.md using the finding format in <skill>/references/prompts.md.
```

## Section (one per section)

```
You review one section of a <manuscript|grant|report> on <topic>. Read <work>/sections/<file>. You may read
other sections only to check a cross-reference. Report:
- claims not supported by the data or by a citation; overclaims ("prove", "first", "novel") without evidence;
- logic gaps, missing controls or missing methods details needed to reproduce the work;
- contradictions with other sections you checked;
- for Methods: software versions, parameters, data and code availability;
- for a grant: whether aims, approach and expected outcomes line up.
Do not rewrite the section. Write <work>/review/section_<NN>.md using the finding format in
<skill>/references/prompts.md.
```

## Final review (top model)

```
You are the final reviewer. Read <work>/manifest.json, every file in <work>/review/, and the parts of
<work>/text.md and <work>/figures/ needed to verify findings. For each finding:
1. Verify it against the document. Drop it if the evidence is wrong or the problem is not real; keep a list of
   dropped ids with the reason.
2. Merge duplicates across reviewers (e.g. a number mismatch found by both numbers and section reviewers).
3. Re-grade severity consistently.
Then look for what the parts could not see: whole-document problems (abstract vs conclusions, the story across
figures, missing analyses a referee would ask for).
Write <work>/review/FINAL.md: a short overall assessment, then a table of verified findings (critical first) with
the original ids, then whole-document findings, then dropped findings with reasons, then which parts were
reviewed by which model and anything not reviewed.
```
