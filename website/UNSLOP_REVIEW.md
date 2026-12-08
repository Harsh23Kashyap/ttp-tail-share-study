# Unslop review

Checklist: Unslop by Damir Sokolovsky, references/signs.md (CC BY 4.0, commit 620163e). Screenshots looked at as images: qa/screenshots/desktop-home.png, qa/screenshots/tablet-text-200.png, qa/screenshots/phone-text-250.png (3 of 3 allowed).

## Signs found and fixed

- Visuals: the first build drew chart labels as SVG text at a fixed pixel size, so at 250% text they stayed small and the QA squeeze check flagged them. Labels moved out of the SVG into page text that scales with the reader's setting.
- Copy: the chart note read "(95% CI 0.690 to 0.862, bracket)", which does not say what the bracket is. Reworded to "the bracket marks the 95% CI".
- Spacing: rem-based page and card padding took most of a 390 px phone width at 250% text, leaving a column a few words wide. Padding now uses a clamped pixel value.
- Type: the long word "probabilistic" in the heading overflowed the phone width at 250% text. Headings may now break and hyphenate.

## Signs checked and not present

- Surfaces and color: no gradients, glows, blobs or glass cards. One accent (#006d5b, dark #5cc4a9) appears on the slow-chunk segments, the selected predictor, links and focus rings.
- Type: heading weight 500, no uppercase tracked labels, no italic emphasis, every number in Menlo with tabular figures.
- Icons: none used; no emoji.
- Copy: no greeting, no exclamation marks, no hype words; each claim sits under a heading naming its setting (held-out day, all chunks; held-out day, chunks under 2 s).
- Components: one chart with one highlight color and a neutral track; no badges, no pill buttons.
- Hero: an asymmetric split (text left, chunk ribbon right) with one action, "Compare predictors".
- Motion: one user-started, finite playback of three steps using opacity only; hidden under reduced motion; pauses on a hidden tab.

## Redaction

No model-generated or scraped text is shown. The Puffer tables used hold numeric chunk records and session ids; the site shows neither ids nor free text, so nothing needed redaction. The Sources disclosure states this.

## Result

QA after these fixes: 39 of 39 checks passed (qa/qa-report.json); earlier failing reports are in qa/history/.
