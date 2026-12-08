# Ideas

## Candidates

1. Common-node rescoring of the VAR node-count effect: score the 8-node and 25-node released forecasts on the same 8 towers, using released outputs only. No retraining, minutes of CPU.
2. Split stability of the Table 2 ranking: refit VAR on rolling 5/2/2 day origins and check whether VAR still beats GRU at 15 to 60 minutes. Needs our own VAR and GRU fits and a lag order the paper does not give.
3. Per-tower error decomposition for the foundation models: check whether Moirai's lead in Table 3 comes from a few towers. Needs Moirai inference, heavier.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is the source paper itself, arXiv 2511.05179v2, whose Appendix B selects node subsets by agglomerative clustering but never scores different node counts on a shared tower set.

## Chosen hypothesis

Candidate 1. Mechanism: Table 2's MAE for K nodes is the mean over K scored towers, so a K = 25 cell can look better than K = 8 because the extra 17 towers are easier to forecast, not because the 8 original towers gain from extra inputs. Hypothesis H1 (input-side benefit): on the 8 shared towers, the 8-node VAR's MAE exceeds the 25-node VAR's by at least half the reported mean gap (0.32 of 0.64 degrees C, averaged over 15, 30, 45 and 60 minutes), with a 95% interval above zero. Rival H0 (composition artifact): the interval lies entirely below 0.32. The two predict different signs for the composition term (25-node MAE on all towers minus 25-node MAE on the first 8): near zero or positive under H1, clearly negative under H0.
