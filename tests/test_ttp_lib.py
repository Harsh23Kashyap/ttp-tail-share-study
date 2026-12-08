import os
import subprocess
import sys

import numpy as np
import pandas as pd

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
import ttp_lib as T  # noqa: E402


def test_bins_cover_paper_edges():
    assert T.N_BINS == 21
    assert list(T.to_bins(np.array([0.1, 0.25, 0.74, 0.75, 9.8, 50.0]))) == [0, 1, 1, 2, 20, 20]


def _synthetic(n_sessions=40, n_chunks=30, seed=0):
    rng = np.random.default_rng(seed)
    rows = []
    for s in range(n_sessions):
        rate = rng.uniform(2e5, 2e6)
        for i in range(n_chunks):
            size = rng.uniform(5e4, 5e5)
            rows.append({"session_id": f"s{s}", "index": 0, "video_ts": i, "t_sent": i * 2e9, "size": size,
                         "cwnd": 50, "in_flight": 10, "min_rtt": 5e4, "rtt": 6e4, "delivery_rate": rate,
                         "trans_time": size / rate})
    return pd.DataFrame(rows)


def test_features_need_full_history():
    feat = T.build_features(_synthetic(n_sessions=2, n_chunks=10))
    assert len(feat) == 2 * (10 - T.PAST)
    x, names = T.feature_matrix(feat)
    assert x.shape[1] == len(names) == 2 * T.PAST + len(T.TCP_COLS) + 1


def test_delivery_rate_exact_on_constant_rate():
    feat = T.build_features(_synthetic())
    m, n = T.mse(T.delivery_rate_predict(feat), feat["trans_time"].to_numpy())
    assert n == len(feat) and m < 1e-12


def test_ttp_beats_constant_prediction():
    feat = T.build_features(_synthetic(n_sessions=60))
    tr, te = T.session_split(feat)
    x_tr, _ = T.feature_matrix(tr)
    x_te, _ = T.feature_matrix(te)
    y_tr, y_te = tr["trans_time"].to_numpy(), te["trans_time"].to_numpy()
    p = T.TTP(seed=0, max_iter=50).fit(x_tr, y_tr).predict_expectation(x_te)
    assert T.mse(p, y_te)[0] < np.var(y_te)


def test_bootstrap_ratio_of_identical_errors_is_one():
    r, ci, n = T.session_bootstrap_ratio(np.array(["a", "a", "b"]), np.ones(3), np.ones(3))
    assert r == 1.0 and ci == [1.0, 1.0] and n == 2


def test_extension_runner_refuses_existing_output(tmp_path):
    seal = os.path.join(PKG, "results", "freeze.json")
    if not os.path.exists(seal):
        return
    r = subprocess.run([sys.executable, os.path.join(PKG, "scripts", "run_extension.py"), "--out",
                        "results/baseline-dev"], capture_output=True, text=True)
    assert r.returncode != 0
