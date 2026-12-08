"""Sealed extension run on the evaluation cohort. Checks the seal and refuses to overwrite results."""
import argparse
import os
import sys
import time

import numpy as np

from common import PKG, T, day_paths, evaluate, integrity, write_json, sq

ap = argparse.ArgumentParser()
ap.add_argument("--train-day", default="2019-11-04T11_2019-11-05T11")
ap.add_argument("--eval-day", default="2019-11-11T11_2019-11-12T11")
ap.add_argument("--max-sessions", type=int, default=3000)
ap.add_argument("--max-iter", type=int, default=30)
ap.add_argument("--seed", type=int, default=0)
ap.add_argument("--out", default="results/extension")
ap.add_argument("--tail", type=float, default=2.0)
a = ap.parse_args()

broken = integrity.check_seal(PKG)
if broken:
    sys.exit(f"seal check failed: {broken}")
out_dir = os.path.join(PKG, a.out)
os.makedirs(out_dir, exist_ok=False)
prog = os.path.join(out_dir, "progress.jsonl")


def log(rec):
    integrity.append_progress(prog, {"t": time.strftime("%H:%M:%S"), **rec})


tr_sent, tr_acked = day_paths(a.train_day)
ev_sent, ev_acked = day_paths(a.eval_day)
train, _ = T.session_split(T.build_features(T.load_chunks(tr_sent, tr_acked, a.max_sessions, a.seed)))
_, test = T.session_split(T.build_features(T.load_chunks(ev_sent, ev_acked, a.max_sessions, a.seed + 1)))
log({"event": "data", "train": len(train), "test": len(test), "test_sessions": int(test["session_id"].nunique())})
res, preds, y = evaluate(train, test, a.seed, a.max_iter, log)
s = test["session_id"].to_numpy()
p_err, pt_err = sq(preds["ttp_probabilistic"], y), sq(preds["ttp_point_estimate"], y)
red = pt_err - p_err
tail = y >= a.tail
codes, uniq = __import__("pandas").factorize(s)
rng = np.random.default_rng(a.seed)
shares = []
for _ in range(1000):
    pick = rng.integers(0, len(uniq), len(uniq))
    w = np.bincount(pick, minlength=len(uniq))[codes]
    shares.append((w * red * tail).sum() / (w * red).sum())
primary = {
    "tail_share_of_reduction": float(red[tail].sum() / red.sum()),
    "tail_share_ci95": [float(np.percentile(shares, 2.5)), float(np.percentile(shares, 97.5))],
    "tail_fraction_of_chunks": float(tail.mean()),
    "point_over_prob": T.session_bootstrap_ratio(s, pt_err, p_err),
    "hm_over_prob": T.session_bootstrap_ratio(s, sq(preds["harmonic_mean"], y), p_err),
    "mechanism_check_nontail_point_over_prob": T.session_bootstrap_ratio(s[~tail], pt_err[~tail], p_err[~tail]),
}
write_json(os.path.join(out_dir, "metrics.json"), {"args": vars(a), "mse": res, "primary": primary,
           "input_sha256": {p: integrity.sha256_file(p) for p in (tr_sent, tr_acked, ev_sent, ev_acked)}})
log({"event": "done"})
print(res, primary)
