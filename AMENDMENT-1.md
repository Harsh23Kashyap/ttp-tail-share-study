# AMENDMENT-1: portable data and toolkit paths

Date: 2026-12-06. Scope: file paths only. The method, cohort, seeds, endpoints, tolerances and every sealed file are unchanged.

## Problem

The sealed `scripts/common.py` sets two absolute paths from the original laptop: the toolkit folder on `sys.path` (line 10) and `CACHE`, the Puffer data folder (line 15). The unsealed `validate/validate_extension.py` set the same `CACHE`, `scripts/receipt_wrap.py` set the same toolkit path, and `validate/compare_rerun.py` wrote the package's absolute path into its command list. The optional reproduction steps in `codex-tasks.json` (download, fresh extension run) therefore worked only on that laptop.

## Change

1. New file `scripts/run_extension_amended.py` (not sealed). It puts the toolkit at `../../toolkit` relative to the package on `sys.path`, imports the sealed `common.py` unchanged, sets `common.CACHE` to `$PUFFER_DIR`, or to `../../cache/datasets/puffer-data-release` relative to the package when `PUFFER_DIR` is unset, then runs the sealed `scripts/run_extension.py` unchanged with the same arguments. On the original laptop the default resolves to the same folder as the sealed constant. The sealed line that adds the absolute toolkit path stays; on another machine that folder does not exist and Python skips it.
2. `validate/validate_extension.py`: `CACHE` now reads `$PUFFER_DIR` with the same package-relative default. No other line changed. sha256 before de3e4f7551bcc19304abd39f3afbf414a7bd46bb6e9c3392f3e0be321b17919e, after 4893a24e06f046d2c9b64e08f589961563fc9f2c02d5e6dd884a3ef96a1c53f8.
3. `scripts/receipt_wrap.py`: toolkit path now `../../toolkit` relative to the package. sha256 before f29dfa319fe7ea7a26a590d47c715c1b3d4b820693ebef1f1739b0e9258c169d, after c8c337767df496308d967eecba5da68747fae434945d69f1d37987ab8837bf0a.
4. `validate/compare_rerun.py`: the command text it writes is now the package-relative form. sha256 before 7e5b096fe17a46cebc43af71ee08a0adc13dc0932f08e8e7512b1381213392d2, after 1513543286fc372f5f3769ba1d52564bccacbacae90e18ac167840f62c4e4825. It opens `results/rerun.json` in exclusive mode, so it cannot overwrite the existing record; `results/rerun.json` keeps the absolute command as it was actually run.
5. `codex-tasks.json`: the download step and the fresh extension run use `PUFFER_DIR` with the package-relative default, and the fresh run calls `scripts/run_extension_amended.py`. A new optional validator step runs on the fresh output.

`scripts/run_extension_amended.py` sha256 180644be0a1797f2cc908cede54817b5bbc20757a9d14cd8cbbccecfd14ca783.

## Check

- `prt check-seal`: PASS after the change (results/freeze.json unchanged, 9 of 9 sealed files match).
- The launcher was run once from the package folder with `PUFFER_DIR` unset into the new folder `results/extension-amendment1` (under `prt heavy`, exit 0). All 30 compared fields of `mse`, `primary` and `input_sha256` matched `results/extension/metrics.json` within 1e-9 relative; differences none. Record: `results/amendment-1-launcher-check.json`. Its first write named the input_sha256 fields by absolute local path, which fails the public privacy scan; that file is kept unedited outside the public files and the record above names them by CSV file name, values unchanged.
- Not checked: a run on a second machine, where the absolute toolkit folder is absent. On this laptop both toolkit entries point at the same folder, so this run cannot show that the relative entry alone is enough.

## Effect on results

None. No reported number, claim or site text changes. `results/extension`, `results/extension-rerun`, `results/extension-validation.json` and `results/rerun.json` are not edited.
