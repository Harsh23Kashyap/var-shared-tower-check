# Baseline fidelity

Evidence label for this stage: `released-output replay`.

## Reported

Table 2 of arXiv 2511.05179v2 (Section 5A), VAR column: MAE and RMSE in degrees C for 15 configurations (sampling 5, 15, 30, 45, 60 minutes by 8, 16, 25 nodes), two decimals. Ordering the text draws from it: VAR is best at 15 to 60 minutes, its best cell is 45 min / 25 nodes (MAE 1.95), and at every rate from 15 to 60 minutes the 25-node VAR beats the 8-node VAR (gaps 0.24, 0.53, 0.64, 1.14).

## Ours

- No retraining. The authors release `y.npy` and `y_hat_VARModel.npy` for all 15 VAR cells (`models/Baseline/Baseline_Results.zip`, commit e218bf8). `scripts/baseline_replay.py` recomputes MAE and RMSE from those arrays with our own metric code.
- It also rebuilds `y` from the public 25-node CSV, using the test start row and node order recovered from the released arrays before this file was written (exploration, recorded in results/exposure-ledger.md): the test segment starts at day 7 (row 2016 at 5 minutes), forecast origins move one sample at a time, and the horizon is 48, 16, 8, 5 and 4 samples at 5, 15, 30, 45 and 60 minutes.
- Setting differences: the VAR fit itself (lag order, scaling) is not rerun, because the training script is not released. The released 8- and 16-node CSVs are not the node subsets behind Table 2 (see GAP.md), so the rebuild uses columns of the 25-node CSV.

## Tolerance

Stated before running: every recomputed MAE and RMSE within 0.006 of Table 2 (two-decimal rounding plus float32 storage), for 15 of 15 cells. The rebuilt `y` must match the released `y` to within 1e-5 in every cell. Any cell outside either bound fails the baseline.

## Verdict

Within tolerance, 15 of 15 cells. Worst absolute difference from Table 2 is 0.0054 (60 min / 8 nodes, RMSE 4.2046 against 4.21); the rebuilt `y` matches the released `y` to 9.54e-07 in every cell. Run: 0.68 s, exit 0, under the heavy lock. Outputs: results/baseline/replay.json, receipt results/baseline/receipt.json.gz, log results/baseline/run.log. The reported ordering holds in the replay: 25-node VAR beats 8-node VAR at 15, 30, 45 and 60 minutes, and the best cell is 45 min / 25 nodes (MAE 1.9518). Evidence label: `released-output replay`.
