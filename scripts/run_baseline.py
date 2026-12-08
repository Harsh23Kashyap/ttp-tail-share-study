"""Baseline on the development slice (one day, session split). Runs before the seal; refuses to overwrite."""
import argparse
import os
import time

from common import PKG, T, day_paths, evaluate, integrity, write_json, sq

ap = argparse.ArgumentParser()
ap.add_argument("--day", default="2019-11-04T11_2019-11-05T11")
ap.add_argument("--max-sessions", type=int, default=3000)
ap.add_argument("--max-iter", type=int, default=30)
ap.add_argument("--seed", type=int, default=0)
ap.add_argument("--out", default="results/baseline-dev")
a = ap.parse_args()

out_dir = os.path.join(PKG, a.out)
os.makedirs(out_dir, exist_ok=False)
prog = os.path.join(out_dir, "progress.jsonl")


def log(rec):
    integrity.append_progress(prog, {"t": time.strftime("%H:%M:%S"), **rec})


sent, acked = day_paths(a.day)
df = T.load_chunks(sent, acked, max_sessions=a.max_sessions, seed=a.seed)
feat = T.build_features(df)
train, test = T.session_split(feat)
log({"event": "data", "chunks": len(feat), "train": len(train), "test": len(test),
     "test_sessions": int(test["session_id"].nunique())})
res, preds, y = evaluate(train, test, a.seed, a.max_iter, log)
p_err, pt_err = sq(preds["ttp_probabilistic"], y), sq(preds["ttp_point_estimate"], y)
hm_err = sq(preds["harmonic_mean"], y)
power = {
    "point_over_prob": T.session_bootstrap_ratio(test["session_id"].to_numpy(), pt_err, p_err),
    "hm_over_prob": T.session_bootstrap_ratio(test["session_id"].to_numpy(), hm_err, p_err),
    "tail_share_of_reduction": float((pt_err - p_err)[y >= 2.0].sum() / (pt_err - p_err).sum()),
    "tail_fraction_of_chunks": float((y >= 2.0).mean()),
}
write_json(os.path.join(out_dir, "metrics.json"), {"args": vars(a), "mse": res, "power": power,
                                                   "input_sha256": {p: integrity.sha256_file(p) for p in (sent, acked)}})
log({"event": "done"})
print(res, power)
