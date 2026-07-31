# -*- coding: utf-8 -*-
"""公开信息采集模块：Web 搜索（ddgs / DuckDuckGo），网络不可用时优雅降级。"""
import time
from typing import Callable, Dict, List, Optional

from .config import settings

LogFn = Optional[Callable[[str], None]]


def web_search(query: str, max_results: int = 5, log: LogFn = None) -> List[Dict[str, str]]:
    """执行一次 Web 搜索，返回 [{title, url, snippet}]。失败返回空列表。"""
    if not settings.ENABLE_WEB_SEARCH:
        return []
    try:
        from ddgs import DDGS
    except ImportError:
        try:
            from duckduckgo_search import DDGS  # 旧包名兼容
        except ImportError:
            if log:
                log("未安装 ddgs，跳过联网搜索")
            return []
    try:
        with DDGS(timeout=12) as ddgs:
            results = list(ddgs.text(query, max_results=max_results))
        out = []
        for r in results:
            out.append({
                "title": (r.get("title") or "").strip(),
                "url": (r.get("href") or r.get("url") or "").strip(),
                "snippet": (r.get("body") or r.get("snippet") or "").strip(),
            })
        return [r for r in out if r["title"] or r["snippet"]]
    except Exception as e:  # noqa: BLE001
        if log:
            log(f"搜索失败（{query[:30]}...）：{type(e).__name__}，本次改用模型内置知识")
        return []


def collect_for_competitor(
    competitor: str,
    topic: str,
    dimensions: List[str],
    log: LogFn = None,
) -> Dict[str, object]:
    """围绕单个竞品做多查询采集：概览 + 各分析维度。"""
    queries = [f"{competitor} {topic} 产品 介绍 特点"]
    for d in dimensions[:4]:
        queries.append(f"{competitor} {d}")
    seen, evidence = set(), []
    for q in queries:
        if log:
            log(f"检索：{q}")
        for r in web_search(q, max_results=4):
            if r["url"] in seen:
                continue
            seen.add(r["url"])
            evidence.append(r)
        time.sleep(0.4)  # 温和限速
        if len(evidence) >= 12:
            break
    return {"competitor": competitor, "query_count": len(queries), "evidence": evidence}
