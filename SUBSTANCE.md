# Substance

## What an expert learns

At reduced scale on a held-out Puffer day, the probabilistic TTP beats its own point-estimate readout on fast chunks too (non-tail MSE ratio 1.208, CI 1.141 to 1.278), so the 0.786 tail share of the summed reduction reflects large tail errors in seconds, not a gain unique to right-skewed slow chunks.

## Strongest objection

The setup is far from the paper's: 22 inputs instead of 62, one training day instead of 14, 30 Adam epochs instead of 500 SGD epochs, and lookahead step 0 only. A weaker network may have a worse most-likely-bin readout on fast chunks than the deployed TTP has, which would inflate the broad gain; the tail share also depends on the 2 s threshold, which was fixed once and not varied.

## Auditor verdict

Accept. All 10 claims in claims.json trace to results/extension/metrics.json, results/extension-validation.json, results/rerun.json or PROTOCOL.md, and the site text matches them. The finding is narrow but real: the pre-registered mechanism was tested and rejected on a held-out day (non-tail ratio 1.208, CI 1.141 to 1.278, 369 sessions), with an independent validator (39 of 39 checks, 4 of 4 corruptions rejected) and a matching clean rerun (34 of 34 fields). The strongest objection above stands and is disclosed on the site as scope (claim C9).
