# -*- coding: utf-8 -*-
"""Regenerate the committed fictional label set (deterministic)."""
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

from src.labels import write_labels

if __name__ == "__main__":
    n = write_labels(Path("labels.json"))
    print(f"labels written: labels.json ({n} rows)")
