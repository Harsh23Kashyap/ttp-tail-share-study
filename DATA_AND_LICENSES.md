# Data and licenses

## Data used

- Puffer public data release, bucket https://storage.googleapis.com/puffer-data-release/. Two days, two files each (video_sent and video_acked):
  - Training and development day 2019-11-04T11_2019-11-05T11: video_sent 262,340,420 bytes (sha256 cf7d14b49da39c3d693225fc0c6b5cbd5e142ea8aa5c58ef944ba1dffa4bb7a6), video_acked 161,218,940 bytes (sha256 38c54e1256ed5316aea772de5d36e79613012ab8a82a33f5bb1a761d2eff9af7).
  - Evaluation day 2019-11-11T11_2019-11-12T11: video_sent about 480 MB, video_acked about 297 MB; sha256 values are in results/extension/metrics.json under input_sha256.
- License: the data release states no license that we found. This package does not copy or redistribute any CSV. It keeps only aggregate metrics computed from them (results/) and the download commands (environment/README.md).

## Code

- Our code (src/, scripts/, tests/, validate/, website/ source): MIT, see LICENSE.
- Puffer source (github.com/StanfordSNR/puffer at 82e6206): no license file. It was read for reference only and none of it is in this package. The transmission-time predictor in src/ttp_lib.py is a reimplementation from the paper's text.
- Python dependencies (pinned in environment/uv.lock): numpy 2.2.6 (BSD-3-Clause), pandas 2.2.3 (BSD-3-Clause), scikit-learn 1.6.1 (BSD-3-Clause), pytest 8.3.5 (MIT). Installed by uv, not vendored.
- Site build tools: Vite (MIT) and TypeScript (Apache-2.0), development dependencies only.

## Paper

Yan et al., "Learning in situ: a randomized experiment in video streaming", NSDI 2020. The paper PDF is not part of this package; the site and README cite it by title and venue.
