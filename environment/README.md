# Environment

1. Install uv (https://docs.astral.sh/uv/).
2. `cd environment && uv sync` installs the pinned set in uv.lock into environment/.venv (Python 3.12).
3. Download the two Puffer CSVs per day into `<cache>/datasets/puffer-data-release/<day>/`:
   `curl -sfO https://storage.googleapis.com/puffer-data-release/<day>/video_sent_<day>.csv` and the same for video_acked. Check sha256 against FEASIBILITY.md.
4. `environment/.venv/bin/python -m pytest -q tests`
5. Baseline: `environment/.venv/bin/python scripts/run_baseline.py --out results/<new-dir>`.

The cache path is set in scripts/common.py (CACHE). No credentials or network access are needed after the download.
