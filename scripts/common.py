import json
import os
import sys
import time

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, "../../toolkit")

import ttp_lib as T  # noqa: E402
from prt import integrity  # noqa: E402

CACHE = "../../cache/datasets/puffer-data-release"


def day_paths(day):
    d = os.path.join(CACHE, day)
    return os.path.join(d, f"video_sent_{day}.csv"), os.path.join(d, f"video_acked_{day}.csv")


def evaluate(train, test, seed, max_iter, log):
    x_tr, _ = T.feature_matrix(train)
    x_te, _ = T.feature_matrix(test)
    y_tr, y_te = train["trans_time"].to_numpy(), test["trans_time"].to_numpy()
    t0 = time.time()
    ttp = T.TTP(seed=seed, max_iter=max_iter).fit(x_tr, y_tr)
    log({"event": "ttp_trained", "seconds": round(time.time() - t0, 1), "n_iter": int(ttp.clf.n_iter_)})
    preds = {
        "ttp_probabilistic": ttp.predict_expectation(x_te),
        "ttp_point_estimate": ttp.predict_point(x_te),
        "linear_regression": T.linear_regression(x_tr, y_tr, x_te),
        "harmonic_mean": T.harmonic_mean_predict(test),
        "tcp_delivery_rate": T.delivery_rate_predict(test),
    }
    out = {}
    for name, p in preds.items():
        m, n = T.mse(p, y_te)
        out[name] = {"mse": m, "n": n}
    return out, preds, y_te


def write_json(path, obj):
    with integrity.open_new(path) as f:
        json.dump(obj, f, indent=1)
        f.write("\n")


def sq(pred, y):
    e = (pred - y) ** 2
    return np.where(np.isfinite(e), e, 0.0)
