# UI spec: where the transmission-time predictor's gain sits

## Audience and job

A networking researcher, or the paper's own authors, opening the page once. The job: see in one screen what the paper's Figure 7 claimed, what we reran on one held-out Puffer day, and the one new question we asked (is the probabilistic TTP's advantage concentrated on slow chunks?). Then pick a predictor, check its error against the probabilistic TTP and export that comparison as a JSON record a script can verify.

## Research object and visual direction

The object is a stream of video chunks, each with a measured transmission time. Most chunks arrive in well under a second; a thin slice takes 2 s or more. The direction comes from a player's buffer bar: a long horizontal track with a short dark segment. The signature is the chunk ribbon: two stacked tracks of equal length. The upper track is all test chunks, with the slow 3.85% drawn as a narrow accent segment. The lower track is the summed squared-error reduction, where the same slow chunks take 0.786 of the length. The page is remembered by the slow-chunk segment growing from a sliver to most of the track.

Character: exact, unhurried, mechanical. World: a streaming player's progress bar and a network engineer's trace printout.

## Type pairing

- Headings: Rockwell (slab serif, the face of printed TV listings), fallback Georgia, serif. Weight 400 to 500 only.
- Text: Avenir Next, fallback Segoe UI, Helvetica Neue, sans-serif.
- Figures: Menlo with tabular figures for every number, fallback ui-monospace.
- Scale 1.25 from 16px; body measure capped at 68ch.

## Palette with contrast

Light: paper #f5f6f4, ink #1d2422, muted #4f5a56, rule #b9c1bd, accent #006d5b (buffer green), accent fill #cfe4dd. Dark: paper #141a18, ink #e4eae7, muted #a6b1ac, rule #4a5652, accent #5cc4a9. Every text and line pair is declared in palette.json and checked by `prt contrast`. Accent appears in three places only: the slow-chunk segments, the selected predictor, and focus rings.

## Spacing

4px base; steps 8, 16, 24, 32, 48. Section top margin 48, heading bottom margin 8, card padding 24, grid gap 24.

## Layout archetype

Buffer-track split. First screen: on wide screens, the question, the finding with its denominator and the control result sit on the left; the chunk ribbon with its single play control sits on the right. One action on the first screen: "Compare predictors" jumps to the bench. Below: the paper half (what it set out to do, the method in plain terms, what we reproduced and how close), then our half (the extension, the mechanism check under its own heading, the bench), then disclosures for methods and limits, evidence, sources and licenses. Narrow screens stack everything in one column.

## Signature visualisation

The chunk ribbon (one measured chart). Two SVG tracks with a viewBox, segments sized from claim C1 (3.85% of chunks; 0.786 of the reduction, with the 0.690 to 0.862 interval as a bracket on the lower track). Labels sit outside the bars as text, never inside thin segments. A table of the same three values follows the chart for screen readers.

## Control states

Buttons and the two predictor selectors: idle (hairline border), hover (paper step, inside a hover media query), focus (2px accent ring, 2px offset), pressed (aria-pressed true, accent fill), disabled (not used). Loading uses aria-busy on the status line; the error box explains the failure and offers Retry.

## Motion

One user-started playback on the ribbon: three steps (all chunks, slow chunks marked, reduction share), 900 ms each, then it stops. Pause button; a hidden tab pauses it. Under reduced motion the play control is hidden and the final state is shown. Only opacity and transform change.

## Copy tone

Plain and specific, numbers with denominators, sentence case, no exclamation marks. Each claim sits under a heading that names its setting (held-out day, all chunks; held-out day, chunks under 2 s). No model-generated or scraped text is shown; the Puffer data holds no free text, so nothing needed redaction.

## References used

1. Puffer's public site (puffer.stanford.edu): the player buffer bar informed the ribbon as a track with a short segment.
2. Figure 7 of the paper (bar chart of prediction MSE): informed keeping the bench to the same five predictors and naming them as the paper does.
3. Unslop by Damir Sokolovsky (signs.md): informed one accent used in few places, no uppercase tracked labels, weights 400 and 500, tabular figures.
4. Printed TV listings (slab headings over narrow columns): informed the Rockwell heading face.
