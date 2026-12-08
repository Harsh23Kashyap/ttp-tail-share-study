# Feasibility

## Tools
- Python 3.12.13 (uv-managed CPython), uv 0.11.31 (Homebrew), macOS on Apple silicon, CPU only.
- numpy 2.2.6, pandas 2.2.3, scikit-learn 1.6.1, scipy 1.18.1, pytest 8.3.5; full pins in environment/uv.lock.

## Install commands used
```
cd environment && uv lock && uv sync
```

## Inputs (pinned)
Stored in the shared cache (each over 100 MB), outside the package: cache/datasets/puffer-data-release/2019-11-04T11_2019-11-05T11/
- video_sent_2019-11-04T11_2019-11-05T11.csv, 262,340,420 bytes, sha256 cf7d14b49da39c3d693225fc0c6b5cbd5e142ea8aa5c58ef944ba1dffa4bb7a6
- video_acked_2019-11-04T11_2019-11-05T11.csv, 161,218,940 bytes, sha256 38c54e1256ed5316aea772de5d36e79613012ab8a82a33f5bb1a761d2eff9af7
- Source: https://storage.googleapis.com/puffer-data-release/2019-11-04T11_2019-11-05T11/ (the bucket listing reports smaller sizes, 48,068,008 and 16,354,111 bytes, which look like compressed transfer sizes; the files on disk are the sizes above).
- Evaluation day 2019-11-11T11_2019-11-12T11: not downloaded before the seal (see PROTOCOL.md, Unrun).

## Preflight
- tests/test_ttp_lib.py: 6 of 6 passed (actual local execution).
- Baseline on the development slice: about 2.5 minutes wall clock, 80 s of which is TTP training; peak memory not measured.
- Upstream code (github.com/StanfordSNR/puffer@82e6206) is unlicensed and is not used; src/ttp_lib.py is written from the paper.
