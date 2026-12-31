# Shared-tower check of the VAR node-count result

[Open the interactive study](https://harsh23kashyap.github.io/var-shared-tower-check/)

An independent study of one table in "Evaluating Spatio-Temporal Forecasting Trade-offs Between Graph Neural Networks and Foundation Models" (arXiv 2511.05179v2, BuildSys 2025). The paper forecasts temperature from a network of 25 sensor towers and reports, in Table 2, that a VAR model fed 25 towers has a lower error than one fed 8 towers. Those two numbers are averaged over different tower sets (25 towers versus 8), so part of the difference could come from which towers were scored.

## Question

Does the 25-node VAR still beat the 8-node VAR when both are scored on the same 8 towers?

## Finding

Yes. On the 8 towers that both runs forecast, the 25-node VAR has a lower mean absolute error than the 8-node VAR by 0.636 degrees C, pooled over the 15, 30, 45 and 60 minute rates (95% cluster-bootstrap interval 0.177 to 1.198; 11 of 11 four-hour blocks; 383 forecast origins; 10,000 draws). Table 2 reports a mean gap of 0.6375 over different tower sets. The control, the 8-node VAR on the same 8 towers, origins and horizons, has MAE 2.382, 2.597, 2.589 and 3.366 at 15, 30, 45 and 60 minutes; the 25-node VAR on those towers has 2.146, 2.075, 1.956 and 2.212. At 15 and 30 minutes alone the interval includes zero (2 of 4 rates).

Main limit: this scores the authors' released VAR forecasts. VAR was not refit, because the training script is not released and the lag order is not stated, and only one 2-day test segment exists.

## What was done

- Reproduced: the 15 VAR cells of Table 2 from the released outputs, all within 0.006 (worst 0.0054). Label: released-output replay.
- Extended and measured: the common-node rescoring above, under a protocol sealed before the run (PROTOCOL.md, results/freeze.json). Label: released-output replay, locally frozen.
- Checked: an independent validator (validate/) passes 70 of 70 checks and rejects 7 of 7 planted corruptions; a clean rerun matched 53 of 53 extension fields and 135 of 135 baseline fields, and a second seed moved interval bounds by at most 0.0133.
- Application: website/ is a static site with the question, the paper's result, the shared-tower result with its control, a rate selector, one comparison chart and a JSON export that carries provenance. Label: locally QA checked.

## Install and run

Requires uv and Python 3.12.

1. `cd environment && uv sync`
2. Get the data: clone https://github.com/UIUC-MONET-Projects/Benchmarking-Spatiotemporal-Forecast-Models at commit e218bf86ac7807f817ae455bffc9f00160e589c1, unzip `data/post_processed/Dataset_perSampling_pernodeConfig.zip` and the `VAR_*` folders of `models/Baseline/Baseline_Results.zip` into one folder, set `STUDY_DATA` to it, and check it with `shasum -a 256 -c environment/inputs.sha256` from that folder. The data is not copied here.
3. Tests: `environment/.venv/bin/python -m pytest -q tests`
4. Baseline replay: `environment/.venv/bin/python scripts/baseline_replay.py "$(mktemp -d)/replay.json"`
5. Validator: `environment/.venv/bin/python validate/validate_extension.py "$(mktemp -d)/validation.json"`
6. Rerun of the extension: `environment/.venv/bin/python src/run_extension.py` refuses to overwrite results/extension/primary.json; copy the package first to rerun it.
7. Site: `cd website && npm ci && npm run build && npm run check`, then `npm run preview` (serves on 127.0.0.1).

## Evidence labels

released-output replay (baseline and extension), locally frozen (protocol), separately implemented local validation, clean rerun, locally QA checked (site), awaiting deployment (hosting).

## Limits

- No refit of VAR; the released forecasts are scored as they are.
- One 2-day test segment with 11 blocks, so the interval is wide even though its sign is clear.
- Only the first 8 towers of one fixed order are shared by both runs.
- Not covered: 16-node runs, the 5-minute rate (used as a development slice before the seal), and the GRU, Transformer, foundation-model and graph-model rows.

## Licenses and credits

Our code is MIT (LICENSE). The paper is CC BY. The paper's code repository has no license file, so none of its code is copied here; see DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

This study was prepared with AI assistance and checked by its author. It is not affiliated with or endorsed by the paper's authors or the University of Illinois.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
