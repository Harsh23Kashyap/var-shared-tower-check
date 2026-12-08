"""Independent validator for results/extension/primary.json.

Built from PROTOCOL.md, the released VAR arrays and the paper's metric (MAE averaged over
nodes, Table 2). It does not import anything from src/ or scripts/.
"""
import copy
import hashlib
import json
import os
import sys

import numpy as np

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA = os.environ.get(
    "STUDY_DATA",
    "../../cache/datasets/iobt-stforecast-e218bf8",
)
PRIMARY = "results/extension/primary.json"
OUT = os.path.join(PKG, "results", "extension-validation.json")

RATES = (15, 30, 45, 60)
# 4 hour horizon in samples at each rate (paper: predict 4 h from 8 h of history).
STEPS = {15: 16, 30: 8, 45: 5, 60: 4}
# Origins per rate, from PROTOCOL.md "Evaluation cohort".
ORIGINS = {15: 182, 30: 92, 45: 62, 60: 47}
# Table 2 VAR MAE, typed from the paper's LaTeX table (tab:err_baselines).
PAPER_MAE = {(15, 8): 2.38, (15, 25): 2.14, (30, 8): 2.60, (30, 25): 2.07,
             (45, 8): 2.59, (45, 25): 1.95, (60, 8): 3.37, (60, 25): 2.23}
N_BOOT, SEED, BLOCK_MIN, MIN_BLOCKS = 10000, 20261206, 240, 10
EXACT, CI_TOL = 1e-9, 0.03


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def rel(rate, k, name):
    return f"Temporal_Models_Results_Temperature/save_inference_result/VAR_{rate}mins_{k}Nodes/{name}"


def read_arrays():
    arrs = {}
    for rate in RATES:
        for k in (8, 25):
            for name in ("y.npy", "y_hat_VARModel.npy"):
                arrs[(rate, k, name)] = np.load(os.path.join(DATA, rel(rate, k, name)))
    return arrs


def fingerprint(a):
    return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()


def windows(a, rate):
    k = a.shape[1]
    return a.astype(np.float64).reshape(-1, STEPS[rate], k)


def blocks_for(n, rate):
    b = (np.arange(n) * rate) // BLOCK_MIN
    if (n * rate) % BLOCK_MIN and b[-1] > 0:
        b[b == b[-1]] = b[-1] - 1
    return b


def recompute(arrs):
    out, per_origin, block_of = {}, {}, {}
    for rate in RATES:
        y8, f8 = windows(arrs[(rate, 8, "y.npy")], rate), windows(arrs[(rate, 8, "y_hat_VARModel.npy")], rate)
        y25, f25 = windows(arrs[(rate, 25, "y.npy")], rate), windows(arrs[(rate, 25, "y_hat_VARModel.npy")], rate)
        a8 = np.abs(y8 - f8)
        a25 = np.abs(y25 - f25)
        g = a8.mean(axis=(1, 2)) - a25[:, :, :8].mean(axis=(1, 2))
        per_origin[rate] = g
        block_of[rate] = blocks_for(len(g), rate)
        mae8, mae25 = a8.mean(), a25.mean()
        first8, other17 = a25[:, :, :8].mean(), a25[:, :, 8:].mean()
        out[rate] = {
            "windows": len(g), "gap_common8": g.mean(), "gap_all_nodes": mae8 - mae25,
            "composition_term": mae25 - first8, "mae25_first8": first8, "mae25_other17": other17,
            "mae8": mae8, "mae25": mae25, "blocks": len(np.unique(block_of[rate])),
        }
    # Joint cluster bootstrap over calendar blocks shared by the 4 rates.
    labels = np.unique(np.concatenate([block_of[r] for r in RATES]))
    nb = len(labels)
    sums = {r: np.array([per_origin[r][block_of[r] == b].sum() for b in labels]) for r in RATES}
    cnts = {r: np.array([(block_of[r] == b).sum() for b in labels]) for r in RATES}
    idx = np.random.default_rng(SEED).integers(0, nb, size=(N_BOOT, nb))
    pooled_draws = np.mean([sums[r][idx].sum(1) / cnts[r][idx].sum(1) for r in RATES], axis=0)
    per_rate_ci = {}
    for r in RATES:
        idx_r = np.random.default_rng(SEED).integers(0, nb, size=(N_BOOT, nb))
        d = sums[r][idx_r].sum(1) / cnts[r][idx_r].sum(1)
        per_rate_ci[r] = np.percentile(d, [2.5, 97.5])
    pooled = float(np.mean([out[r]["gap_common8"] for r in RATES]))
    return out, per_origin, block_of, pooled, np.percentile(pooled_draws, [2.5, 97.5]), per_rate_ci, nb


def run_checks(result, arrs, ref_fp):
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    bad = [k for k, a in arrs.items() if fingerprint(a) != ref_fp[k]]
    add("array contents match the hashed release files", not bad, f"{len(bad)} of {len(arrs)} arrays differ")

    for rate in RATES:
        for k in (8, 25):
            y = arrs[(rate, k, "y.npy")]
            f = arrs[(rate, k, "y_hat_VARModel.npy")]
            ok = y.shape == f.shape and y.shape[1] == k and y.shape[0] == ORIGINS[rate] * STEPS[rate]
            add(f"shape {rate} min {k} nodes", ok, f"{y.shape} vs {f.shape}, expected {ORIGINS[rate]}x{STEPS[rate]} rows")
        try:
            y8 = windows(arrs[(rate, 8, "y.npy")], rate)
            y25 = windows(arrs[(rate, 25, "y.npy")], rate)
            same = y8.shape == y25[:, :, :8].shape and np.max(np.abs(y8 - y25[:, :, :8])) < 1e-5
            add(f"8-node towers are the first 8 of the 25-node run at {rate} min", same)
            lag = float(np.max(np.abs(y25[1:, :-1, :] - y25[:-1, 1:, :])))
            add(f"origins step one sample at {rate} min (overlapping targets agree)", lag < 1e-5, f"max diff {lag:.2e}")
        except ValueError as e:
            add(f"window layout at {rate} min", False, str(e))
            return checks, None

    rec, _, _, pooled, ci, per_rate_ci, nb = recompute(arrs)
    rep = float(np.mean([PAPER_MAE[(r, 8)] - PAPER_MAE[(r, 25)] for r in RATES]))
    add("reported mean gap from Table 2", abs(result["reported_mean_gap"] - rep) < EXACT, f"{rep}")
    add("decision floor is half the reported gap", abs(result["decision_floor"] - rep / 2) < EXACT)
    add("rates are 15, 30, 45, 60 (5 min dev slice excluded)", list(result["rates"]) == list(RATES))
    add("n_boot and seed per protocol", result["n_boot"] == N_BOOT and result["seed"] == SEED)
    add("primary endpoint recomputed", abs(result["pooled_gap_common8"] - pooled) < EXACT,
        f"recomputed {pooled:.12f} vs {result['pooled_gap_common8']:.12f}")
    add("pooled 95% interval within 0.03", all(abs(a - b) < CI_TOL for a, b in zip(result["ci95"], ci)),
        f"recomputed {ci[0]:.6f} to {ci[1]:.6f}")
    add("block count", result["blocks"] == nb and nb >= MIN_BLOCKS, f"{nb} blocks")
    for r in RATES:
        p, q = result["per_rate"][str(r)], rec[r]
        add(f"{r} min origin count", p["windows"] == q["windows"] == ORIGINS[r], f"{q['windows']}")
        add(f"{r} min block count", p["blocks"] == q["blocks"], f"{q['blocks']}")
        for key in ("gap_common8", "gap_all_nodes", "composition_term", "mae25_first8", "mae25_other17"):
            add(f"{r} min {key}", abs(p[key] - q[key]) < EXACT, f"{q[key]:.12f}")
        add(f"{r} min interval within 0.03", all(abs(a - b) < CI_TOL for a, b in zip(p["ci95"], per_rate_ci[r])))
        ident = q["gap_all_nodes"] - (q["gap_common8"] - q["composition_term"])
        add(f"{r} min identity full gap = common gap - composition", abs(ident) < EXACT, f"{ident:.2e}")
        for k in (8, 25):
            mae = q["mae8"] if k == 8 else q["mae25"]
            add(f"{r} min {k} nodes MAE within 0.006 of Table 2", abs(mae - PAPER_MAE[(r, k)]) <= 0.006, f"{mae:.4f}")
    lo, hi = result["ci95"]
    floor = rep / 2
    verdict = "input-side benefit" if (lo > 0 and pooled >= floor) else (
        "composition artifact" if hi < floor else "inconclusive")
    add("verdict follows the protocol rule", result["verdict"] == verdict, verdict)
    return checks, {"primary_endpoint": pooled, "ci95": [float(ci[0]), float(ci[1])], "blocks": nb,
                    "per_rate_gap_common8": {str(r): rec[r]["gap_common8"] for r in RATES}}


def main():
    result = json.load(open(os.path.join(PKG, PRIMARY)))
    hashes = {}
    for line in open(os.path.join(PKG, "environment", "inputs.sha256")):
        h, p = line.split()
        hashes[p] = h
    file_checks = []
    for rate in RATES:
        for k in (8, 25):
            for name in ("y.npy", "y_hat_VARModel.npy"):
                p = rel(rate, k, name)
                file_checks.append(p in hashes and sha256_file(os.path.join(DATA, p)) == hashes[p])
    arrs = read_arrays()
    ref_fp = {k: fingerprint(a) for k, a in arrs.items()}
    checks, recomputed = run_checks(result, arrs, ref_fp)
    checks.insert(0, {"name": "input file sha256 match environment/inputs.sha256", "ok": all(file_checks),
                      "detail": f"{sum(file_checks)} of {len(file_checks)} files"})

    rng = np.random.default_rng(7)
    tests = []

    def corrupt(name, res=None, arr_edit=None):
        r = copy.deepcopy(result) if res is None else res
        a = dict(arrs)
        if arr_edit:
            arr_edit(a)
        c, _ = run_checks(r, a, ref_fp)
        failed = [x["name"] for x in c if not x["ok"]]
        tests.append({"name": name, "rejected": bool(failed), "failed_checks": failed[:6]})

    def reorder(a):
        perm = rng.permutation(ORIGINS[15])
        for nm in ("y.npy", "y_hat_VARModel.npy"):
            a[(15, 8, nm)] = a[(15, 8, nm)].reshape(-1, 16, 8)[perm].reshape(-1, 8)
    corrupt("reorder 15 min 8-node forecast origins", arr_edit=reorder)

    r = copy.deepcopy(result); r["pooled_gap_common8"] += 0.01
    corrupt("change the pooled score by 0.01", res=r)
    r = copy.deepcopy(result); r["per_rate"]["45"]["gap_common8"] -= 0.005
    corrupt("change the 45 min gap by 0.005", res=r)

    def drop(a):
        for k in (8, 25):
            for nm in ("y.npy", "y_hat_VARModel.npy"):
                a[(30, k, nm)] = a[(30, k, nm)][8:]
    corrupt("drop the first 30 min origin from both runs", arr_edit=drop)

    def swap_tower(a):
        x = a[(60, 25, "y_hat_VARModel.npy")].copy()
        x[:, [0, 10]] = x[:, [10, 0]]
        a[(60, 25, "y_hat_VARModel.npy")] = x
    corrupt("swap a shared tower with an unshared one in the 60 min 25-node forecast", arr_edit=swap_tower)

    r = copy.deepcopy(result); r["verdict"] = "composition artifact"
    corrupt("flip the verdict label", res=r)

    def flip_runs(a):
        for nm in ("y.npy", "y_hat_VARModel.npy"):
            a[(15, 8, nm)] = a[(15, 25, nm)][:, :8].copy()
    corrupt("relabel the 25-node forecast as the 8-node run at 15 min", arr_edit=flip_runs)

    passed = all(c["ok"] for c in checks) and all(t["rejected"] for t in tests)
    record = {
        "validator": "validate/validate_extension.py",
        "inputs": {PRIMARY: sha256_file(os.path.join(PKG, PRIMARY)), "environment/inputs.sha256":
                   sha256_file(os.path.join(PKG, "environment", "inputs.sha256"))},
        "passed": passed,
        "checks": checks,
        "corruption_tests": tests,
        "recomputed": recomputed,
        "tolerances": {"exact": EXACT, "interval_bounds": CI_TOL},
    }
    with open(OUT if len(sys.argv) < 2 else sys.argv[1], "x") as f:
        json.dump(record, f, indent=1, default=float)
    print(json.dumps({"passed": passed, "checks_ok": sum(c["ok"] for c in checks), "checks": len(checks),
                      "rejected": sum(t["rejected"] for t in tests), "corruptions": len(tests)}))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
