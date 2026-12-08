"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    metrics = json.load(open(os.path.join(PKG, "results", "extension", "metrics.json")))
    for p in data["predictors"]:
        src = metrics["mse"][p["key"]]
        if p["mse"] != src["mse"] or p["n"] != src["n"]:
            problems.append(f"predictor {p['key']} differs from metrics.json")
        if p["display"] not in claims[p["claim"]]["display_values"]:
            problems.append(f"predictor {p['key']} display {p['display']} not in {p['claim']}")
    for r in data["ratios"]:
        field = r["evidence"].rsplit("/", 1)[1]
        value, ci, sessions = metrics["primary"][field]
        if (r["value"], r["ci"], r["sessions"]) != (value, ci, sessions):
            problems.append(f"ratio {field} differs from metrics.json")
        if not all(d in claims[r["claim"]]["display_values"] for d in r["display"]):
            problems.append(f"ratio {field} display not in {r['claim']}")
    if data["labels"] != {k: v["label"] for k, v in claims.items()}:
        problems.append("claim labels differ from claims.json")
    t, prim = data["tail"], metrics["primary"]
    if (t["share"], t["ci"], t["fraction"]) != (prim["tail_share_of_reduction"], prim["tail_share_ci95"], prim["tail_fraction_of_chunks"]):
        problems.append("tail fields differ from metrics.json")
    if not all(d in claims["C1"]["display_values"] for d in t["display"]):
        problems.append("tail display not in C1")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the projected body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
