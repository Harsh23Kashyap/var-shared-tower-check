# Protocol: common-node rescoring of the VAR node-count effect

## Status at registration

UNRUN; locally frozen on 2026-12-06 by `python3 -m prt seal`. The extension has not been run.

## Question

In Table 2 of arXiv 2511.05179v2, does the 25-node VAR still beat the 8-node VAR when both are scored on the same 8 towers?

## Hypothesis

H1, input-side benefit: on the 8 shared towers, the pooled gap (8-node MAE minus 25-node MAE, averaged over 15, 30, 45 and 60 minutes) is at least 0.32 degrees C, half the reported mean gap of 0.6375, with a 95% interval above zero. H0, composition artifact: the whole 95% interval lies below 0.32.

## Data

Released VAR test outputs (`y.npy`, `y_hat_VARModel.npy`) at commit e218bf8 for 8 and 25 nodes at 15, 30, 45 and 60 minutes; sha256 in environment/inputs.sha256. Test segment: day 7 to the end of the 9-day record, temperature at 2 m.

## Evaluation cohort

Rule fixed now: every forecast origin in the released test segment at 15, 30, 45 and 60 minutes (182, 92, 62 and 47 origins), scored on the first 8 towers of the fixed order, which both runs forecast. Development slice used before the seal: the 5-minute rate only, excluded from the cohort. This is the smallest cohort that clears the precision floor: the full test segment holds only 11 to 12 four-hour blocks, and the 5-minute development slice gave a 95% half-width of 0.234 on one rate, already below the 0.32 floor; dropping rates or blocks would widen it.

## Methods

For each rate and origin, the per-origin gap is the MAE over horizon steps and the 8 shared towers of the 8-node forecast minus that of the 25-node forecast. The rate-level gap is the mean over origins; the pooled gap is the mean of the 4 rate-level gaps. Code: src/run_extension.py and src/common.py.

## Control

The 8-node VAR forecast on the same 8 towers, same origins and same horizon, from the same released run that produced Table 2. This is the strongest equally informed control available: same model class, same training days, differing only in the number of input series.

## Primary endpoint

Pooled common-node gap in degrees C with its 95% block-bootstrap interval. Numerical target for H1: point estimate at least 0.32 and lower bound above 0.

## Analysis plan

- Independent unit: a 4-hour calendar block of forecast origins (origins inside a block share target hours); 11 or 12 blocks; a trailing partial block joins the one before it.
- Clustering: blocks are aligned in calendar time across rates and resampled jointly across the 4 rates.
- Method: percentile cluster bootstrap, 10,000 draws, seed 20261206.
- Minimum detectable effect: with a block standard error of 0.129 (5-minute development slice), the 95% half-width is about 0.25, so a true gap of 0.57 or more clears the H1 target and a true gap of 0.07 or less clears the H0 bound.
- Discordant-pair floor: not applicable (continuous paired endpoint); in its place, at least 10 blocks must be present, else inconclusive.
- Equivalence margin for a tie: the decision floor 0.32; an interval that contains 0.32 is inconclusive.
- Inconclusive: neither H1 nor H0 criterion met.

## Secondary measures

- Per-rate common-node gaps with intervals.
- Composition term per rate: 25-node MAE on all 25 towers minus 25-node MAE on the first 8 (mechanism check). Under H0 it is clearly negative; under H1 near zero or positive. The identity full-node gap = common-node gap minus composition term must close to 1e-9.
- 25-node MAE on the first 8 towers and on the other 17.

## Costs

Under 1 minute of one CPU core; no GPU, network or paid service.

## Rerun tolerance

A clean rerun with the same seed must reproduce every number exactly; with a different seed, interval bounds within 0.02.

## Failure handling

If the runner exits non-zero, its log and partial outputs are kept, the cause is recorded in AMENDMENT-1.md, and a new run directory is used. The runner refuses to start if the seal is missing or changed, and refuses to overwrite results/extension/primary.json.

## Validation scope

Covers the released VAR forecasts only. It does not refit VAR, and says nothing about GRU, Transformer, foundation-model or graph-model rows, or about other test splits.

## Unrun

- The extension itself: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./src/run_extension.py`.
- VAR refit from the CSV (lag order not stated; training script not released).
- Novelty search.
