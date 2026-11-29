# -*- coding: utf-8 -*-
"""Deterministic keyword-overlap scorer (used by degraded path & calibration).

jieba tokenization; score = |q ∩ c| / |q| in [0,1]. No external calls.
"""
from __future__ import annotations

import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

import jieba


def _tokens(text: str) -> set[str]:
    return {t.strip() for t in jieba.cut(text or "") if t.strip() and not t.strip().isspace()}


def keyword_overlap_score(query: str, candidate: str) -> float:
    q = _tokens(query)
    if not q:
        return 0.0
    return min(1.0, len(q & _tokens(candidate)) / len(q))
