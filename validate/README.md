# validate

- validate_extension.py: a separate implementation that does not import src/ or scripts/. It rebuilds both cohorts from the raw CSVs, retrains the network from the PROTOCOL.md text, recomputes every reported number and runs 4 corruption tests. Output: results/extension-validation.json.
- compare_rerun.py: compares results/extension-rerun with results/extension under the 1e-9 relative rule. Output: results/rerun.json.

validate_extension.py reads the raw Puffer CSVs from PUFFER_DIR (default ../../cache/datasets/puffer-data-release relative to the package; AMENDMENT-1.md). compare_rerun.py reads only saved results.
