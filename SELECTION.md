# Paper selection

Quick depth: 2 candidates shortlisted, the first that passed the gate was taken. No survey of the full publication list.

## Candidate 1: Learning in situ: a randomized experiment in video streaming

- Venue and year: USENIX NSDI 2020 (NSDI Community Award 2020; Applied Networking Research Prize 2021, per the CV)
- Authors: Francis Y. Yan, Hudson Ayers, Chenzhi Zhu (Tsinghua University), Sadjad Fouladi, James Hong, Keyi Zhang, Philip Levis, Keith Winstein (Stanford University). Winstein is last author. Authorship and affiliations read from page 1 of the USENIX PDF.
- Open-access URL: https://www.usenix.org/conference/nsdi20/presentation/yan (PDF https://www.usenix.org/system/files/nsdi20-paper-yan.pdf)
- Code: https://github.com/StanfordSNR/puffer at commit 82e62062abe69cb38b56978a6e9a1e32c2fe6e5e. No LICENSE or COPYING file at the repository root, and no license header found outside third_party/. Treated as unlicensed: read only in private/, never copied; the predictor is reimplemented from the paper's description.
- Data: Puffer public data release (daily CSVs of video_sent, video_acked, client_buffer, video_size, ssim), described at https://puffer.stanford.edu/data-description/ and served from the public bucket puffer-data-release. No license is stated on the description page; the page says the data is published "for the research community to investigate". One day checked (2019-11-04T11 to 2019-11-05T11): video_sent 48 MB, video_acked 16 MB.
- Result to reproduce: Figure 7, the ablation of Fugu's Transmission Time Predictor (TTP). Prediction error (MSE of transmission time) for the probabilistic TTP against a point-estimate TTP, a chunk-size-agnostic throughput predictor, linear regression, harmonic mean of past throughput and raw TCP delivery rate, plus input ablations (no history, no delivery rate, no RTT, no CWND or packets in flight). This is an offline, trace-driven supervised-learning experiment. The paper's headline result (the randomized trial of 637,189 streams on live users) cannot be reproduced on a laptop and is not claimed.

Feasibility gate:
- Authorship: pass (last author, Stanford affiliation on the paper).
- Access: pass (USENIX open access PDF, downloaded, sha256 fef39daaeb88baa7449dcf856a42985107358826308408e052cfbf06522a5338).
- Artifact: partial. Code is unlicensed, so the TTP (a 62-input, two 64-unit hidden layers, 21-bin output MLP) is reimplemented in Python with numpy and PyTorch or scikit-learn from pip. No compile-from-source toolchain is needed for this path.
- Data: pass with caveat. Public, no live network probing, about 64 MB per day for the two files needed. No stated license, recorded as such.
- Compute fit: pass. Estimate: download and parse one to two days of CSVs plus train 6 to 11 small MLPs on CPU, under 15 minutes per run, so a run plus its clean rerun fits in about 30 minutes. This is an estimate, not a measured time.
- Scale: the paper trains on 14 days of data with 500 epochs on a 48-core server (about 6 hours). The local run uses one or two days and fewer epochs. The ordering of predictors in Figure 7 spans more than two orders of magnitude (TTP near 0.13 against TCP delivery rate near 35), so the main gaps should still show at reduced scale; the small gaps among input ablations may not.
- Gate result: PASS for the Figure 7 ablation at reduced scale.

Substance scores:
- Scientific value 24 of 30: the claim that predicting transmission time from chunk size and tcp_info beats throughput-based prediction is central to why Fugu worked; checking it on public data is useful.
- Centrality 23 of 25: Puffer and Fugu are named on his homepage as research that found broader use.
- Headroom 15 of 20: the Figure 7 bars have no printed values, the paper reports no variance for them, and later days of data can test whether the ordering holds.
- Scale invariance 10 of 15: large gaps likely hold at one day of data; small input-ablation gaps are uncertain.
- Application and fit 8 of 10: matches the field hint (trace-driven ABR work on released Puffer traces, Python, no live probing).
- Total: 80 of 100.

## Candidate 2: Pantheon: the training ground for Internet congestion-control research

- Venue and year: USENIX ATC 2018 (USENIX ATC Best Paper Award 2018, per the CV dated May 1, 2026)
- Authors as listed in the CV: F. Yan, J. Ma, G. Hill, D. Raghavan, R. Wahby, P. Levis and K. Winstein; Winstein last. Affiliations not checked against the paper PDF in this stage.
- Code: https://github.com/StanfordSNR/pantheon. License not read in this stage.
- Feasibility gate: not evaluated in full, because candidate 1 passed first. From the paper's known design it depends on mahimahi network emulation (Linux only) and builds many congestion-control schemes from source, which conflicts with the CPU-only Apple laptop and the no-compile preference.
- Gate result: not needed; recorded as likely FAIL on toolchain, unverified.

## Chosen paper

Chosen paper: Learning in situ: a randomized experiment in video streaming (NSDI 2020). Reproduction target: the Figure 7 TTP ablation on public Puffer data, at reduced scale. It won because it was the first candidate to pass the gate, it fits the field hint, and its primary local experiment needs only pip packages and about 64 MB of public data per day.
