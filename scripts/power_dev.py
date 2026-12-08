"""Discriminating-power check on the development slice: session-bootstrap CI of the tail share at the dev cohort size."""
import os

import numpy as np
import pandas as pd

from common import PKG, T, day_paths, evaluate, write_json, sq

out_dir = os.path.join(PKG, "results/power-dev")
os.makedirs(out_dir, exist_ok=False)
sent, acked = day_paths("2019-11-04T11_2019-11-05T11")
train, test = T.session_split(T.build_features(T.load_chunks(sent, acked, max_sessions=3000, seed=0)))
res, preds, y = evaluate(train, test, 0, 30, lambda r: None)
red = sq(preds["ttp_point_estimate"], y) - sq(preds["ttp_probabilistic"], y)
tail = y >= 2.0
codes, uniq = pd.factorize(test["session_id"].to_numpy())
rng = np.random.default_rng(0)
shares = []
for _ in range(1000):
    w = np.bincount(rng.integers(0, len(uniq), len(uniq)), minlength=len(uniq))[codes]
    shares.append((w * red * tail).sum() / (w * red).sum())
nt = ~tail
write_json(os.path.join(out_dir, "power.json"), {
    "test_sessions": len(uniq), "test_chunks": int(len(y)),
    "tail_share": float(red[tail].sum() / red.sum()),
    "tail_share_ci95": [float(np.percentile(shares, 2.5)), float(np.percentile(shares, 97.5))],
    "nontail_point_over_prob": T.session_bootstrap_ratio(test["session_id"].to_numpy()[nt],
                                                         sq(preds["ttp_point_estimate"], y)[nt],
                                                         sq(preds["ttp_probabilistic"], y)[nt]),
    "mse": res})
