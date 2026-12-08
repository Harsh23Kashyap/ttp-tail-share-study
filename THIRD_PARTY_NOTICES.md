# Third-party notices

## Unslop (design review checklist)

The site's visual review used the Unslop skill and its list of signs (references/signs.md) by Damir Sokolovsky, commit 620163e, licensed CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). No Unslop text or code is copied into the site; website/UNSLOP_REVIEW.md records the review against its checklist.

## Puffer code

The Puffer repository (github.com/StanfordSNR/puffer at commit 82e6206) has no license file. None of its code is copied into this package; the transmission-time predictor was reimplemented from the paper's description.

## Site build tools

The site is built with Vite and TypeScript (MIT and Apache-2.0 licenses), installed from npm as development dependencies and not shipped in the built pages.

## Python packages

numpy 2.2.6, pandas 2.2.3 and scikit-learn 1.6.1 (BSD-3-Clause) and pytest 8.3.5 (MIT) are installed by uv from environment/uv.lock. None of their code is copied into this package.

## Puffer data

The Puffer data release (storage.googleapis.com/puffer-data-release) states no license that we found. No CSV is included; results/ holds only aggregate metrics computed from it.
