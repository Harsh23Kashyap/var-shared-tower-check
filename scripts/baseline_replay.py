"""Baseline: recompute Table 2 VAR MAE and RMSE from the released y and y_hat, and rebuild y from the CSV."""
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import common  # noqa: E402

# Node order of the released runs, as indices into the 25-node CSV columns (recovered by matching y.npy).
ORDER25 = [13, 2, 5, 6, 16, 7, 10, 21, 24, 18, 17, 12, 14, 19, 22, 11, 9, 4, 23, 0, 1, 15, 8, 20, 3]


def rebuild_y(rate, nodes):
    csv = os.path.join(common.CACHE, "Dataset_perSampling_pernodeConfig", f"temperature_data_{rate}min_25.csv")
    x = pd.read_csv(csv, index_col=0).values[:, ORDER25[:nodes]]
    h = common.HORIZON[rate]
    y, _ = common.load(rate, nodes)
    n = y.shape[0]
    off = len(x) - (n + h - 1)
    rebuilt = np.stack([x[off + w: off + w + h] for w in range(n)])
    return off, float(np.abs(rebuilt - y).max())


def main(out_path):
    rows = []
    for rate in common.RATES:
        for nodes in common.NODES:
            y, y_hat = common.load(rate, nodes)
            rep_mae, rep_rmse = common.TABLE2_VAR[(rate, nodes)]
            off, diff = rebuild_y(rate, nodes)
            rows.append({
                "rate_min": rate, "nodes": nodes, "windows": int(y.shape[0]),
                "mae": round(common.mae(y, y_hat), 4), "rmse": round(common.rmse(y, y_hat), 4),
                "reported_mae": rep_mae, "reported_rmse": rep_rmse,
                "test_start_row": off, "rebuilt_y_max_abs_diff": diff,
            })
    with open(out_path, "x") as f:
        json.dump(rows, f, indent=1)
    worst = max(max(abs(r["mae"] - r["reported_mae"]), abs(r["rmse"] - r["reported_rmse"])) for r in rows)
    print(f"cells={len(rows)} worst_abs_diff_vs_table2={worst:.4f} max_rebuild_diff={max(r['rebuilt_y_max_abs_diff'] for r in rows):.2e}")


if __name__ == "__main__":
    main(sys.argv[1])
