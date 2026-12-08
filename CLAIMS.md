# Claims

Every sentence and number intended for the site or the email. Evidence paths are relative to the package root; metrics.json values were recomputed by the validator (results/extension-validation.json).

## C1

On a held-out Puffer day, chunks taking at least 2 s carry 0.786 of the probabilistic TTP's squared-error reduction over the point-estimate TTP (95% CI 0.690 to 0.862, 372 sessions, 708,775 chunks), while being 3.85% of chunks.

- Label: separately implemented local validation
- Evidence: results/extension/metrics.json#/primary/tail_share_of_reduction, results/extension/metrics.json#/primary/tail_share_ci95, results/extension/metrics.json#/primary/tail_fraction_of_chunks, results/extension-validation.json#/recomputed/n_sessions
- Display values: 2, 0.786, 95, 0.690, 0.862, 372, 708,775, 3.85

## C2

The control, the same network read out as a point estimate, has MSE 0.1612 s squared against 0.1346 for the probabilistic readout, a ratio of 1.197 (95% CI 1.150 to 1.266, 372 sessions).

- Label: separately implemented local validation
- Evidence: results/extension/metrics.json#/mse/ttp_point_estimate/mse, results/extension/metrics.json#/mse/ttp_probabilistic/mse, results/extension/metrics.json#/primary/point_over_prob
- Display values: 0.1612, 0.1346, 1.197, 95, 1.150, 1.266, 372

## C3

On chunks under 2 s the point-over-probabilistic MSE ratio is 1.208 (95% CI 1.141 to 1.278, 369 sessions), outside the 0.95 to 1.05 tie margin, so the gain is broad and the tail mechanism is not supported.

- Label: separately implemented local validation
- Evidence: results/extension/metrics.json#/primary/mechanism_check_nontail_point_over_prob, PROTOCOL.md
- Display values: 2, 1.208, 95, 1.141, 1.278, 369, 0.95, 1.05

## C4

The paper's ordering held on the evaluation day: MSE 0.1346 for the probabilistic TTP, 0.1612 point estimate, 0.1844 linear regression, 0.3373 harmonic mean and 414.1 TCP delivery rate, over 708,775 chunks.

- Label: separately implemented local validation
- Evidence: results/extension/metrics.json#/mse
- Display values: 0.1346, 0.1612, 0.1844, 0.3373, 414.1, 708,775

## C5

The harmonic mean's MSE is 2.506 times the probabilistic TTP's (95% CI 2.002 to 3.238, 372 sessions).

- Label: separately implemented local validation
- Evidence: results/extension/metrics.json#/primary/hm_over_prob
- Display values: 2.506, 95, 2.002, 3.238, 372

## C6

192 of 372 test sessions have a nonzero summed tail reduction, above the pre-registered floor of 30; this count was computed post hoc by the validator, not by the sealed runner.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/recomputed/tail_sessions_with_nonzero_gain, PROTOCOL.md
- Display values: 192, 372, 30

## C7

An independent validator passed 39 of 39 checks and rejected 4 of 4 corruption tests.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/checks, results/extension-validation.json#/corruption_tests
- Display values: 39, 4

## C8

A clean rerun matched 34 of 34 compared fields within 1e-9 relative.

- Label: clean rerun
- Evidence: results/rerun.json
- Display values: 34, 1e-9

## C9

Scope: lookahead step 0 only, 22 inputs instead of 62, one training day instead of 14, a 3,000-session draw and one evaluation day; offline prediction error only.

- Label: actual local execution
- Evidence: PROTOCOL.md, BASELINE_FIDELITY.md, results/extension/metrics.json#/args
- Display values: 0, 22, 62, 14, 3,000

## C10

Not run: Figure 7's throughput-predictor variant, its four input ablations, and lookahead steps 1 to 4.

- Label: unrun
- Evidence: PROTOCOL.md
- Display values: 7, 1, 4
