"""Shared loading and metrics for the released VAR outputs of arXiv 2511.05179v2."""
import os

import numpy as np

CACHE = os.environ.get(
    "STUDY_DATA",
    "../../cache/datasets/iobt-stforecast-e218bf8",
)
RESULTS = os.path.join(CACHE, "Temporal_Models_Results_Temperature", "save_inference_result")
RATES = (5, 15, 30, 45, 60)
NODES = (8, 16, 25)
# Horizon in samples per sampling rate, recovered from len(y) / number of windows in the released outputs.
HORIZON = {5: 48, 15: 16, 30: 8, 45: 5, 60: 4}
# Table 2 VAR (MAE, RMSE), copied from the paper's LaTeX source.
TABLE2_VAR = {
    (5, 8): (2.48, 3.48), (5, 16): (2.53, 3.44), (5, 25): (2.57, 3.45),
    (15, 8): (2.38, 3.29), (15, 16): (2.15, 3.04), (15, 25): (2.14, 3.07),
    (30, 8): (2.60, 3.48), (30, 16): (2.12, 2.97), (30, 25): (2.07, 2.96),
    (45, 8): (2.59, 3.43), (45, 16): (2.02, 2.79), (45, 25): (1.95, 2.74),
    (60, 8): (3.37, 4.21), (60, 16): (2.53, 3.33), (60, 25): (2.23, 2.91),
}


def load(rate, nodes, model="VAR"):
    d = os.path.join(RESULTS, f"{model}_{rate}mins_{nodes}Nodes")
    y = np.load(os.path.join(d, "y.npy")).astype(np.float64)
    y_hat = np.load(os.path.join(d, f"y_hat_{model}Model.npy")).astype(np.float64)
    h = HORIZON[rate]
    if y.shape != y_hat.shape or y.shape[0] % h:
        raise ValueError(f"unexpected shape {y.shape} for {rate} min, {nodes} nodes")
    return y.reshape(-1, h, nodes), y_hat.reshape(-1, h, nodes)


def mae(y, y_hat):
    return float(np.abs(y - y_hat).mean())


def rmse(y, y_hat):
    return float(np.sqrt(((y - y_hat) ** 2).mean()))


def block_ids(n_windows, rate, block_hours=4):
    """Calendar-aligned blocks of forecast origins; a trailing partial block joins the one before it."""
    minutes = np.arange(n_windows) * rate
    ids = minutes // int(block_hours * 60)
    if ids.max() > 0 and (n_windows * rate) % int(block_hours * 60):
        ids = np.minimum(ids, ids.max() - 1)
    return ids


def common_node_gap(rate, k_small=8, k_large=25):
    """Per-window MAE difference (small minus large) on the first k_small nodes, which both runs forecast."""
    y_s, h_s = load(rate, k_small)
    y_l, h_l = load(rate, k_large)
    if not np.allclose(y_s, y_l[:, :, :k_small], atol=1e-5):
        raise ValueError("the first k_small nodes of the large run are not the small run's nodes")
    e_s = np.abs(y_s - h_s).mean(axis=(1, 2))
    e_l = np.abs(y_l[:, :, :k_small] - h_l[:, :, :k_small]).mean(axis=(1, 2))
    return e_s - e_l


def cluster_bootstrap_mean(per_window, ids, n_boot, seed):
    """Mean of per-window values with a percentile CI from resampling whole blocks."""
    rng = np.random.default_rng(seed)
    blocks = np.unique(ids)
    sums = np.array([per_window[ids == b].sum() for b in blocks])
    counts = np.array([(ids == b).sum() for b in blocks])
    draws = rng.integers(0, len(blocks), size=(n_boot, len(blocks)))
    boot = sums[draws].sum(axis=1) / counts[draws].sum(axis=1)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return float(per_window.mean()), float(lo), float(hi), len(blocks)
