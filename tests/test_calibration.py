# -*- coding: utf-8 -*-
"""AC2/AC3: >=5 thresholds with precision/recall; default threshold in config cited from report."""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from calibrate import markdown_table, sweep
from src.config import MIN_RERANK_SCORE
from src.labels import generate

ROOT = Path(__file__).resolve().parents[1]


def test_at_least_50_fictional_labels():
    labels = generate()
    assert len(labels) >= 50
    assert set(labels[0]) == {"query", "slice", "relevant"}
    assert {r["relevant"] for r in labels} == {0, 1}


def test_report_has_5_thresholds_with_precision_recall():
    rows = sweep(generate(), [0.3, 0.4, 0.5, 0.6, 0.7])
    assert len(rows) >= 5
    for r in rows:
        for k in ("threshold", "precision", "recall", "f1", "kept"):
            assert k in r
        assert 0.0 <= r["precision"] <= 1.0
        assert 0.0 <= r["recall"] <= 1.0
    table = markdown_table(rows)
    assert "precision" in table and "recall" in table


def test_default_threshold_is_f1_optimal_and_cited():
    """Config default must equal the F1-optimal report row (data-backed choice)."""
    rows = sweep(generate(), [0.3, 0.4, 0.5, 0.6, 0.7])
    best = max(rows, key=lambda r: r["f1"])
    assert MIN_RERANK_SCORE == best["threshold"], \
        f"config={MIN_RERANK_SCORE} but max-F1 row={best['threshold']} (f1={best['f1']})"
    report = (ROOT / "calibration_report.md").read_text(encoding="utf-8")
    assert f"{MIN_RERANK_SCORE:.2f}" in report          # selected row present
    assert "highest F1" in report                       # rationale matches data
    assert "KB_MIN_RERANK_SCORE" in report              # config key cited
