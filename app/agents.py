# -*- coding: utf-8 -*-
"""多 Agent 定义：规划师 / 调研员 / 分析师 / 撰稿人。全部经 Hy3 API 完成推理。"""
import json
from typing import Callable, Dict, List, Optional

from . import hy3

LogFn = Optional[Callable[[str], None]]

AGENT_META = {
    "planner":    {"name": "规划师 Plan",     "emoji": "🧭", "role": "拆解调研目标，确定竞品对象与分析维度"},
    "researcher": {"name": "调研员 Scout",    "emoji": "🔍", "role": "检索公开信息并提炼竞品资料卡片"},
    "analyst":    {"name": "分析师 Insight",  "emoji": "📊", "role": "横向对比，产出结构化结论与评分"},
    "writer":     {"name": "撰稿人 Report",   "emoji": "✍️", "role": "撰写结构化竞品分析报告"},
}

SYS_BASE = (
    "你是一支专业竞品调研小组中的成员，输出必须严谨、基于证据、不编造数据；"
    "信息不足时明确说明“公开信息有限”。始终使用简体中文。"
)


# ---------------- 规划师 ----------------
def run_planner(topic: str, competitors: List[str], focus: str, log: LogFn = None) -> Dict:
    comp_hint = "、".join(competitors) if competitors else "（由你根据主题自动识别 3-5 个代表性竞品）"
    focus_hint = focus or "（由你设定 4-6 个通用且关键的分析维度）"
    if log:
        log("正在拆解调研目标，制定调研方案…")
    messages = [
        {"role": "system", "content": SYS_BASE + "你是小组的规划师，负责制定调研方案。"},
        {"role": "user", "content": f"""调研主题：{topic}
指定竞品对象：{comp_hint}
指定分析维度：{focus_hint}

请输出调研方案，严格输出 JSON（不要输出其他内容）：
{{
  "competitors": ["竞品A", "竞品B", "竞品C"],
  "dimensions": ["维度1", "维度2", "维度3", "维度4", "维度5"],
  "questions": ["本次调研要回答的 3-5 个关键问题"]
}}
要求：competitors 为 3-5 个真实存在的产品/公司名（使用广为人知的官方名称）；dimensions 为 4-6 个。"""},
    ]
    plan = hy3.chat_json(messages, max_tokens=1200,
                         on_retry=lambda r: log and log("规划输出格式异常，已自动纠偏重试"))
    plan["competitors"] = [str(c).strip() for c in plan.get("competitors", []) if str(c).strip()][:5]
    plan["dimensions"] = [str(d).strip() for d in plan.get("dimensions", []) if str(d).strip()][:6]
    plan["questions"] = [str(q).strip() for q in plan.get("questions", []) if str(q).strip()][:5]
    if len(plan["competitors"]) < 2:
        raise hy3.Hy3Error("规划师未能识别出足够的竞品对象")
    if not plan["dimensions"]:
        plan["dimensions"] = ["核心功能", "产品定位", "价格策略", "目标用户"]
    if log:
        log(f"方案确定：{len(plan['competitors'])} 个竞品 × {len(plan['dimensions'])} 个维度")
    return plan


# ---------------- 调研员 ----------------
def run_researcher(competitor: str, topic: str, dimensions: List[str],
                   evidence: List[Dict[str, str]], log: LogFn = None) -> Dict:
    """基于搜索证据（可能为空）提炼单个竞品的资料卡片。"""
    if evidence:
        ev_text = "\n".join(
            f"[{i+1}] {e['title']}\n{e['snippet']}\n来源: {e['url']}"
            for i, e in enumerate(evidence[:12])
        )
        source_note = "以下来自公开网络检索结果"
    else:
        ev_text = "（本次未获取到网络检索结果，请基于你的内置知识作答，并在 overview 开头标注“基于模型内置知识”）"
        source_note = "未获得网络检索结果"
    if log:
        log(f"提炼「{competitor}」资料卡片（证据 {len(evidence)} 条）…")
    messages = [
        {"role": "system", "content": SYS_BASE + "你是小组的调研员，负责把零散公开信息提炼成结构化资料卡片。"},
        {"role": "user", "content": f"""调研主题：{topic}
竞品对象：{competitor}
分析维度：{"、".join(dimensions)}

{source_note}：
{ev_text}

请输出该竞品的资料卡片，严格输出 JSON：
{{
  "name": "{competitor}",
  "overview": "100 字以内的产品概述",
  "highlights": ["围绕各分析维度的关键事实要点，4-8 条，每条 30 字以内"],
  "sources": ["引用到的来源 URL，最多 5 个，没有则为空数组"]
}}"""},
    ]
    card = hy3.chat_json(messages, max_tokens=1500,
                         on_retry=lambda r: log and log(f"「{competitor}」卡片格式异常，已自动纠偏"))
    card.setdefault("name", competitor)
    card["highlights"] = [str(h).strip() for h in card.get("highlights", []) if str(h).strip()][:8]
    card["sources"] = [str(s).strip() for s in card.get("sources", []) if str(s).strip()][:5]
    return card


# ---------------- 分析师 ----------------
def run_analyst(topic: str, plan: Dict, cards: List[Dict], log: LogFn = None) -> Dict:
    if log:
        log("正在横向对比各竞品，生成结构化结论与评分…")
    cards_text = json.dumps(cards, ensure_ascii=False, indent=1)
    messages = [
        {"role": "system", "content": SYS_BASE + "你是小组的分析师，负责横向对比并给出有依据的评分。"},
        {"role": "user", "content": f"""调研主题：{topic}
分析维度：{"、".join(plan["dimensions"])}
竞品资料卡片：
{cards_text}

请输出结构化对比结论，严格输出 JSON：
{{
  "matrix": [
    {{"dimension": "维度名", "items": [{{"competitor": "竞品名", "summary": "该维度表现一句话", "score": 7}}]}}
  ],
  "profiles": [
    {{"competitor": "竞品名", "strengths": ["优势1", "优势2"], "weaknesses": ["劣势1", "劣势2"]}}
  ],
  "verdict": "150 字以内的总体结论：各竞品差异化定位与选型建议"
}}
要求：matrix 覆盖每个维度 × 每个竞品；score 为 1-10 整数，评分须体现差异、避免清一色高分。"""},
    ]
    result = hy3.chat_json(messages, max_tokens=4000,
                           on_retry=lambda r: log and log("分析结论格式异常，已自动纠偏重试"))
    result.setdefault("matrix", [])
    result.setdefault("profiles", [])
    result.setdefault("verdict", "")
    if log:
        log(f"对比矩阵完成：{len(result['matrix'])} 个维度，{len(result['profiles'])} 个竞品画像")
    return result


# ---------------- 撰稿人 ----------------
def writer_messages(topic: str, plan: Dict, cards: List[Dict], comparison: Dict) -> List[Dict[str, str]]:
    context = json.dumps(
        {"plan": plan, "cards": cards, "comparison": comparison},
        ensure_ascii=False, indent=1,
    )
    return [
        {"role": "system", "content": SYS_BASE + "你是小组的撰稿人，负责输出专业、克制、有据可依的竞品分析报告。"},
        {"role": "user", "content": f"""基于以下调研中产数据，撰写一份 Markdown 竞品分析报告。

调研主题：{topic}
中产数据（JSON）：
{context}

报告结构要求：
# {topic} · 竞品分析报告
## 一、调研概览（对象、维度、方法一句话说明）
## 二、竞品速览对比表（Markdown 表格：维度 × 竞品，单元格 15 字以内）
## 三、分维度深度对比（每个维度一个小节，引用具体事实）
## 四、各竞品优劣势（每个竞品一个小节，列点）
## 五、结论与选型建议（分场景给出建议）
## 六、信息来源（列出引用到的 URL；若部分结论基于模型内置知识，请注明）
要求：全文 1200-2000 字；只输出 Markdown 正文，不要额外解释。"""},
    ]
