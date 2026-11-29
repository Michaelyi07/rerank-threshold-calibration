# -*- coding: utf-8 -*-
"""Fictional label generator: >=50 (query, slice, relevant) triples.

Deterministic; committed as labels.json via generate_labels.py. All fictional.
"""
from __future__ import annotations

import json
from pathlib import Path

# Fictional domain vocabulary (member-space knowledge base, no real entities).
QUERY_TEMPLATES = [
    "如何预约{asset}", "会员{asset}的使用规则", "{asset}的开放时间",
    "{asset}收费标准是什么", "资源对接{asset}流程", "{asset}权益说明",
]
ASSETS = ["会议室", "路演厅", "洽谈室", "共享工位", "活动场地", "展示区"]

# Each query has one relevant slice (keyword-rich) and one or more distractors.
DESCRIPTORS = [
    "提供预约与使用规则，含开放时间与收费标准",
    "介绍会员权益与资源对接流程，含注意事项",
    "说明场地设施与服务范围，需提前登记",
    "列出活动排期与联系人，按季度更新",
]


def generate() -> list[dict]:
    rows: list[dict] = []
    for qi, q_tpl in enumerate(QUERY_TEMPLATES):
        for ai, asset in enumerate(ASSETS):
            q = q_tpl.format(asset=asset)
            # relevant slice: contains the asset keyword and matching descriptor
            rel = f"{asset} {DESCRIPTORS[(qi + ai) % len(DESCRIPTORS)]}"
            # distractor slice: a different asset
            other = ASSETS[(ai + 3) % len(ASSETS)]
            dis = f"{other} {DESCRIPTORS[(qi + ai + 1) % len(DESCRIPTORS)]}"
            rows.append({"query": q, "slice": rel, "relevant": 1})
            rows.append({"query": q, "slice": dis, "relevant": 0})
    return rows  # 6 templates x 6 assets x 2 = 72 labels


def write_labels(path: Path) -> int:
    rows = generate()
    path.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    return len(rows)
