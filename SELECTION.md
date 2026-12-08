# Paper selection

Speed-first shortlist: 2 candidates, ordered by fit to the feasibility gate. The first one passed, so the second was not taken further. Candidates came from the arXiv author listing for Nahrstedt (export.arxiv.org, queried 2026-12-06), filtered to papers whose abstract links released code.

## Candidate 1: Evaluating Spatio-Temporal Forecasting Trade-offs Between Graph Neural Networks and Foundation Models

- Venue and year: BuildSys 2025 (12th ACM International Conference on Systems for Energy-Efficient Buildings, Cities, and Transportation), DOI 10.1145/3736425.3771958; arXiv 2511.05179v2
- Authors: Ragini Gupta, Naman Raina, Bo Chen, Li Chen, Claudiu Danilov, Josh Eckhardt, Keyshla Bernard, Klara Nahrstedt. Nahrstedt is last (senior) author, 8 of 8.
- Affiliations (from the paper's author block): Gupta, Raina, Chen (Bo) and Nahrstedt at University of Illinois Urbana-Champaign; Li Chen at University of Louisiana at Lafayette; Danilov, Eckhardt and Bernard at Boeing Research and Technology.
- Open access: https://arxiv.org/abs/2511.05179v2. Paper license: CC BY (the source sets `\setcopyright{cc}` and `\setcctype{by}`).
- Code: https://github.com/UIUC-MONET-Projects/Benchmarking-Spatiotemporal-Forecast-Models at commit e218bf86ac7807f817ae455bffc9f00160e589c1. The README says "MIT License - see LICENSE", but the repository has no LICENSE file. Treated as unlicensed: the code stays in private use only, and the mechanism is reimplemented.
- Released artifacts: preprocessed temperature CSVs for 15 configurations (5, 15, 30, 45, 60 minute sampling by 8, 16, 25 nodes), notebooks, and released inference outputs (y, y_hat and metrics per configuration) for VAR, GRU and Transformer, plus zipped STGNN results. The training script the notebooks call (`Benchmark_STGNN_for_STLF/SpatioTemporal_TS_with_Graph.py`) sits in a zip that is not in the repository.
- Data: IoBT meteorological data, 25 towers over a 10 km by 10 km area in New Mexico, 5-minute sampling over 9 days (2,604 rows per tower in the 5-minute CSV). Shipped inside the repository; no separate data license. Used locally, not redistributed.

Feasibility gate:
- Authorship: pass (senior author, UIUC affiliation verified in the paper).
- Access: pass (arXiv PDF and LaTeX source).
- Artifact: partial. Data and released outputs are present; the training script is missing, and the code has no license file. The VAR baseline needs no training and can be reimplemented from the paper's description (8-hour context, 4-hour horizon, 5/2/2 day split).
- Data: pass (public, in the repository, 1.7 MB zip).
- Compute fit: pass. VAR over 15 configurations with statsmodels runs in seconds on a CPU; a GRU with hidden size 64 on about 2,600 time steps per node trains in minutes. Moirai-small zero-shot inference (pip package uni2ts) is the optional heavier step. Conservative estimate for the primary run: under 10 minutes, about 20 with its clean rerun.
- Scale: pass. The full dataset is used; no downscaling is needed for the effect to show.
- Released-output check done in this stage: the released VAR metrics file for 15 minutes and 16 nodes gives MAE 2.146 and RMSE 3.037, matching Table 2 (2.15 / 3.04).
- Result: PASS.

Substance scores:
- Scientific value 30: 18. A controlled comparison across model classes; the headline is that sampling rate and node count change the ranking.
- Centrality 25: 18. IoT sensing and edge data acquisition sit in her stated research areas; not her core streaming line.
- Headroom 20: 14. Results come from one split with no seeds or variance reported, and the STGNN redundancy effect is a non-monotone pattern read from single runs, so a variance check is a clear next question.
- Scale invariance 15: 14. The full data fits on a laptop.
- Application and fit 10: 7. Pip-only tools, public data, CPU-sized.
- Total: 71 of 100.

## Candidate 2: QoS-QoE Translation with Large Language Model

- arXiv 2604.08703v1 (2026); authors Yingjie Yu, Mingyuan Wu, Ahmadreza Eslaminia, Lingzhi Zhao, Kaizhuo Yan, Klara Nahrstedt (last author, 6 of 6).
- Code and data are linked from https://yyu6969.github.io/qos-qoe-translation-page/. Licenses not read.
- Not evaluated further: candidate 1 passed first. From the abstract, the main result is supervised fine-tuning of LLMs, which is unlikely to fit the 30-minute CPU budget.

## Chosen paper

Chosen paper: Evaluating Spatio-Temporal Forecasting Trade-offs Between Graph Neural Networks and Foundation Models (arXiv 2511.05179v2, BuildSys 2025). It is the first candidate to pass the gate, and the baseline result in Table 2 can be checked against released outputs and reimplemented on a CPU in minutes from public data with pip tools.
