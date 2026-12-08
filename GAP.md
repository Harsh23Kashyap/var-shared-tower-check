# Gap

## Demonstrated

arXiv 2511.05179v2 (BuildSys 2025) compares VAR, GRU, Transformer, three zero-shot foundation models and two graph models on temperature from 25 IoBT towers in New Mexico, 9 days at 5-minute sampling, split 5/2/2 days, with an 8-hour context and a 4-hour horizon. Table 2 reports that VAR is best among the classical baselines at 15 to 60 minutes and that VAR with 25 nodes beats VAR with 8 nodes at every rate from 15 to 60 minutes (MAE gaps 0.24, 0.53, 0.64 and 1.14). The text reads this as more spatial context helping a linear multivariate model. Assumptions: one split, one run per cell, MAE averaged over the K forecast nodes.

## Reproducible here

The released VAR outputs reproduce Table 2 in 15 of 15 cells (worst difference 0.0054, BASELINE_FIDELITY.md). From the released arrays we recovered the evaluation geometry the paper does not state: the test segment starts at day 7, origins step one sample, horizons are 48, 16, 8, 5 and 4 samples, and the node order of every run is a fixed ordering of the 25 towers in which the 8-node and 16-node runs use the first 8 and 16 towers. VAR, GRU and Transformer refits are not reproducible from released code (training script absent).

## Weakness

Table 2 averages MAE over the K forecast nodes, so the 8-node and 25-node cells score different node sets: 8 towers against 25 towers. The node-count comparison mixes two things, more input series and a different set of scored towers. The paper does not separate them. Two further problems found in this stage: the released 8-node and 16-node CSVs (first K columns of the file) are not the node subsets behind Table 2, which use towers MAC000004, MAC000002, MAC000005, MAC000031, MAC000011, MAC000023, MAC000026 and MAC000012 for K = 8; and every cell comes from one 2-day test segment with no interval.

## Prior work

Not searched at quick depth. Within the paper, Appendix B describes how node subsets were chosen by clustering but reports no per-node errors and no common-node comparison.

## Outcomes

- Useful: the 8 to 25 node VAR gain, rescored on the 8 towers both runs forecast, either holds (at least half of the reported mean gap, interval above zero) or falls below half, with a block-bootstrap interval that can tell the two apart.
- Tie: the interval straddles the half-gap floor, reported as inconclusive.
- Failure: the released arrays do not line up across node counts (checked, they do), or the interval is too wide to separate the outcomes (checked on the 5-minute development slice, half-width 0.23 against a floor of 0.32).
