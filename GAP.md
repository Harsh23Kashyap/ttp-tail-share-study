# Gap

## Demonstrated

Yan et al. (NSDI 2020) show on real Puffer chunk logs that a small neural network predicting a probability distribution over transmission time, given the chunk size and tcp_info, has lower prediction MSE than a point-estimate version, linear regression, a harmonic-mean throughput rule and the raw TCP delivery rate (Figure 7, Section 4.6). Training uses 14 days of data from every deployed scheme. The test split and sample counts are not stated, and no variance is reported for the bars. The deployed follow-ups (point-estimate Fugu rebuffered 5 times more over 39 stream-days; linear-regression Fugu 2.5 times more over 448 stream-days) suggest the probabilistic output matters in control.

## Reproducible here

The offline ablation on one public Puffer day at reduced scale: h = 0 only, 22 inputs, 30 epochs, 3,000 sampled sessions. The baseline in BASELINE_FIDELITY.md reproduced the ordering of 5 of the 10 Figure 7 variants. The randomized trial and the deployed variants are not reproducible on a laptop.

## Weakness

Figure 7 reports one MSE per predictor with no uncertainty and no breakdown by chunk type. MSE is dominated by large errors, so a probabilistic-over-point gain could come from a few slow chunks rather than better prediction on typical chunks. The paper does not say which.

## Prior work

The paper itself attributes the deployed rebuffering gap to the probabilistic output, which MPC uses to weigh stall risk, but does not decompose the offline MSE gain. A later search was not run (quick depth). Closest work met in the reading: the harmonic-mean throughput predictor of MPC (Yin et al., SIGCOMM 2015), used as a Figure 7 baseline.

## Outcomes

- Useful: a session-clustered decomposition that says whether the probabilistic gain lives in slow chunks (at least 2 s) or across all chunks, with a 95% interval narrow enough to tell the two apart.
- Tie: the interval for the non-slow-chunk ratio straddles 1.0 while the tail share interval straddles 0.5.
- Failure: the baseline ordering does not hold on the evaluation day, in which case the decomposition is not interpreted.
