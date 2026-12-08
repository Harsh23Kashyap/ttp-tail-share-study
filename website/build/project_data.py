"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


PREDICTORS = [
    ("ttp_probabilistic", "Probabilistic TTP", 4),
    ("ttp_point_estimate", "Point-estimate TTP", 4),
    ("linear_regression", "Linear regression", 4),
    ("harmonic_mean", "Harmonic mean of past throughput", 4),
    ("tcp_delivery_rate", "TCP delivery rate", 1),
]
RATIOS = [("point_over_prob", "ttp_point_estimate", "C2"), ("hm_over_prob", "harmonic_mean", "C5")]


def fmt(x, digits):
    return f"{x:.{digits}f}"


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    metrics = json.load(open(os.path.join(PKG, "results", "extension", "metrics.json")))
    data["predictors"] = [
        {"key": key, "name": name, "mse": metrics["mse"][key]["mse"], "n": metrics["mse"][key]["n"],
         "display": fmt(metrics["mse"][key]["mse"], digits), "claim": "C4", "evidence": f"results/extension/metrics.json#/mse/{key}/mse"}
        for key, name, digits in PREDICTORS
    ]
    data["labels"] = {c["id"]: c["label"] for c in claims}
    prim = metrics["primary"]
    data["ratios"] = []
    for field, against, claim in RATIOS:
        value, ci, sessions = prim[field]
        data["ratios"].append({"a": against, "b": "ttp_probabilistic", "value": value, "ci": ci, "sessions": sessions,
                               "display": [fmt(value, 3), fmt(ci[0], 3), fmt(ci[1], 3)], "claim": claim,
                               "evidence": f"results/extension/metrics.json#/primary/{field}"})
    data["tail"] = {"share": prim["tail_share_of_reduction"], "ci": prim["tail_share_ci95"], "fraction": prim["tail_fraction_of_chunks"],
                    "display": [fmt(prim["tail_share_of_reduction"], 3), fmt(prim["tail_share_ci95"][0], 3), fmt(prim["tail_share_ci95"][1], 3),
                                fmt(100 * prim["tail_fraction_of_chunks"], 2)], "claim": "C1"}
    for item in data["predictors"] + data["ratios"] + [data["tail"]]:
        shown = item["display"] if isinstance(item["display"], list) else [item["display"]]
        allowed = next(c["display_values"] for c in claims if c["id"] == item["claim"])
        assert all(s in allowed for s in shown), f"{shown} not all in {item['claim']} display_values"
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
