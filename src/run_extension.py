"""Sealed runner: does the 8 to 25 node VAR gain in Table 2 survive when both runs are scored on the same 8 nodes?"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import common  # noqa: E402

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
EVAL_RATES = (15, 30, 45, 60)
N_BOOT = 10000
SEED = 20261206


def check_seal():
    sys.path.insert(0, "../../toolkit")
    from prt import integrity
    if not os.path.exists(os.path.join(PKG, "results", "freeze.json")):
        raise SystemExit("refusing to run: no seal at results/freeze.json")
    changed = integrity.check_seal(PKG)
    if changed:
        raise SystemExit(f"refusing to run: sealed files changed: {changed}")


def analyse(rates=EVAL_RATES, n_boot=N_BOOT, seed=SEED):
    per_rate, gaps, ids = {}, {}, {}
    for rate in rates:
        g = common.common_node_gap(rate)
        b = common.block_ids(len(g), rate)
        gaps[rate], ids[rate] = g, b
        y8, h8 = common.load(rate, 8)
        y25, h25 = common.load(rate, 25)
        full_gap = common.mae(y8, h8) - common.mae(y25, h25)
        comp = common.mae(y25, h25) - common.mae(y25[:, :, :8], h25[:, :, :8])
        m, lo, hi, nb = common.cluster_bootstrap_mean(g, b, n_boot, seed)
        per_rate[rate] = {
            "gap_common8": m, "ci95": [lo, hi], "blocks": nb, "windows": int(len(g)),
            "gap_all_nodes": full_gap, "composition_term": comp,
            "identity_residual": full_gap - m + comp,
            "mae25_first8": common.mae(y25[:, :, :8], h25[:, :, :8]),
            "mae25_other17": common.mae(y25[:, :, 8:], h25[:, :, 8:]),
        }
    blocks = sorted(set().union(*[set(np.unique(v)) for v in ids.values()]))
    rng = np.random.default_rng(seed)
    draws = rng.integers(0, len(blocks), size=(n_boot, len(blocks)))
    stat = []
    for d in draws:
        chosen = np.array(blocks)[d]
        vals = []
        for rate in rates:
            sel = np.concatenate([np.where(ids[rate] == c)[0] for c in chosen])
            vals.append(gaps[rate][sel].mean())
        stat.append(np.mean(vals))
    pooled = float(np.mean([gaps[r].mean() for r in rates]))
    lo, hi = np.percentile(stat, [2.5, 97.5])
    reported = float(np.mean([common.TABLE2_VAR[(r, 8)][0] - common.TABLE2_VAR[(r, 25)][0] for r in rates]))
    floor = reported / 2
    if lo > 0 and pooled >= floor:
        verdict = "input-side benefit"
    elif hi < floor:
        verdict = "composition artifact"
    else:
        verdict = "inconclusive"
    return {
        "rates": list(rates), "pooled_gap_common8": pooled, "ci95": [float(lo), float(hi)],
        "blocks": len(blocks), "reported_mean_gap": reported, "decision_floor": floor,
        "verdict": verdict, "per_rate": {str(k): v for k, v in per_rate.items()}, "n_boot": n_boot, "seed": seed,
    }


def main():
    check_seal()
    out_dir = os.path.join(PKG, "results", "extension")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "primary.json")
    if os.path.exists(out):
        raise SystemExit(f"refusing to overwrite {out}")
    result = analyse()
    with open(out, "x") as f:
        json.dump(result, f, indent=1)
    print(json.dumps({k: result[k] for k in ("pooled_gap_common8", "ci95", "verdict")}))


if __name__ == "__main__":
    main()
