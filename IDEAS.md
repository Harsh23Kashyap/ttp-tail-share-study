# Ideas

## Candidates

1. Where the probabilistic gain lives: split the point-minus-probabilistic squared-error reduction into chunks with actual transmission time at least 2 s and the rest, with session-bootstrap intervals, on a held-out later day.
2. Temporal holdout: train on 2019-11-04 and test on a day one week later, to see whether the 1.22 times point-over-probabilistic ratio and the HM gap hold under one week of drift. Folded into candidate 1 as a secondary measure, since the evaluation day is one week later.

## Novelty check

Not searched (quick depth). Closest paper met in the reading: Yan et al. (NSDI 2020) itself, Section 4.6 and Figure 7, which reports the aggregate MSE only.

## Chosen hypothesis

Candidate 1. Mechanism: a point estimate (median of the most likely bin) cannot represent the right-skewed transmission-time distribution of slow chunks, while the expectation over bins can. If that is the mechanism, the gain should be concentrated on slow chunks.

- H-tail: chunks with actual transmission time at least 2 s carry more than half of the summed squared-error reduction (tail share > 0.5).
- Mechanism check: the point-over-probabilistic MSE ratio on chunks under 2 s. A ratio interval containing 1.0 says the gain is tail specific; an interval above 1.0 says the gain is broad and the tail share only reflects that MSE is dominated by slow chunks.
- These outcomes are told apart by the two intervals together (see PROTOCOL.md). On the development slice the non-tail ratio was 1.22 (95% CI 1.11 to 1.46, 236 sessions), which leans toward the broad reading; that is recorded before the seal so the evaluation day is a confirmation, not a discovery.
