# Findings

Paper: Yan et al., "Learning in situ: a randomized experiment in video streaming", NSDI 2020, Figure 7 (transmission-time predictor, TTP). Question asked here: on a held-out Puffer day, is the probabilistic TTP's error reduction over the point-estimate TTP concentrated on slow chunks, or spread across all chunks?

## Primary result

On the evaluation day (2019-11-11T11 to 2019-11-12T11), chunks with an actual transmission time of at least 2 s carry 0.786 of the summed point-minus-probabilistic squared-error reduction (session-bootstrap 95% CI 0.690 to 0.862, 372 test sessions, 708,775 test chunks). These slow chunks are 3.85% of test chunks. The CI lower bound is above 0.5, so the pre-registered numerical target for the tail hypothesis is met.

The control is the point-estimate TTP: the same trained network, inputs and data, with only the readout changed. Over all 708,775 test chunks its MSE is 0.1612 s squared against 0.1346 for the probabilistic TTP, a ratio of 1.197 (CI 1.150 to 1.266, 372 sessions).

The mechanism check did not support the stated mechanism. On chunks under 2 s the point-over-probabilistic MSE ratio is 1.208 (CI 1.141 to 1.278, 369 sessions), above 1.0 and outside the 0.95 to 1.05 tie margin. Under the pre-registered reading (b), most of the summed reduction sits in the tail because tail errors are large in seconds, but the probabilistic readout also wins on fast chunks. The gain is broad, not tail specific. The development slice pointed the same way, and that was written into the protocol before the seal.

Discordant-pair floor: 192 of 372 test sessions have a nonzero summed tail reduction, above the floor of 30. The independent validator computed this count post hoc. The sealed runner does not output it.

## Baseline (precondition)

The paper's ordering held on the evaluation day. MSE in s squared over 708,775 chunks: probabilistic TTP 0.1346, point-estimate TTP 0.1612, linear regression 0.1844, harmonic mean 0.3373, TCP delivery rate 414.1. The harmonic-mean ratio to the TTP is 2.506 (CI 2.002 to 3.238, 372 sessions). Figure 7 prints no values, so this is an ordering match at reduced scale, not a match to bar heights. Our delivery-rate MSE is about ten times the paper's visual read of 35 to 40. One possible cause is that we use the tcp_info delivery rate at send time without filtering zero-history chunks. We did not check this.

## Checks

- Separately implemented local validation: a validator that does not import the runner rebuilt both cohorts from the raw CSVs and retrained the network from the protocol text. All 39 checks passed (reported values within 1e-9 relative, counts exact). It rejected 4 of 4 corruption tests.
- Clean rerun: 34 of 34 compared fields matched within 1e-9 relative.

## What failed or is unexplained

- The protocol's 2 s tail mechanism (the most likely bin's median cannot represent a right-skewed time) is not supported. See the non-tail ratio above.
- Divide-by-zero and overflow warnings appear in the prediction matmul, in both the runner and the validator. All five MSEs are finite over 708,775 chunks. Not investigated.
- The download was 777 MB, against the protocol's estimate of about 420 MB.

## Limits

- Lookahead step h = 0 only, 22 inputs instead of the paper's 62, one training day instead of 14, 30 epochs of Adam instead of 500 of SGD, a 3,000-session draw, one evaluation day.
- Offline prediction error only. This says nothing about deployed rebuffering or video quality.
- The paper states no train/test split. Ours is an MD5 hash split of session ids, 80 to 20.

## Unrun

- Figure 7's throughput-predictor variant and four input ablations: not implemented, no command exists.
- Lookahead steps 1 to 4 and the full 62-input network: not implemented.
