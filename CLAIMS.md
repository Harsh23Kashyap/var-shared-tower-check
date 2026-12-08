# Claims

Every sentence and number for the site or the email. Machine copy: claims.json.

- C1 (released-output replay). On the 8 towers both runs forecast, the 25-node VAR beats the 8-node VAR by 0.636 degrees C in MAE, pooled over 15 to 60 minutes (95% interval 0.177 to 1.198; 11 of 11 blocks; 383 origins). Evidence: results/extension/primary.json (pooled_gap_common8, ci95, blocks); results/extension-validation.json (recomputed).
- C2 (released-output replay). The reported mean gap in Table 2 is 0.6375 and the preregistered floor was 0.319, so the verdict is input-side benefit, which agrees with the paper. Evidence: results/extension/primary.json (reported_mean_gap, decision_floor, verdict).
- C3 (released-output replay). Control: the 8-node VAR on the same 8 towers has MAE 2.382, 2.597, 2.589 and 3.366 at 15, 30, 45 and 60 minutes; the 25-node VAR on those towers has 2.146, 2.075, 1.956 and 2.212. Evidence: results/extension/primary.json (per_rate); validator MAE checks.
- C4 (released-output replay). Per-rate gaps are 0.236 (-0.131 to 0.689), 0.523 (-0.058 to 1.214), 0.633 (0.161 to 1.201) and 1.155 (0.577 to 1.855); 2 of 4 intervals include zero. Evidence: results/extension/primary.json (per_rate).
- C5 (released-output replay). The composition term is -0.008, -0.002, -0.004 and 0.017, so the tower set scored barely moves the 25-node MAE. Evidence: results/extension/primary.json (per_rate composition_term).
- C6 (released-output replay). The released VAR outputs reproduce 15 of 15 Table 2 VAR cells within 0.006 (worst 0.0054). Evidence: BASELINE_FIDELITY.md; results/baseline/replay.json.
- C7 (independent validation). An independent validator passes 70 of 70 checks and rejects 7 of 7 planted corruptions. Evidence: results/extension-validation.json.
- C8 (clean rerun). A clean rerun matched 53 of 53 extension fields and 135 of 135 baseline fields; a different seed moved interval bounds by at most 0.0133. Evidence: results/rerun.json.
- C9 (limit). VAR was not refit: the training script is not released and the lag order is not stated; one 2-day test segment was scored. Evidence: PROTOCOL.md; GAP.md.
