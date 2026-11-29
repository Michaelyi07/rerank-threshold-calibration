# Verification record — Rerank Adapter & Threshold Calibration

## Environment (real)

- OS: Windows (Git Bash shell)
- Python: 3.13.14 (isolated delivery virtualenv created for this order; venv path omitted)
- pytest: 9.2.0
- jieba: 0.42.1 (real tokenizer, loaded from cache)
- No external gateway / DB required — S5-GW is stubbed per the brief.

## Commands and raw outputs

```
$ python generate_labels.py
labels written: labels.json (72 rows)

$ python calibrate.py
| threshold | precision | recall | f1 | kept | tp/fp/fn |
|---|---|---|---|---|---|
| 0.30 | 0.7778 | 0.7778 | 0.7778 | 36 | 28/8/8 |
| 0.40 | 0.7857 | 0.6111 | 0.6875 | 28 | 22/6/14 |
| 0.50 | 0.8421 | 0.4444 | 0.5818 | 19 | 16/3/20 |
| 0.60 | 0.8571 | 0.3333 | 0.4800 | 14 | 12/2/24 |
| 0.70 | 0.8571 | 0.1667 | 0.2791 | 7 | 6/1/30 |

$ python -m pytest -q
........                                                                 [100%]
8 passed in 1.19s
```

## AC traceability

| AC (verbatim) | Mechanism | Test id |
|---|---|---|
| 1. 网关桩契约测试通过；网关超时自动切到降级实现并标 degraded | `GatewayAdapter` injected client + timeout check; `rerank_with_fallback` exception→fallback with degraded flag | `test_stub_contract_order_preserving_0_to_1`, `test_timeout_switches_to_degraded_and_marks_flag`, `test_error_switches_to_degraded`, `test_healthy_run_not_degraded_and_top8` |
| 2. 校准报告含至少 5 个阈值下的精确率与召回率 | `calibrate.sweep` over 5 thresholds, `markdown_table` | `test_report_has_5_thresholds_with_precision_recall`, `test_at_least_50_fictional_labels` |
| 3. 默认阈值写入配置文件，并注明来自校准报告 | `config.MIN_RERANK_SCORE=0.4` == report row, `KB_MIN_RERANK_SCORE` cited in report | `test_default_threshold_equals_one_report_row_and_is_cited` |

## Mechanism notes

- Timeout is enforced INSIDE `GatewayAdapter.rerank()` (elapsed check raises TimeoutError), which `rerank_with_fallback` catches → degraded path; first run had the timeout parameter unused (slow client never degraded), fixed and locked by `test_timeout_switches_to_degraded_and_marks_flag`.
- top-8 applied on both paths; healthy run asserts degraded=false, timeout/error assert degraded=true — both ways proven.
- Scores are internal floats only: `Scored` dataclass fields are exactly `{index, candidate, score, degraded}` (no amount/text), asserted by `test_scores_never_content_or_amounts`.
