"""Check an exported comparison against the site's data.json. Exit 0 when it matches, 1 otherwise."""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def load_data():
    for rel in ("../dist/data.json", "../public/data.json"):
        path = os.path.join(HERE, rel)
        if os.path.exists(path):
            return json.load(open(path))
    sys.exit("FAIL no data.json next to the site")


def main(path):
    exp = json.load(open(path))
    data = load_data()
    body = json.dumps({k: v for k, v in data.items() if k != "data_sha256"}, sort_keys=True)
    problems = []
    if hashlib.sha256(body.encode()).hexdigest() != data["data_sha256"]:
        problems.append("data.json does not match its own data_sha256")
    if exp.get("schema") != 1:
        problems.append("schema is not 1")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 differs from the site's data")
    known = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= known:
        problems.append("claim_ids missing or unknown")
    by_rate = {r["rate_min"]: r for r in data["rates"]}
    rates = exp.get("rates") or []
    if not rates:
        problems.append("no rates exported")
    for r in rates:
        if by_rate.get((r or {}).get("rate_min")) != r:
            problems.append(f"rate row {r} does not match data.json")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", f"({len(rates)} rates)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
