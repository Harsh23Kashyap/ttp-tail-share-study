# scripts

- run_baseline.py: baseline on the development day (results/baseline-dev).
- power_dev.py: discriminating-power check on the development slice (results/power-dev).
- run_extension.py: the sealed extension run on the evaluation day; checks the seal and refuses to overwrite. `--out results/extension-rerun` gives the clean rerun.
- common.py: shared paths. The Puffer data location is the constant CACHE.
- receipt_wrap.py: wraps one command and keeps a gzip receipt; added after the seal and not part of the sealed method.
- run_extension_amended.py: AMENDMENT-1 launcher. Runs the sealed run_extension.py unchanged with the data folder from PUFFER_DIR and the toolkit at ../../toolkit; added after the seal.

All but receipt_wrap.py and run_extension_amended.py are sealed in results/freeze.json.
