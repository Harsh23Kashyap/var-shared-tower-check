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
    primary = json.load(open(os.path.join(PKG, "results", "extension", "primary.json")))
    for row in data.get("rates", []):
        r = primary["per_rate"][row["rate_min"]]
        expect = {"mae_8node": r["mae25_first8"] + r["gap_common8"], "mae_25node": r["mae25_first8"], "gap": r["gap_common8"],
                  "ci_low": r["ci95"][0], "ci_high": r["ci95"][1], "composition": r["composition_term"]}
        for k, v in expect.items():
            if row[k] != f"{v:.3f}":
                problems.append(f"rate {row['rate_min']} {k} {row[k]} != {v:.3f}")
        if row["interval_includes_zero"] != (r["ci95"][0] <= 0 <= r["ci95"][1]):
            problems.append(f"rate {row['rate_min']} interval flag differs")
    if len(data.get("rates", [])) != len(primary["rates"]):
        problems.append("rate count differs from results")
    body = json.dumps({k: v for k, v in data.items() if k != "data_sha256"}, sort_keys=True)
    if hashlib.sha256(body.encode()).hexdigest() != data.get("data_sha256"):
        problems.append("data_sha256 does not match the projected body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
