# Feasibility

## Tools

- Python 3.12.13 (uv-managed CPython), uv 0.11.31 (Homebrew), macOS arm64.
- Pinned packages (environment/pyproject.toml, environment/uv.lock): numpy 2.2.6, pandas 2.2.3, scipy 1.15.3, statsmodels 0.14.4, pytest 8.3.5.
- Install commands actually used: `cd environment && uv lock && uv sync`.

## Inputs

- Repository UIUC-MONET-Projects/Benchmarking-Spatiotemporal-Forecast-Models at commit e218bf86ac7807f817ae455bffc9f00160e589c1 (no license file; used privately, never copied into this package).
- `data/post_processed/Dataset_perSampling_pernodeConfig.zip`, sha256 2e770f63a3e6a7f33f2e67df839d4a0f72937a92b405c0ae9f6351cc46cefdf9.
- `models/Baseline/Baseline_Results.zip`, sha256 52b598c76026b4b67c935a05fab3316de1de8f6f2ef224aa0b4a6362ec08497f; only the VAR folders are extracted.
- Both are extracted to the shared cache at `cache/datasets/iobt-stforecast-e218bf8` (15 MB). Per-file sha256 of the 20 arrays the runner reads: environment/inputs.sha256.

## Preflight

- `uv sync` succeeded; `pytest -q tests` gives 5 passed in 0.17 s.
- Baseline replay (scripts/baseline_replay.py) ran in 0.68 s, exit 0.
- Extension cost estimate: 10,000 block-bootstrap draws over 4 rates, under 1 minute on one CPU core. No GPU, no network, no credentials.

## Limits

- VAR refits are not possible as released (training script missing), so the study is a re-analysis of released forecasts, not a new model run.
