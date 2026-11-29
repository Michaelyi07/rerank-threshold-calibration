# -*- coding: utf-8 -*-
"""Config — env only (order convention). Fictional defaults, all overridable."""
from __future__ import annotations

import os

RERANK_TOP_N = int(os.environ.get("KB_RERANK_TOP_N", "8"))
RERANK_TIMEOUT = float(os.environ.get("KB_RERANK_TIMEOUT", "3.0"))
# Default = the row with the highest F1 AND highest recall in the 5-threshold
# sweep (row 0.30: f1=0.7778, recall=0.7778). Precision 0.7778 is close to the
# 0.40 row's 0.7857; downstream sufficiency/refusal handles residual low precision.
# Source: calibration_report.md "Selected default: KB_MIN_RERANK_SCORE = 0.30".
MIN_RERANK_SCORE = float(os.environ.get("KB_MIN_RERANK_SCORE", "0.3"))
GATEWAY_ENDPOINT = os.environ.get("KB_RERANK_GATEWAY_ENDPOINT", "")
