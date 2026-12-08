"""Reimplementation of the Fugu transmission-time predictor ablation (Yan et al., NSDI 2020, Section 4.6).

Written from the paper's description; no upstream code is copied.
"""
import hashlib

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler

PAST = 8
HM_WINDOW = 5
EDGES = np.array([0.0] + [0.25 + 0.5 * k for k in range(20)] + [np.inf])
N_BINS = len(EDGES) - 1
TCP_COLS = ["cwnd", "in_flight", "min_rtt", "rtt", "delivery_rate"]
KEY = ["session_id", "index", "video_ts"]


def load_chunks(sent_csv, acked_csv, max_sessions=None, seed=0):
    sent = pd.read_csv(sent_csv, usecols=[0, 1, 2, 5, 7] + list(range(9, 14)))
    sent.columns = ["t_sent"] + KEY[:2] + ["video_ts", "size"] + TCP_COLS
    acked = pd.read_csv(acked_csv, usecols=[0, 1, 2, 5])
    acked.columns = ["t_acked"] + KEY
    sent = sent.drop_duplicates(KEY, keep="first")
    acked = acked.drop_duplicates(KEY, keep="first")
    if max_sessions is not None:
        ids = np.sort(sent["session_id"].unique())
        rng = np.random.default_rng(seed)
        keep = set(rng.choice(ids, size=min(max_sessions, len(ids)), replace=False))
        sent = sent[sent["session_id"].isin(keep)]
    df = sent.merge(acked, on=KEY, how="inner")
    df["trans_time"] = (df["t_acked"] - df["t_sent"]) / 1e9
    df = df[(df["trans_time"] > 0) & (df["size"] > 0)]
    return df.sort_values(["session_id", "index", "t_sent"]).reset_index(drop=True)


def build_features(df):
    """Per chunk: past PAST sizes and transmission times, tcp_info at send, and the chunk's own size."""
    g = df.groupby(["session_id", "index"], sort=False)
    cols = {}
    for k in range(1, PAST + 1):
        cols[f"size_m{k}"] = g["size"].shift(k)
        cols[f"tt_m{k}"] = g["trans_time"].shift(k)
    feat = pd.concat([df, pd.DataFrame(cols)], axis=1).dropna().reset_index(drop=True)
    return feat


def feature_matrix(feat, drop=()):
    names = [f"size_m{k}" for k in range(1, PAST + 1)] + [f"tt_m{k}" for k in range(1, PAST + 1)] + TCP_COLS + ["size"]
    names = [n for n in names if n not in set(drop)]
    return feat[names].to_numpy(dtype=np.float64), names


def session_split(feat, train_pct=80):
    h = feat["session_id"].map(lambda s: int(hashlib.md5(s.encode()).hexdigest(), 16) % 100)
    return feat[h < train_pct].reset_index(drop=True), feat[h >= train_pct].reset_index(drop=True)


def to_bins(tt):
    return np.clip(np.searchsorted(EDGES, tt, side="right") - 1, 0, N_BINS - 1)


def bin_medians(tt_train):
    b = to_bins(tt_train)
    mids = np.array([(EDGES[i] + EDGES[i + 1]) / 2 if np.isfinite(EDGES[i + 1]) else EDGES[i] for i in range(N_BINS)])
    for i in range(N_BINS):
        if np.any(b == i):
            mids[i] = np.median(tt_train[b == i])
    return mids


class TTP:
    """Two hidden layers of 64, softmax over 21 transmission-time bins, cross-entropy loss."""

    def __init__(self, seed=0, max_iter=30):
        self.scaler = StandardScaler()
        self.clf = MLPClassifier(hidden_layer_sizes=(64, 64), batch_size=256, max_iter=max_iter,
                                 random_state=seed, early_stopping=False)

    def fit(self, x, tt):
        self.medians = bin_medians(tt)
        self.clf.fit(self.scaler.fit_transform(np.log1p(x)), to_bins(tt))
        return self

    def proba(self, x):
        p = np.zeros((len(x), N_BINS))
        p[:, self.clf.classes_] = self.clf.predict_proba(self.scaler.transform(np.log1p(x)))
        return p

    def predict_expectation(self, x):
        return self.proba(x) @ self.medians

    def predict_point(self, x):
        return self.medians[np.argmax(self.proba(x), axis=1)]


def linear_regression(x_tr, tt_tr, x_te):
    sc = StandardScaler().fit(x_tr)
    return LinearRegression().fit(sc.transform(x_tr), tt_tr).predict(sc.transform(x_te))


def harmonic_mean_predict(feat):
    thr = np.stack([feat[f"size_m{k}"] / feat[f"tt_m{k}"] for k in range(1, HM_WINDOW + 1)], axis=1)
    hm = HM_WINDOW / np.sum(1.0 / thr, axis=1)
    return feat["size"].to_numpy() / hm


def delivery_rate_predict(feat):
    rate = feat["delivery_rate"].to_numpy(dtype=np.float64)
    return feat["size"].to_numpy() / np.where(rate > 0, rate, np.nan)


def mse(pred, actual):
    ok = np.isfinite(pred)
    return float(np.mean((pred[ok] - actual[ok]) ** 2)), int(ok.sum())


def session_bootstrap_ratio(sessions, err_a, err_b, n_boot=1000, seed=0):
    """CI of sum(err_a)/sum(err_b), resampling sessions with replacement."""
    codes, uniq = pd.factorize(sessions)
    sa = np.bincount(codes, weights=err_a, minlength=len(uniq))
    sb = np.bincount(codes, weights=err_b, minlength=len(uniq))
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(uniq), size=(n_boot, len(uniq)))
    ratios = sa[idx].sum(axis=1) / sb[idx].sum(axis=1)
    return float(sa.sum() / sb.sum()), [float(np.percentile(ratios, 2.5)), float(np.percentile(ratios, 97.5))], len(uniq)
