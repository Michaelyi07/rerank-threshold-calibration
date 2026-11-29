# -*- coding: utf-8 -*-
"""AC1: gateway stub contract; timeout/error -> degraded with degraded=true."""
from __future__ import annotations

import time

import pytest

from src.config import RERANK_TOP_N
from src.reranker import GatewayAdapter, rerank_with_fallback

CANDIDATES = ["会议室预约规则", "路演厅开放时间", "完全不相干的内容", "洽谈室收费标准",
              "共享工位说明", "活动场地排期", "展示区介绍", "会员权益汇总", "资源对接流程", "第九个候选"]


def test_stub_contract_order_preserving_0_to_1():
    client = lambda q, c: [0.1, 0.9, 0.5, 0.3, 0.2, 0.8, 0.4, 0.6, 0.7, 0.0]
    gw = GatewayAdapter(client=client)
    scores = gw.rerank("会议室预约", CANDIDATES)
    assert len(scores) == len(CANDIDATES)
    assert all(0.0 <= s <= 1.0 for s in scores)
    assert scores[1] == 0.9  # input order preserved (not sorted here)


def test_timeout_switches_to_degraded_and_marks_flag():
    def slow(q, c):
        time.sleep(0.05)
        return [0.0] * len(c)
    gw = GatewayAdapter(client=slow, timeout=0.001)
    scored, degraded = rerank_with_fallback("会议室预约", CANDIDATES, gateway=gw, top_n=RERANK_TOP_N)
    assert degraded is True
    assert all(s.degraded for s in scored)


def test_error_switches_to_degraded():
    def boom(q, c):
        raise RuntimeError("gateway down")
    gw = GatewayAdapter(client=boom)
    scored, degraded = rerank_with_fallback("会议室预约", CANDIDATES, gateway=gw, top_n=RERANK_TOP_N)
    assert degraded is True
    assert all(s.degraded for s in scored)


def test_healthy_run_not_degraded_and_top8():
    gw = GatewayAdapter(client=lambda q, c: [0.5] * len(c))
    scored, degraded = rerank_with_fallback("q", CANDIDATES, gateway=gw, top_n=8)
    assert degraded is False
    assert not any(s.degraded for s in scored)
    assert len(scored) == 8  # top-8 cut


def test_scores_never_content_or_amounts():
    """Scores are floats in [0,1]; no text/amount fields in Scored."""
    from src.reranker import Scored
    fields = set(Scored.__dataclass_fields__)
    assert fields == {"index", "candidate", "score", "degraded"}
    assert "amount" not in fields and "text" not in fields
