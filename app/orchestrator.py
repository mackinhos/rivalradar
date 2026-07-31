# -*- coding: utf-8 -*-
"""Orchestrator：编排 4 个 Agent 的全链路协作，以事件流（dict 生成器）对外输出。

管线：规划师 → 调研员（多竞品并行：搜索 + Hy3 提炼）→ 分析师 → 撰稿人（流式）
"""
import queue
import time
from concurrent.futures import ThreadPoolExecutor
from typing import Dict, Generator, List, Tuple

from . import agents, hy3
from .config import settings
from .demo_mode import demo_pipeline
from .search import collect_for_competitor

Event = Dict


def ev(type_: str, **kw) -> Event:
    e = {"type": type_, "ts": round(time.time(), 1)}
    e.update(kw)
    return e


def run_pipeline(topic: str, competitors: List[str], focus: str) -> Generator[Event, None, None]:
    if not settings.hy3_ready():
        yield ev("status", mode="demo",
                 msg="未检测到 HY3_API_KEY，进入演示模式（内置样例数据；配置 .env 后即为真实 Hy3 全链路）")
        yield from demo_pipeline(topic, competitors, focus)
        return
    yield from _live_pipeline(topic, competitors, focus)


# ---------------------------------------------------------------- live
def _live_pipeline(topic: str, competitors: List[str], focus: str) -> Generator[Event, None, None]:
    yield ev("status", mode="live", msg=f"已连接 Hy3（{settings.HY3_MODEL}），数字调研小组开工")

    # ---- 1. 规划师 ----
    yield ev("agent_start", agent="planner")
    logq: List[Tuple[str, str]] = []
    try:
        plan = agents.run_planner(topic, competitors, focus,
                                  log=lambda m: logq.append(("planner", m)))
    except Exception as e:  # noqa: BLE001
        yield ev("error", agent="planner", msg=f"规划阶段失败：{e}")
        return
    for a, m in logq:
        yield ev("agent_log", agent=a, msg=m)
    yield ev("plan", data=plan)
    yield ev("agent_done", agent="planner")

    # ---- 2. 调研员（按竞品并行）----
    yield ev("agent_start", agent="researcher")
    q: "queue.Queue[Event]" = queue.Queue()

    def work(comp: str):
        def lg(m: str):
            q.put(ev("agent_log", agent="researcher", msg=m))
        try:
            collected = collect_for_competitor(comp, topic, plan["dimensions"], log=lg)
            q.put(ev("evidence", competitor=comp, count=len(collected["evidence"])))
            card = agents.run_researcher(comp, topic, plan["dimensions"],
                                         collected["evidence"], log=lg)
            q.put(ev("card", data=card))
            return card
        except Exception as e:  # noqa: BLE001
            lg(f"「{comp}」调研失败（已跳过）：{e}")
            return None

    with ThreadPoolExecutor(max_workers=3) as pool:
        futs = [pool.submit(work, c) for c in plan["competitors"]]
        while True:
            try:
                yield q.get(timeout=0.3)
            except queue.Empty:
                if all(f.done() for f in futs):
                    break
        while not q.empty():
            yield q.get()
        cards = [c for c in (f.result() for f in futs) if c]

    if not cards:
        yield ev("error", agent="researcher", msg="所有竞品调研均失败，请检查网络或稍后重试")
        return
    yield ev("agent_done", agent="researcher")

    # ---- 3. 分析师 ----
    yield ev("agent_start", agent="analyst")
    logq = []
    try:
        comparison = agents.run_analyst(topic, plan, cards,
                                        log=lambda m: logq.append(("analyst", m)))
    except Exception as e:  # noqa: BLE001
        yield ev("error", agent="analyst", msg=f"分析阶段失败：{e}")
        return
    for a, m in logq:
        yield ev("agent_log", agent=a, msg=m)
    yield ev("comparison", data=comparison)
    yield ev("agent_done", agent="analyst")

    # ---- 4. 撰稿人（流式）----
    yield ev("agent_start", agent="writer")
    yield ev("agent_log", agent="writer", msg="基于结构化结论撰写报告，流式输出中…")
    messages = agents.writer_messages(topic, plan, cards, comparison)
    full: List[str] = []
    try:
        for piece in hy3.chat_stream(messages, max_tokens=8192):
            full.append(piece)
            yield ev("report_chunk", text=piece)
    except Exception as e:  # noqa: BLE001
        yield ev("error", agent="writer", msg=f"报告生成失败：{e}")
        return
    yield ev("agent_done", agent="writer")
    yield ev(
        "done",
        report="".join(full),
        plan=plan,
        comparison=comparison,
        cards=[{"name": c.get("name"), "sources": c.get("sources", [])} for c in cards],
    )
