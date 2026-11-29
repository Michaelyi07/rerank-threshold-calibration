# Rerank Threshold Calibration Report

Labels: 72 fictional (query, slice, relevant) triples. Scores from deterministic keyword-overlap scorer (offline reproducible).

Precision = TP/(TP+FP), Recall = TP/(TP+FN), kept = TP+FP, positive = score >= threshold.

| threshold | precision | recall | f1 | kept | tp/fp/fn |
|---|---|---|---|---|---|
| 0.30 | 0.7778 | 0.7778 | 0.7778 | 36 | 28/8/8 |
| 0.40 | 0.7857 | 0.6111 | 0.6875 | 28 | 22/6/14 |
| 0.50 | 0.8421 | 0.4444 | 0.5818 | 19 | 16/3/20 |
| 0.60 | 0.8571 | 0.3333 | 0.4800 | 14 | 12/2/24 |
| 0.70 | 0.8571 | 0.1667 | 0.2791 | 7 | 6/1/30 |

Selected default: KB_MIN_RERANK_SCORE = 0.30 — the row with the highest F1 (0.7778) AND highest recall (0.7778) among the five thresholds. Its precision (0.7778) is close to the 0.40 row's 0.7857, while recall is much higher (0.7778 vs 0.6111); the downstream sufficiency gate / refusal handles residual low-precision cases. Re-calibrate when the real gateway model lands.
