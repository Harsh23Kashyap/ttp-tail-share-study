# Protocol: where the probabilistic TTP's error reduction lives

## Status at registration

UNRUN; locally frozen on 2026-12-06 by `prt seal`. The baseline and the power check ran on the development slice only.

## Question

On a held-out Puffer day, is the probabilistic TTP's MSE advantage over the point-estimate TTP (Yan et al., NSDI 2020, Figure 7) concentrated on slow chunks, or spread across all chunks?

## Hypothesis

H-tail: chunks with actual transmission time at least 2 s carry more than half of the summed point-minus-probabilistic squared-error reduction. Mechanism: the median of the most likely bin cannot represent a right-skewed transmission time; the bin expectation can.

## Data

Public Puffer data release (https://storage.googleapis.com/puffer-data-release/), files video_sent and video_acked. Training day 2019-11-04T11_2019-11-05T11 (sha256 in FEASIBILITY.md). Evaluation day 2019-11-11T11_2019-11-12T11, one week later, not downloaded before the seal; its sha256 values are recorded by the runner.

## Evaluation cohort

Rule fixed now: from the evaluation day, draw 3,000 sessions with numpy seed 1, keep chunks with 8 prior chunks in the same stream, and keep sessions whose MD5 hash mod 100 is 80 or more (the same 20% hash bucket used for testing on the development day). The development slice (training day, seed 0, same split) was used before the seal for the baseline and the power check; the evaluation day was not touched.

## Methods

src/ttp_lib.py: 22 inputs per chunk, log1p then standardised; MLPClassifier with two hidden layers of 64, 21 bins with the paper's edges, cross-entropy, Adam, batch 256, 30 epochs, seed 0. Probabilistic prediction is the expectation over bins using each bin's training median; point prediction is the median of the most probable bin. Trained on the training-day 80% bucket, applied to the evaluation cohort. Runner: scripts/run_extension.py (checks the seal, refuses to overwrite an existing output directory).

## Control

The point-estimate TTP: the same trained network, same inputs, same data; only the readout differs. This is the strongest equally informed control for the question. Harmonic mean, linear regression and TCP delivery rate are reported as secondary.

## Primary endpoint

Tail share = sum over chunks with actual time at least 2 s of (point squared error minus probabilistic squared error), divided by the same sum over all chunks. Numerical target for H-tail: 95% CI lower bound above 0.5.

## Analysis plan

- Independent unit: session. All intervals are session-bootstrap percentiles, 1,000 resamples, seed 0.
- Mechanism check: point-over-probabilistic MSE ratio on chunks under 2 s, session-bootstrap 95% CI.
- Reading: (a) tail share CI above 0.5 and non-tail ratio CI containing 1.0: gain is tail specific, H-tail and the mechanism supported. (b) Tail share CI above 0.5 and non-tail ratio CI above 1.0: H-tail holds numerically but the gain is broad; the mechanism is not supported. (c) Tail share CI below 0.5: H-tail refuted. (d) Tail share CI containing 0.5: inconclusive.
- Equivalence margin for a tie on the non-tail ratio: 0.95 to 1.05.
- Discriminating power (development slice, results/power-dev/power.json): at 236 to 237 test sessions the tail share was 0.80 (95% CI 0.70 to 0.88, half-width about 0.09) and the non-tail ratio 1.22 (CI 1.11 to 1.46). The paper's ordering (TTP < HM < delivery rate) was resolved with the HM ratio CI 1.65 to 15.19 excluding 1. Precision floor: tail share CI half-width at most 0.15. The 3,000-session draw clears it and is the smallest draw tried; no smaller draw was tested, so it is kept rather than reduced on a guess. No design change was needed.
- Minimum detectable effect: at the development half-width (0.09), a tail share of 0.59 or more is distinguishable from 0.5.
- Discordant-pair floor: at least 30 evaluation sessions with a nonzero reduction on tail chunks; below that, the result is inconclusive.
- Dev evidence already leans to reading (b); this is recorded before the seal.

## Secondary measures

MSE of all five predictors on the evaluation cohort; point-over-probabilistic and HM-over-probabilistic ratios with CIs; tail fraction of chunks. Their change from the development day is the one-week drift check.

## Costs

About 3 minutes wall clock on CPU per run (development run: 80 s training, about 2.5 minutes total), plus about 420 MB of download for the evaluation day into the shared cache.

## Rerun tolerance

A clean rerun with the same seeds must reproduce every MSE to 1e-9 relative (the development rerun matched exactly). Any larger difference is reported as a rerun failure.

## Failure handling

If the baseline ordering (TTP < HM < delivery rate) fails on the evaluation cohort, the primary endpoint is reported but not interpreted. A crashed or partial run keeps its output directory and log; a fix is written as AMENDMENT-1.md and run into a new directory.

## Validation scope

Validates only the offline h = 0 readout comparison at reduced scale on one evaluation day. Says nothing about lookahead steps 1 to 4, the paper's 62-input network, 14-day training, or deployed rebuffering.

## Unrun

- Evaluation-day download: `D=<workspace>/cache/datasets/puffer-data-release/2019-11-11T11_2019-11-12T11; mkdir -p $D && cd $D && for f in video_sent video_acked; do curl -sfO https://storage.googleapis.com/puffer-data-release/2019-11-11T11_2019-11-12T11/${f}_2019-11-11T11_2019-11-12T11.csv; done`
- Extension: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py`
- Clean rerun: same command with `--out results/extension-rerun`.
- Not run at all: the throughput-predictor variant and the four input ablations of Figure 7.
