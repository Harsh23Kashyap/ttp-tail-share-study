"""Separate validator for results/extension/metrics.json.

Rebuilds the evaluation cohort and every predictor from the raw Puffer CSVs, using PROTOCOL.md and the
paper's metric (mean squared error of transmission time, Yan et al. NSDI 2020 Figure 7). It does not import
the producer code. It recomputes the counts, the five MSEs, the primary tail share and the bootstrap
intervals, then checks that planted corruptions of the per-chunk table are rejected.
Usage: python validate/validate_extension.py [metrics_json] [out_json]
"""
import hashlib
import json
import os
import sys

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# AMENDMENT-1: data folder from $PUFFER_DIR; default is the shared cache two levels above the package.
CACHE = os.path.abspath(os.environ.get("PUFFER_DIR") or os.path.join(PKG, "..", "..", "cache", "datasets", "puffer-data-release"))
TRAIN_DAY, EVAL_DAY = "2019-11-04T11_2019-11-05T11", "2019-11-11T11_2019-11-12T11"
N_SESSIONS, TAIL, HISTORY, HM_K, REL = 3000, 2.0, 8, 5, 1e-9
# Paper's bins: [0, 0.25), then 0.5 s wide up to 9.75 s, then [9.75, inf): 21 bins.
BIN_EDGES = np.concatenate([[0.0], 0.25 + 0.5 * np.arange(20), [np.inf]])
TCP = ["cwnd", "in_flight", "min_rtt", "rtt", "delivery_rate"]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def csvs(day):
    d = os.path.join(CACHE, day)
    return os.path.join(d, f"video_sent_{day}.csv"), os.path.join(d, f"video_acked_{day}.csv")


def cohort(day, seed):
    sent_csv, acked_csv = csvs(day)
    key = ["session_id", "index", "video_ts"]
    sent = pd.read_csv(sent_csv, usecols=["time (ns GMT)", "session_id", "index", "video_ts", "size"] + TCP)
    sent = sent.rename(columns={"time (ns GMT)": "sent_ns"}).drop_duplicates(key)
    acked = pd.read_csv(acked_csv, usecols=["time (ns GMT)", "session_id", "index", "video_ts"])
    acked = acked.rename(columns={"time (ns GMT)": "acked_ns"}).drop_duplicates(key)
    pool = np.sort(sent["session_id"].unique())
    drawn = np.random.default_rng(seed).choice(pool, size=min(N_SESSIONS, len(pool)), replace=False)
    sent = sent[sent["session_id"].isin(set(drawn))]
    c = sent.merge(acked, on=key)
    c["y"] = (c["acked_ns"] - c["sent_ns"]) / 1e9
    c = c[(c["y"] > 0) & (c["size"] > 0)].sort_values(["session_id", "index", "sent_ns"]).reset_index(drop=True)
    stream = c.groupby(["session_id", "index"], sort=False)
    lagged = {}
    for k in range(1, HISTORY + 1):
        lagged[f"s{k}"] = stream["size"].shift(k)
        lagged[f"t{k}"] = stream["y"].shift(k)
    c = pd.concat([c, pd.DataFrame(lagged)], axis=1).dropna().reset_index(drop=True)
    bucket = c["session_id"].map(lambda s: int(hashlib.md5(s.encode()).hexdigest(), 16) % 100)
    return c[bucket < 80].reset_index(drop=True), c[bucket >= 80].reset_index(drop=True)


def inputs(c):
    cols = [f"s{k}" for k in range(1, HISTORY + 1)] + [f"t{k}" for k in range(1, HISTORY + 1)] + TCP + ["size"]
    return c[cols].to_numpy(dtype=np.float64)


def predictions(train, test):
    x_tr, x_te, y_tr = inputs(train), inputs(test), train["y"].to_numpy()
    lab = np.clip(np.searchsorted(BIN_EDGES, y_tr, side="right") - 1, 0, 20)
    med = np.array([(BIN_EDGES[i] + BIN_EDGES[i + 1]) / 2 if i < 20 else BIN_EDGES[i] for i in range(21)])
    for i in range(21):
        if (lab == i).any():
            med[i] = np.median(y_tr[lab == i])
    sc = StandardScaler().fit(np.log1p(x_tr))
    net = MLPClassifier(hidden_layer_sizes=(64, 64), batch_size=256, max_iter=30, random_state=0)
    net.fit(sc.transform(np.log1p(x_tr)), lab)
    prob = np.zeros((len(x_te), 21))
    prob[:, net.classes_] = net.predict_proba(sc.transform(np.log1p(x_te)))
    lin = StandardScaler().fit(x_tr)
    rates = np.stack([test[f"s{k}"] / test[f"t{k}"] for k in range(1, HM_K + 1)], axis=1)
    dr = test["delivery_rate"].to_numpy(dtype=np.float64)
    return {
        "ttp_probabilistic": prob @ med,
        "ttp_point_estimate": med[prob.argmax(axis=1)],
        "linear_regression": LinearRegression().fit(lin.transform(x_tr), y_tr).predict(lin.transform(x_te)),
        "harmonic_mean": test["size"].to_numpy() / (HM_K / (1.0 / rates).sum(axis=1)),
        "tcp_delivery_rate": test["size"].to_numpy() / np.where(dr > 0, dr, np.nan),
    }


def sqerr(p, y):
    e = (p - y) ** 2
    return np.where(np.isfinite(e), e, 0.0)


def ratio_ci(sess, a, b):
    codes, uniq = pd.factorize(sess)
    sa = np.bincount(codes, weights=a, minlength=len(uniq))
    sb = np.bincount(codes, weights=b, minlength=len(uniq))
    idx = np.random.default_rng(0).integers(0, len(uniq), size=(1000, len(uniq)))
    r = sa[idx].sum(axis=1) / sb[idx].sum(axis=1)
    return [float(sa.sum() / sb.sum()), [float(np.percentile(r, 2.5)), float(np.percentile(r, 97.5))], len(uniq)]


def recompute(table):
    """table: DataFrame with session_id, y and one column per predictor."""
    y, sess = table["y"].to_numpy(), table["session_id"].to_numpy()
    out = {"n_test": len(table), "n_sessions": int(table["session_id"].nunique()), "mse": {}}
    for name in ("ttp_probabilistic", "ttp_point_estimate", "linear_regression", "harmonic_mean", "tcp_delivery_rate"):
        p = table[name].to_numpy()
        ok = np.isfinite(p)
        out["mse"][name] = {"mse": float(np.mean((p[ok] - y[ok]) ** 2)), "n": int(ok.sum())}
    ep, et = sqerr(table["ttp_probabilistic"].to_numpy(), y), sqerr(table["ttp_point_estimate"].to_numpy(), y)
    gain, tail = et - ep, y >= TAIL
    codes, uniq = pd.factorize(sess)
    rng = np.random.default_rng(0)
    boot = []
    for _ in range(1000):
        w = np.bincount(rng.integers(0, len(uniq), len(uniq)), minlength=len(uniq))[codes]
        boot.append((w * gain * tail).sum() / (w * gain).sum())
    out["primary"] = {
        "tail_share_of_reduction": float(gain[tail].sum() / gain.sum()),
        "tail_share_ci95": [float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))],
        "tail_fraction_of_chunks": float(tail.mean()),
        "point_over_prob": ratio_ci(sess, et, ep),
        "hm_over_prob": ratio_ci(sess, sqerr(table["harmonic_mean"].to_numpy(), y), ep),
        "mechanism_check_nontail_point_over_prob": ratio_ci(sess[~tail], et[~tail], ep[~tail]),
    }
    out["tail_sessions_with_nonzero_gain"] = int(
        pd.Series(gain[tail]).groupby(sess[tail]).sum().ne(0).sum())
    return out


def flat(x, prefix=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from flat(v, f"{prefix}.{k}" if prefix else k)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from flat(v, f"{prefix}[{i}]")
    else:
        yield prefix, x


def close(a, b):
    return a == b if isinstance(a, int) and isinstance(b, int) else abs(a - b) <= REL * max(abs(a), abs(b), 1e-300)


def compare(reported, progress, rec, data_hash_ok=True):
    checks = []
    got = dict(flat({"mse": rec["mse"], "primary": rec["primary"]}))
    for path, val in flat({"mse": reported["mse"], "primary": reported["primary"]}):
        checks.append({"name": f"recompute {path}", "ok": path in got and close(val, got[path]),
                       "detail": f"reported {val}, recomputed {got.get(path)}"})
    checks.append({"name": "n_test equals progress.jsonl test count", "ok": rec["n_test"] == progress["test"],
                   "detail": f"{rec['n_test']} vs {progress['test']}"})
    checks.append({"name": "sessions equal progress.jsonl test_sessions", "ok": rec["n_sessions"] == progress["test_sessions"],
                   "detail": f"{rec['n_sessions']} vs {progress['test_sessions']}"})
    checks.append({"name": "every MSE n equals n_test",
                   "ok": all(v["n"] == rec["n_test"] for v in reported["mse"].values()), "detail": ""})
    m, p = reported["mse"], reported["primary"]
    checks.append({"name": "identity point_over_prob = MSE ratio",
                   "ok": close(p["point_over_prob"][0], m["ttp_point_estimate"]["mse"] / m["ttp_probabilistic"]["mse"]), "detail": ""})
    checks.append({"name": "identity hm_over_prob = MSE ratio",
                   "ok": close(p["hm_over_prob"][0], m["harmonic_mean"]["mse"] / m["ttp_probabilistic"]["mse"]), "detail": ""})
    for k in ("point_over_prob", "hm_over_prob", "mechanism_check_nontail_point_over_prob"):
        lo, hi = p[k][1]
        checks.append({"name": f"{k} CI brackets estimate", "ok": lo <= p[k][0] <= hi, "detail": f"{lo} {p[k][0]} {hi}"})
    lo, hi = p["tail_share_ci95"]
    checks.append({"name": "tail share CI brackets estimate", "ok": lo <= p["tail_share_of_reduction"] <= hi, "detail": ""})
    checks.append({"name": "ordering TTP < HM < delivery rate",
                   "ok": m["ttp_probabilistic"]["mse"] < m["harmonic_mean"]["mse"] < m["tcp_delivery_rate"]["mse"], "detail": ""})
    checks.append({"name": "input sha256 match metrics.json", "ok": data_hash_ok, "detail": ""})
    return checks


def main():
    metrics_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(PKG, "results/extension/metrics.json")
    out_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(PKG, "results/extension-validation.json")
    reported = json.load(open(metrics_path))
    prog_path = os.path.join(os.path.dirname(metrics_path), "progress.jsonl")
    progress = next(r for r in map(json.loads, open(prog_path)) if r.get("event") == "data")
    hashes = {p: sha256(p) for p in csvs(TRAIN_DAY) + csvs(EVAL_DAY)}
    hash_ok = hashes == reported["input_sha256"]

    train, _ = cohort(TRAIN_DAY, 0)
    _, test = cohort(EVAL_DAY, 1)
    split_ok = not set(train["session_id"]) & set(test["session_id"])
    table = pd.DataFrame({"session_id": test["session_id"], "y": test["y"], **predictions(train, test)})
    rec = recompute(table)
    checks = compare(reported, progress, rec, hash_ok)
    checks.append({"name": "train count equals progress.jsonl", "ok": len(train) == progress["train"],
                   "detail": f"{len(train)} vs {progress['train']}"})
    checks.append({"name": "train and test sessions disjoint (MD5 bucket split)", "ok": split_ok, "detail": ""})
    passed = all(c["ok"] for c in checks)

    rng = np.random.default_rng(7)
    tail_rows = np.flatnonzero(table["y"].to_numpy() >= TAIL)
    corrupt = {}
    t = table.copy()
    t["ttp_point_estimate"] = rng.permutation(t["ttp_point_estimate"].to_numpy())
    corrupt["reorder point predictions against labels"] = t
    t = table.copy()
    t.loc[tail_rows[0], "ttp_probabilistic"] += 5.0
    corrupt["change one probabilistic score by 5 s"] = t
    first = table["session_id"].iloc[0]
    corrupt["drop one test session (membership change)"] = table[table["session_id"] != first].reset_index(drop=True)
    t = table.copy()
    t.loc[tail_rows[:50], "y"] = 0.5
    corrupt["flip 50 tail labels to non-tail"] = t
    tests = []
    for name, bad in corrupt.items():
        bad_checks = compare(reported, progress, recompute(bad), hash_ok)
        tests.append({"name": name, "rejected": not all(c["ok"] for c in bad_checks),
                      "failed_checks": sum(not c["ok"] for c in bad_checks)})

    record = {
        "validator": "validate/validate_extension.py",
        "label": "separately implemented local validation",
        "inputs": {os.path.relpath(metrics_path, PKG): sha256(metrics_path),
                   os.path.relpath(prog_path, PKG): sha256(prog_path), **hashes},
        "tolerance": f"integers exact, floats {REL} relative (PROTOCOL.md rerun tolerance)",
        "passed": passed,
        "checks": checks,
        "corruption_tests": tests,
        "recomputed": {"primary_endpoint": rec["primary"]["tail_share_of_reduction"], **rec},
    }
    with open(out_path, "x") as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    print("passed", passed, "failed", [c["name"] for c in checks if not c["ok"]])
    print("corruptions", [(c["name"], c["rejected"]) for c in tests])


if __name__ == "__main__":
    main()
