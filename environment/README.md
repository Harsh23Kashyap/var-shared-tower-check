# Environment setup

1. Install uv (https://docs.astral.sh/uv/) and let it fetch CPython 3.12.
2. `cd environment && uv sync` installs the exact versions in uv.lock into environment/.venv.
3. Clone https://github.com/UIUC-MONET-Projects/Benchmarking-Spatiotemporal-Forecast-Models and check out e218bf86ac7807f817ae455bffc9f00160e589c1.
4. Unzip `data/post_processed/Dataset_perSampling_pernodeConfig.zip` and the `VAR_*` folders of `models/Baseline/Baseline_Results.zip` into one directory, and point `STUDY_DATA` at it (default: the shared cache path in src/common.py).
5. Check the arrays: `shasum -a 256 -c inputs.sha256` from that directory.
6. Tests: `.venv/bin/python -m pytest -q ../tests`. Baseline: `.venv/bin/python ../scripts/baseline_replay.py <new output json>`.
