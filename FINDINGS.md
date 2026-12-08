# Findings

Paper: arXiv 2511.05179v2 (BuildSys 2025), Table 2, VAR column. Question: does the 25-node VAR still beat the 8-node VAR when both are scored on the same 8 towers?

## Primary result

On the 8 towers that both runs forecast, the 25-node VAR has a lower MAE than the 8-node VAR by 0.636 degrees C, pooled over the 15, 30, 45 and 60 minute rates (95% cluster-bootstrap interval 0.177 to 1.198; 11 of 11 four-hour blocks; 383 forecast origins in total: 182, 92, 62 and 47; 10,000 draws, seed 20261206). The reported mean gap in Table 2, which scores different tower sets, is 0.6375. Both preregistered H1 criteria hold: the point estimate is at or above the 0.319 floor (half the reported gap) and the lower bound is above 0. Verdict under the sealed protocol: input-side benefit. This agrees with the paper's reading that more input series help VAR.

## Control beside it

The control is the 8-node VAR forecast on the same 8 towers, origins and horizons, from the released run behind Table 2. Its MAE is 2.382, 2.597, 2.589 and 3.366 degrees C at 15, 30, 45 and 60 minutes. The 25-node VAR scored on those 8 towers gives 2.146, 2.075, 1.956 and 2.212.

Per-rate common-node gaps (8-node minus 25-node, 95% interval):

- 15 min: 0.236 (-0.131 to 0.689)
- 30 min: 0.523 (-0.058 to 1.214)
- 45 min: 0.633 (0.161 to 1.201)
- 60 min: 1.155 (0.577 to 1.855)

2 of 4 rate-level intervals include zero, so the effect is clear at 45 and 60 minutes and uncertain at 15 and 30 minutes on its own.

Mechanism check: the composition term (25-node MAE on all 25 towers minus 25-node MAE on the first 8) is -0.008, -0.002, -0.004 and 0.017 at the four rates. The scored tower set moves the 25-node number by under 0.02 degrees C, so Table 2's node-count comparison was not driven by which towers were scored. The identity (full-node gap equals common-node gap minus composition term) closes to at most 4.4e-16.

## What failed

Nothing in the sealed run. The runner exited 0 on the first attempt and no amendment was needed. A first rerun attempt used python -I, which ignored the empty bytecode cache directory; it gave the same numbers but is not the reported rerun.

## Checks

- Baseline: released-output replay, 15 of 15 Table 2 VAR cells within 0.006 (worst 0.0054).
- Independent validator: 70 of 70 checks pass and 7 of 7 planted corruptions are rejected.
- Clean rerun: 53 of 53 extension fields and 135 of 135 baseline fields identical with the same seed; seed 20261207 moved interval bounds by at most 0.0133 (tolerance 0.02), same verdict.

## Limits

- This scores the authors' released VAR forecasts. VAR was not refit: the training script is not released and the lag order is not stated.
- One 2-day test segment, 11 blocks. The interval is wide (0.177 to 1.198), so the size of the benefit is loosely pinned even though its sign is clear.
- Only the first 8 towers of one fixed order are shared by both runs; the result says nothing about other tower subsets.
- The 16-node runs, the 5-minute rate (used as a development slice before the seal) and the GRU, Transformer, foundation-model and graph-model rows are not covered.
- The released 8-node and 16-node CSVs are not the tower subsets behind Table 2; this analysis used columns of the 25-node CSV in the order recovered from the released arrays.

## Unrun

- VAR refit from the CSV with a stated lag order (training script not released; no command exists in the repository).
- Common-node rescoring for GRU and Transformer (not in the sealed protocol).
- Novelty search for prior common-node comparisons (skipped at quick depth).
