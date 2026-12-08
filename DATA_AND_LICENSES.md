# Data and licenses

| Item | Source | License | How it is used here |
|---|---|---|---|
| Paper, arXiv 2511.05179v2 | https://arxiv.org/abs/2511.05179v2 | CC BY (stated in the paper source) | Cited; Table 2 VAR values copied into src/common.py with attribution. The PDF and LaTeX are not redistributed. |
| Code and data repository, commit e218bf86ac7807f817ae455bffc9f00160e589c1 | https://github.com/UIUC-MONET-Projects/Benchmarking-Spatiotemporal-Forecast-Models | No LICENSE file (the README says MIT, but no license text is present) | Read only. None of its code is copied; the scoring is reimplemented. |
| Preprocessed temperature CSVs and released VAR outputs | same repository, `data/post_processed/Dataset_perSampling_pernodeConfig.zip` and `models/Baseline/Baseline_Results.zip` | None stated | Not redistributed. Users fetch them from the repository; environment/inputs.sha256 pins each array. results/ holds only derived error metrics. |
| Our code, docs and site | this package | MIT (LICENSE) | |
| Vite and TypeScript (build only) | npm | MIT and Apache 2.0 | Build dependencies, not shipped in website/dist. |
