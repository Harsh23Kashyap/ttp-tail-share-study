"""Check a comparison record exported by the predictor bench against the built data file and claims.json. Exit 1 on any problem."""
import json
import os
import sys

SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PKG = os.path.dirname(SITE)


def main(path):
    rec = json.load(open(path))
    data_path = os.path.join(SITE, "dist", "data.json")
    if not os.path.exists(data_path):
        data_path = os.path.join(SITE, "public", "data.json")
    data = json.load(open(data_path))
    claims = {c["id"] for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    if rec.get("schema") != 1 or rec.get("kind") != "ttp-bench-comparison":
        problems.append("not a bench comparison record")
    if rec.get("data_sha256") != data["data_sha256"] or rec.get("package_version") != data["package_version"]:
        problems.append("provenance does not match the data file")
    if not rec.get("claim_ids") or not set(rec["claim_ids"]) <= claims:
        problems.append("claim ids missing or unknown")
    preds = {p["key"]: p for p in data["predictors"]}
    for side in ("predictor", "reference"):
        item = rec.get(side) or {}
        src = preds.get(item.get("key"))
        if not src or item.get("mse") != src["mse"] or item.get("n") != src["n"] or item.get("evidence") != src["evidence"]:
            problems.append(f"{side} does not match the data file")
    if rec.get("reference", {}).get("key") != "ttp_probabilistic":
        problems.append("reference is not the probabilistic TTP")
    ratio = next((r for r in data["ratios"] if r["a"] == rec.get("predictor", {}).get("key")), None)
    if ratio is None and rec.get("ratio") is not None:
        problems.append("record carries a ratio that the data file does not have")
    if ratio is not None:
        got = rec.get("ratio") or {}
        if (got.get("value"), got.get("ci95"), got.get("sessions")) != (ratio["value"], ratio["ci"], ratio["sessions"]):
            problems.append("ratio does not match the data file")
        if ratio["claim"] not in rec.get("claim_ids", []):
            problems.append("ratio claim id missing")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
