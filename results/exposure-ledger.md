# Exposure ledger

What of the evaluation data was seen before the seal.

- 2026-12-06, stages 1 to 3: released metrics.csv for VAR 15 min / 16 nodes (full-node MAE, already in Table 2).
- 2026-12-06, this stage, exploration: shapes and full-node MAE of all 15 released VAR cells (all already in Table 2); test start rows and node order recovered by matching y.npy to the CSVs. No common-node score was computed at 15, 30, 45 or 60 minutes.
- 2026-12-06, baseline replay: full-node MAE and RMSE for all 15 cells (results/baseline/replay.json), matching Table 2.
- 2026-12-06, development slice: common-node gap at 5 minutes only (results/dev-power-check.txt), gap -0.114, 95% interval [-0.347, 0.121], 11 blocks. The 5-minute rate is excluded from the evaluation cohort.
- 2026-12-06, tests: test_identity_closes_on_dev_slice touches 5 minutes only.
