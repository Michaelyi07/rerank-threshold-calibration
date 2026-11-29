# -*- coding: utf-8 -*-
"""Config — env only (order convention). Fictional defaults, all overridable."""
from __future__ import annotations

import os

RERANK_TOP_N = int(os.environ.get("KB_RERANK_TOP_N", "8"))
RERANK_TIMEOUT = float(os.environ.get("KB_RERANK_TIMEOUT", "3.0"))
# Selected from the calibration report (see calibration_report.md); comment there
# cites the exact row. Default written here mirrors that operating point.
MIN_RERANK_SCORE = float(os.environ.get("KB_MIN_RERANK_SCORE", "0.4"))
GATEWAY_ENDPOINT = os.environ.get("KB_RERANK_GATEWAY_ENDPOINT", "")
