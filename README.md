# Where does the probabilistic TTP win? A reduced-scale check on public Puffer data

An independent study of Yan et al., "Learning in situ: a randomized experiment in video streaming", NSDI 2020, Figure 7: the ablation of the transmission-time predictor (TTP) used by the Fugu bitrate controller.

## Question

On a held-out Puffer day, is the probabilistic TTP's error reduction over its own point-estimate readout concentrated on slow chunks (actual transmission time of at least 2 s), or spread across all chunks?

## Finding

- Slow chunks carry 0.786 of the summed point-minus-probabilistic squared-error reduction (session-bootstrap 95% CI 0.690 to 0.862, 372 test sessions, 708,775 test chunks). They are 3.85% of test chunks. The pre-registered target (CI lower bound above 0.5) is met.
- Control: the point-estimate TTP, the same trained network with only the readout changed. Its MSE is 0.1612 s squared against 0.1346 for the probabilistic TTP, a ratio of 1.197 (CI 1.150 to 1.266, 372 sessions).
- The proposed mechanism is not supported. On chunks under 2 s the point-over-probabilistic MSE ratio is 1.208 (CI 1.141 to 1.278, 369 sessions). The gain is broad; the tail share is large because tail errors are large in seconds.

Limit: this is a reduced setup (22 inputs instead of 62, one training day instead of 14, 30 Adam epochs, lookahead step 0, one evaluation day) and measures offline prediction error only, not rebuffering or video quality.

## What was reproduced, extended and built

- Reproduced (actual local execution): the paper's predictor ordering on the evaluation day. MSE over 708,775 chunks: probabilistic TTP 0.1346, point TTP 0.1612, linear regression 0.1844, harmonic mean 0.3373, TCP delivery rate 414.1. Figure 7 prints no values, so this is an ordering match, not a bar-height match. Our delivery-rate MSE is about ten times the paper's visual read; the cause was not checked.
- Extended and measured (locally frozen, then actual local execution): the tail-share question above, with the method sealed in results/freeze.json before the evaluation day was downloaded.
- Checked: a separately implemented local validation passed 39 of 39 checks and rejected 4 of 4 corruption tests; a clean rerun matched 34 of 34 fields within 1e-9 relative.
- Application: the site's predictor bench lets a reader pick one of 4 predictors, compare it with the probabilistic TTP, open the evidence for that number and export the comparison as JSON, which website/tools/check_export.py verifies.

## Run it

1. Environment: install uv, then `cd environment && uv sync` (Python 3.12, pins in uv.lock).
2. Data: follow environment/README.md to download the two Puffer days. Set PUFFER_DIR to the folder holding the two days (default ../../cache/datasets/puffer-data-release relative to this folder) and run scripts/run_extension_amended.py, which runs the sealed scripts/run_extension.py with that data folder; see AMENDMENT-1.md.
3. Tests: `environment/.venv/bin/python -B -m pytest -q tests` (6 tests).
4. Extension: `environment/.venv/bin/python scripts/run_extension.py` (writes results/extension; refuses to overwrite). Clean rerun: add `--out results/extension-rerun`.
5. Validator: `environment/.venv/bin/python validate/validate_extension.py`, then `environment/.venv/bin/python validate/compare_rerun.py`.
6. Site: `cd website && npm ci && npm run build && npm run check`, then `npm run preview` (127.0.0.1).

## Evidence labels

Baseline and extension: actual local execution. Method: locally frozen. Validator: separately implemented local validation. Rerun: clean rerun. Site: locally QA checked. Hosting: awaiting deployment. Throughput-predictor variant, four input ablations, lookahead steps 1 to 4 and the 62-input network: unrun.

## Licenses and credits

Our code is MIT (LICENSE). Puffer data and code carry no license we found; neither is copied here (DATA_AND_LICENSES.md, THIRD_PARTY_NOTICES.md).

Built by Harsh Kashyap. Not affiliated with or endorsed by the paper's authors or Stanford University.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
