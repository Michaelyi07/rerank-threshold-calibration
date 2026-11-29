# -*- coding: utf-8 -*-
"""Reranker protocol + two implementations + top-N cut.

Rerank scores are INTERNAL ordering only: never content, never written to the
review queue, never sent externally. AI computes no amounts.
"""
from __future__ import annotations

import sys
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Callable, Protocol

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

from .config import RERANK_TIMEOUT, RERANK_TOP_N
from .scorer import keyword_overlap_score


@dataclass
class Scored:
    index: int
    candidate: str
    score: float
    degraded: bool = False


class Reranker(Protocol):
    """rerank(query, candidates) -> 0-1 scores (input order)."""

    def rerank(self, query: str, candidates: list[str]) -> list[float]: ...


class GatewayAdapter:
    """Calls the S5-GW rerank model (cloud or VPC self-hosted). Stubbed first.

    The adapter only knows the endpoint contract: a callable taking
    (query, candidates) -> list[float]. README names the swap point to the real
    S5-GW client.
    """

    def __init__(self, client: Callable[[str, list[str]], list[float]] | None = None,
                 timeout: float | None = None) -> None:
        self._client = client
        self.timeout = RERANK_TIMEOUT if timeout is None else timeout
        self.last_error: str | None = None

    def rerank(self, query: str, candidates: list[str]) -> list[float]:
        if self._client is None:
            raise RuntimeError("gateway client not configured (stub)")
        started = time.monotonic()
        scores = self._client(query, list(candidates))
        if time.monotonic() - started > self.timeout:
            raise TimeoutError(f"gateway rerank exceeded {self.timeout}s")
        if len(scores) != len(candidates):
            raise ValueError("gateway returned wrong score count")
        return [float(max(0.0, min(1.0, s))) for s in scores]


class DegradedReranker:
    """Keyword-overlap scoring scaled to [0,1]; used when gateway unavailable."""

    def rerank(self, query: str, candidates: list[str]) -> list[float]:
        return [keyword_overlap_score(query, c) for c in candidates]


def rerank_with_fallback(
    query: str,
    candidates: list[str],
    *,
    gateway: Reranker,
    fallback: Reranker | None = None,
    top_n: int | None = None,
) -> tuple[list[Scored], bool]:
    """Run gateway; on timeout/error switch to degraded path.

    Returns (scored_list_in_input_order_truncated_to_top_n, degraded_flag).
    """
    fallback = fallback or DegradedReranker()
    top_n = RERANK_TOP_N if top_n is None else top_n
    degraded = False

    started = time.monotonic()
    try:
        scores = gateway.rerank(query, candidates)
    except Exception:
        scores = fallback.rerank(query, candidates)
        degraded = True
    # Use the gateway's own timeout when available so the two checks agree;
    # fall back to the global default for custom Reranker implementations.
    effective_timeout = getattr(gateway, "timeout", RERANK_TIMEOUT)
    if time.monotonic() - started > effective_timeout and not degraded:
        # a slow-but-successful gateway also degrades (timeout semantics)
        scores = fallback.rerank(query, candidates)
        degraded = True

    scored = [
        Scored(index=i, candidate=c, score=float(s), degraded=degraded)
        for i, (c, s) in enumerate(zip(candidates, scores))
    ]
    # top-N cut on BOTH paths; stable by (-score, index)
    scored.sort(key=lambda x: (-x.score, x.index))
    return scored[:top_n], degraded
