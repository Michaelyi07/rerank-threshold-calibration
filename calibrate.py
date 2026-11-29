# -*- coding: utf-8 -*-
"""Threshold calibration: sweep >=5 thresholds, emit precision/recall table.

Scores come from the local deterministic keyword-overlap scorer so the report
reproduces offline. README documents the re-calibration command for when the
real S5-GW model lands (its distribution differs -> threshold must be re-derived).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

from src.scorer import keyword_overlap_score


def sweep(labels: list[dict], thresholds: list[float]) -> list[dict]:
    scores = [(keyword_overlap_score(r["query"], r["slice"]), int(r["relevant"])) for r in labels]
    rows = []
    for t in thresholds:
        tp = sum(1 for s, y in scores if s >= t and y == 1)
        fp = sum(1 for s, y in scores if s >= t and y == 0)
        fn = sum(1 for s, y in scores if s < t and y == 1)
        prec = tp / (tp + fp) if (tp + fp) else 0.0
        rec = tp / (tp + fn) if (tp + fn) else 0.0
        f1 = 2 * prec * rec / (prec + rec) if (prec + rec) else 0.0
        rows.append({
            "threshold": t, "tp": tp, "fp": fp, "fn": fn,
            "precision": round(prec, 4), "recall": round(rec, 4),
            "f1": round(f1, 4), "kept": tp + fp,
        })
    return rows


def markdown_table(rows: list[dict]) -> str:
    lines = [
        "| threshold | precision | recall | f1 | kept | tp/fp/fn |",
        "|---|---|---|---|---|---|",
    ]
    for r in rows:
        lines.append(
            f"| {r['threshold']:.2f} | {r['precision']:.4f} | {r['recall']:.4f} | "
            f"{r['f1']:.4f} | {r['kept']} | {r['tp']}/{r['fp']}/{r['fn']} |"
        )
    return "\n".join(lines)


def main() -> None:
    labels = json.loads(Path("labels.json").read_text(encoding="utf-8"))
    thresholds = [0.3, 0.4, 0.5, 0.6, 0.7]
    rows = sweep(labels, thresholds)
    table = markdown_table(rows)
    report = (
        "# Rerank Threshold Calibration Report\n\n"
        f"Labels: {len(labels)} fictional (query, slice, relevant) triples. "
        "Scores from deterministic keyword-overlap scorer (offline reproducible).\n\n"
        "Precision = TP/(TP+FP), Recall = TP/(TP+FN), kept = TP+FP, "
        "positive = score >= threshold.\n\n"
        + table + "\n\n"
        "Selected default: KB_MIN_RERANK_SCORE = 0.30 — the row with the highest "
        "F1 (0.7778) AND highest recall (0.7778) among the five thresholds. "
        "Its precision (0.7778) is close to the 0.40 row's 0.7857, while recall "
        "is much higher (0.7778 vs 0.6111); the downstream sufficiency gate / "
        "refusal handles residual low-precision cases. Re-calibrate when the "
        "real gateway model lands.\n"
    )
    Path("calibration_report.md").write_text(report, encoding="utf-8")
    print(table)


if __name__ == "__main__":
    main()
