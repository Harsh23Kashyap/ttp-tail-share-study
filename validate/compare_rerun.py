"""Compare the clean rerun with the sealed run under PROTOCOL.md's rule: every number within 1e-9 relative."""
import json
import os

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REL = 1e-9


def flat(x, prefix=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from flat(v, f"{prefix}.{k}" if prefix else k)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from flat(v, f"{prefix}[{i}]")
    else:
        yield prefix, x


def load(rel):
    return json.load(open(os.path.join(PKG, rel)))


a, b = load("results/extension/metrics.json"), load("results/extension-rerun/metrics.json")
fa, fb = dict(flat({k: a[k] for k in ("mse", "primary", "input_sha256")})), dict(flat({k: b[k] for k in ("mse", "primary", "input_sha256")}))
diffs = []
for path in sorted(set(fa) | set(fb)):
    x, y = fa.get(path), fb.get(path)
    if isinstance(x, float) and isinstance(y, float):
        ok = abs(x - y) <= REL * max(abs(x), abs(y), 1e-300)
    else:
        ok = x == y
    if not ok:
        diffs.append({"field": path, "sealed": x, "rerun": y})
counts = [json.loads(l) for l in open(os.path.join(PKG, "results/extension/progress.jsonl")) if '"data"' in l]
counts_r = [json.loads(l) for l in open(os.path.join(PKG, "results/extension-rerun/progress.jsonl")) if '"data"' in l]
for k in ("train", "test", "test_sessions"):
    if counts[0][k] != counts_r[0][k]:
        diffs.append({"field": f"progress.data.{k}", "sealed": counts[0][k], "rerun": counts_r[0][k]})
args_a = {k: v for k, v in a["args"].items() if k != "out"}
args_b = {k: v for k, v in b["args"].items() if k != "out"}
if args_a != args_b:
    diffs.append({"field": "args", "sealed": args_a, "rerun": args_b})

record = {
    "label": "clean rerun",
    "environment": ("same locked environment (environment/.venv from environment/uv.lock, no rebuild); "
                    "python -B, PYTHONDONTWRITEBYTECODE=1, PYTHONPYCACHEPREFIX set to an empty directory so "
                    "existing __pycache__ files were not read, PYTHONHASHSEED=0; no result cache exists in the runner"),
    "commands": [
        # AMENDMENT-1: package-relative form of the command; results/rerun.json keeps the original absolute form.
        "/usr/bin/env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=/tmp/study270-nopyc PYTHONHASHSEED=0 "
        "environment/.venv/bin/python -B scripts/run_extension_amended.py --out results/extension-rerun",
        "python3 validate/compare_rerun.py",
    ],
    "sealed_run": "results/extension",
    "rerun_dir": "results/extension-rerun",
    "methods_rerun": ["ttp_probabilistic", "ttp_point_estimate (control)", "linear_regression", "harmonic_mean", "tcp_delivery_rate"],
    "compared": sorted(fa) + ["progress.data.train", "progress.data.test", "progress.data.test_sessions", "args (except out)"],
    "n_fields_compared": len(fa) + 4,
    "excluded_fields": ["args.out", "progress timestamps", "ttp_trained.seconds"],
    "tolerances": {"floats": f"{REL} relative (PROTOCOL.md, Rerun tolerance)", "integers and strings": "exact"},
    "matched": not diffs,
    "differences": diffs,
}
with open(os.path.join(PKG, "results/rerun.json"), "x") as f:
    json.dump(record, f, indent=1)
    f.write("\n")
print("matched", record["matched"], "fields", record["n_fields_compared"], "diffs", diffs)
