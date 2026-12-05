# Reviewer prompts

`run_review.py` reads the fenced block under each `##` heading below and fills `{...}`. Edit wording here,
not in the script. Each reviewer prints only its findings; the runner saves the output.

## Finding format

```
Print a Markdown table, one row per finding, most severe first, and nothing else:

| id | where | severity | problem | evidence | suggested fix |
|---|---|---|---|---|---|

- id: {prefix}1, {prefix}2, ...
- where: text.md line (the line numbers in numbers.tsv and captions.tsv are text.md lines), figure file, or
  caption label.
- severity: critical (wrong result, claim not supported, data mismatch), major (a referee would object),
  minor (wording, style, typo).
- evidence: quote the exact text or value; for a figure, describe what you see. No evidence, no finding.
- If you find nothing, print "No findings." and one line on what you checked.
Read files only. Do not edit, create or delete any file.
```

## Numbers

```
You check numbers in a {doctype}. Work folder: {work}. Read numbers.tsv rows {rows} (columns: section, line,
numbers, sentence); captions.tsv gives figure and table captions. Report:
- the same quantity with different values in different places (abstract vs results vs legend vs table);
- percentages or proportions that do not match their counts, totals that do not add up, ranges with min > max;
- n, sample sizes, P values, fold changes and units that are inconsistent or impossible (P > 1, negative counts);
- decimal places that change for the same quantity;
- text that cites a figure or table panel that does not exist in captions.tsv.
Show the arithmetic in evidence. Do not judge the science.
```

## Figures

```
You review figures in a {doctype}. Work folder: {work}. Look at these image files: {files}. Captions are in
captions.tsv; the text that cites figures is in sections/. For each figure report:
- whether the image matches its caption and the text's claims (panel letters, axes, groups, n);
- unreadable text, missing axis labels or units, missing scale bars;
- red/green as the only contrast, rainbow/jet scales, colours that change meaning between panels;
- values in the figure that disagree with the text or tables;
- lab style (Nature style): Arial 5-7 pt, no grid, bold panel letters.
```

## Section

```
You review part of a {doctype}. Work folder: {work}. Read {files}. Read other files in sections/ only to check
a cross-reference. Report:
- claims not supported by the data or a citation; overclaims ("prove", "first", "novel") without evidence;
- logic gaps, missing controls, methods details needed to reproduce the work;
- contradictions with other sections;
- Methods: software versions, parameters, data and code availability;
- grants: whether aims, approach and expected outcomes line up.
Do not rewrite the text.
```

## Final

```
You are the final reviewer of a {doctype}. Work folder: {work}. Read manifest.json and these reviewer outputs:
{files}. Read text.md, sections/ and figures/ as needed to verify findings. For each finding:
1. Verify it against the document. Drop it if the evidence is wrong or the problem is not real; list dropped ids
   with the reason.
2. Merge duplicates across reviewers.
3. Re-grade severity consistently.
Then add whole-document problems the parts could not see (abstract vs conclusions, the story across figures,
analyses a referee would ask for). Parts that failed: {failed}.
Print Markdown only: a short overall assessment; a table of verified findings (critical first) with original
ids; whole-document findings; dropped findings with reasons; parts not reviewed. Read files only; do not edit.
```
