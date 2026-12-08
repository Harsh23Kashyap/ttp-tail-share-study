# Baseline fidelity

## Reported

Yan et al., NSDI 2020, Section 4.6 and Figure 7 (PDF page 9, printed page 502): mean squared error of transmission-time prediction for each predictor variant, on a log2 axis from 0.125 to 32. No values are printed. Visual reads from a 300 dpi render, approximate: probabilistic TTP about 0.13, point-estimate TTP about 0.2, linear regression about 0.2, harmonic mean (HM) about 2, TCP delivery rate about 35 to 40. The paper's training and test split and sample counts are not stated. The authors release no TTP outputs, logs or checkpoints in the data release, so this baseline is a smallest-run check of the ordering, not a replay.

## Ours

- Data: one public Puffer day, 2019-11-04T11 to 2019-11-05T11 (video_sent and video_acked; sha256 in FEASIBILITY.md). A random draw of 3,000 sessions (seed 0) is the development slice. Sessions are split 80 to 20 by an MD5 hash of the session id; the 20% holds the test chunks.
- Lookahead step h = 0 only (the paper trains five networks, h = 0 to 4).
- Inputs: 22 per chunk (8 past sizes, 8 past transmission times, 5 tcp_info fields, proposed size), not the paper's 62. Inputs are log1p then standardised.
- Training: scikit-learn MLPClassifier, two hidden layers of 64, 21-bin softmax with cross-entropy, Adam, batch 256, 30 epochs, seed 0. The paper uses SGD, batch 32, 500 epochs, 14 days of data with recency weighting.
- Variants run: probabilistic TTP, point-estimate TTP, linear regression on raw seconds, harmonic mean of the past 5 throughputs, TCP delivery rate. Not run: the chunk-size-agnostic throughput predictor and the four input ablations.

## Tolerance

Stated before the run. Bar heights are not compared because the paper prints none and the setting differs. The baseline passes if all three hold on the development test chunks:
1. Ordering: MSE(probabilistic TTP) < MSE(harmonic mean) < MSE(TCP delivery rate).
2. Probabilistic TTP is no worse than point-estimate TTP and no worse than linear regression (ratio of their MSE to the TTP's at least 1.0).
3. The gap between TTP and TCP delivery rate is at least a factor of 10 (the paper's is about 270 by visual read).
A pass on 1 and 3 with a failure on 2 is recorded as a partial match.

## Verdict

Filled after the run, below.

Run: results/baseline-dev/metrics.json (actual local execution, 2026-12-06, about 2.5 minutes wall clock including CSV parsing). Development test slice: 338,276 chunks from 237 sessions; training: 1,429,623 chunks.

| Predictor | MSE (s squared) | Ratio to probabilistic TTP |
|---|---|---|
| Probabilistic TTP | 0.143 | 1.00 |
| Point-estimate TTP | 0.175 | 1.22 (session bootstrap 95% CI 1.14 to 1.37) |
| Linear regression | 0.239 | 1.68 |
| Harmonic mean | 1.127 | 7.90 (CI 1.65 to 15.19) |
| TCP delivery rate | 402.6 | about 2,820 |

- Criterion 1 holds: 0.143 < 1.127 < 402.6.
- Criterion 2 holds: point-estimate 1.22 and linear regression 1.68 times the TTP's MSE.
- Criterion 3 holds: the gap to TCP delivery rate is about 2,820 times, above the factor of 10 floor. Our delivery-rate MSE (402.6) is about ten times the paper's visual read (35 to 40); a likely cause is that we use the tcp_info delivery rate at send time without filtering zero-history chunks, not checked.
- Linear regression raised numpy overflow warnings in the prediction matmul; its MSE is finite over all 338,276 chunks.
- A second run of the same slice (results/power-dev/power.json) reproduced the probabilistic and point-estimate MSE values exactly.

Verdict: within tolerance on all three criteria. This is an ordering match at reduced scale, not a match to bar heights.
