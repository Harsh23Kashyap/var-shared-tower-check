"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def fmt(x):
    return f"{x:.3f}"


def rate_rows(claims):
    """Per-rate evidence from the validated primary result; every string must already be a claim display value."""
    primary = json.load(open(os.path.join(PKG, "results", "extension", "primary.json")))
    shown = {v for c in claims for v in c["display_values"]}
    rows = []
    for rate in primary["rates"]:
        r = primary["per_rate"][str(rate)]
        row = {
            "rate_min": str(rate),
            "mae_8node": fmt(r["mae25_first8"] + r["gap_common8"]),
            "mae_25node": fmt(r["mae25_first8"]),
            "gap": fmt(r["gap_common8"]),
            "ci_low": fmt(r["ci95"][0]),
            "ci_high": fmt(r["ci95"][1]),
            "composition": fmt(r["composition_term"]),
            "interval_includes_zero": r["ci95"][0] <= 0 <= r["ci95"][1],
        }
        for k, v in row.items():
            if isinstance(v, str):
                assert v in shown, f"rate {rate} {k}={v} is not a claim display value"
        rows.append(row)
    return rows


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
    data["rates"] = rate_rows(claims)
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
