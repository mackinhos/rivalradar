# -*- coding: utf-8 -*-
"""演示模式：未配置 HY3_API_KEY 时，用内置样例数据跑通完整交互链路。
所有产出均标注为演示数据；配置 .env 后即切换为真实 Hy3 全链路。"""
import time
from typing import Dict, Generator, List


def ev(type_: str, **kw) -> Dict:
    e = {"type": type_, "ts": round(time.time(), 1)}
    e.update(kw)
    return e

DEMO = {
    "competitors": ["GitHub Copilot", "Cursor", "通义灵码", "CodeBuddy"],
    "dimensions": ["核心功能", "模型能力", "IDE 集成", "价格策略", "目标用户"],
    "questions": ["各家产品的差异化定位是什么？", "企业选型应关注哪些维度？", "免费与付费方案的边界在哪？"],
}

CARDS = [
    {"name": "GitHub Copilot",
     "overview": "GitHub 与 OpenAI 联合推出的 AI 编程助手，深度集成 GitHub 生态，全球用户规模最大。",
     "highlights": ["代码补全与对话式编程成熟", "支持多主流 IDE", "企业版提供组织策略管理", "与 GitHub 仓库/PR 流程联动紧密"],
     "sources": ["https://github.com/features/copilot"]},
    {"name": "Cursor",
     "overview": "以 AI 原生体验著称的独立 IDE，主打 Agent 式多文件编辑与代码库级理解。",
     "highlights": ["Agent 模式可跨文件自动改写", "代码库索引与问答体验好", "支持多模型切换", "迭代速度快、社区活跃"],
     "sources": ["https://www.cursor.com"]},
    {"name": "通义灵码",
     "overview": "阿里云推出的 AI 编程助手，基于通义大模型，面向国内开发者与企业场景优化。",
     "highlights": ["中文注释与文档理解较好", "企业私有化部署方案完善", "与阿里云生态集成", "个人版免费门槛低"],
     "sources": ["https://tongyi.aliyun.com/lingma"]},
    {"name": "CodeBuddy",
     "overview": "腾讯推出的 AI 编程助手，依托混元大模型，覆盖 IDE 插件与 CLI，强调工程化协作能力。",
     "highlights": ["支持 Craft/Plan/Ask 多种工作模式", "与微信小程序等腾讯生态联动", "企业级代码安全合规", "对国内网络环境友好"],
     "sources": ["https://copilot.tencent.com"]},
]

COMPARISON = {
    "matrix": [
        {"dimension": "核心功能", "items": [
            {"competitor": "GitHub Copilot", "summary": "补全+对话+Workspace 全面均衡", "score": 9},
            {"competitor": "Cursor", "summary": "Agent 式多文件编辑最激进", "score": 9},
            {"competitor": "通义灵码", "summary": "补全与问答扎实，中文场景好", "score": 7},
            {"competitor": "CodeBuddy", "summary": "工程化任务流与模式切换完整", "score": 8}]},
        {"dimension": "模型能力", "items": [
            {"competitor": "GitHub Copilot", "summary": "多模型可选，GPT 系为主", "score": 9},
            {"competitor": "Cursor", "summary": "多模型自由切换，Claude 体验佳", "score": 9},
            {"competitor": "通义灵码", "summary": "通义千问系，中文理解强", "score": 7},
            {"competitor": "CodeBuddy", "summary": "混元+DeepSeek 双引擎", "score": 8}]},
        {"dimension": "IDE 集成", "items": [
            {"competitor": "GitHub Copilot", "summary": "VS Code/JetBrains/VS 全覆盖", "score": 9},
            {"competitor": "Cursor", "summary": "独立 IDE，需迁移开发环境", "score": 7},
            {"competitor": "通义灵码", "summary": "主流 IDE 插件齐全", "score": 8},
            {"competitor": "CodeBuddy", "summary": "插件+CLI+独立 IDE 多形态", "score": 8}]},
        {"dimension": "价格策略", "items": [
            {"competitor": "GitHub Copilot", "summary": "个人 $10/月起，学生免费", "score": 7},
            {"competitor": "Cursor", "summary": "Pro $20/月，免费额度有限", "score": 6},
            {"competitor": "通义灵码", "summary": "个人免费，企业版按需付费", "score": 9},
            {"competitor": "CodeBuddy", "summary": "个人免费额度友好", "score": 8}]},
        {"dimension": "目标用户", "items": [
            {"competitor": "GitHub Copilot", "summary": "全球个人开发者与大型企业", "score": 9},
            {"competitor": "Cursor", "summary": "追求极致效率的进阶开发者", "score": 8},
            {"competitor": "通义灵码", "summary": "国内企业与阿里云用户", "score": 7},
            {"competitor": "CodeBuddy", "summary": "国内团队与微信生态开发者", "score": 7}]},
    ],
    "profiles": [
        {"competitor": "GitHub Copilot", "strengths": ["生态与规模领先", "企业治理能力强"], "weaknesses": ["国内访问稳定性一般", "Agent 自动化偏保守"]},
        {"competitor": "Cursor", "strengths": ["AI 原生交互领先", "代码库理解出色"], "weaknesses": ["价格偏高", "独立 IDE 迁移成本"]},
        {"competitor": "通义灵码", "strengths": ["中文场景与私有化", "个人免费"], "weaknesses": ["复杂工程任务能力一般", "国际生态较弱"]},
        {"competitor": "CodeBuddy", "strengths": ["工程化协作模式", "腾讯生态联动"], "weaknesses": ["全球社区规模较小", "插件生态仍在建设"]},
    ],
    "verdict": "四家产品呈现明显差异化：Copilot 胜在生态与规模，Cursor 胜在 AI 原生交互，通义灵码胜在中文与私有化落地，CodeBuddy 胜在工程化协作与腾讯生态。个人深度玩家可优先 Cursor；国内企业团队建议在通义灵码与 CodeBuddy 间按云厂商生态选择；已深度使用 GitHub 的国际化团队首选 Copilot。",
}

REPORT = """# AI 编程助手 · 竞品分析报告

> 本报告为演示模式样例数据，用于展示系统全链路能力；配置 Hy3 API Key 后将基于真实检索与推理生成。

## 一、调研概览

本次调研覆盖 **GitHub Copilot、Cursor、通义灵码、CodeBuddy** 四款代表性 AI 编程助手，从核心功能、模型能力、IDE 集成、价格策略、目标用户五个维度进行结构化对比。流程由多 Agent 协作完成：规划师拆解目标，调研员采集公开信息，分析师交叉验证并评分，撰稿人汇总成文。

## 二、竞品速览对比表

| 维度 | GitHub Copilot | Cursor | 通义灵码 | CodeBuddy |
| --- | --- | --- | --- | --- |
| 核心功能 | 全面均衡 (9) | Agent 编辑激进 (9) | 中文场景好 (7) | 任务流完整 (8) |
| 模型能力 | 多模型可选 (9) | 多模型切换 (9) | 通义系 (7) | 混元+DeepSeek (8) |
| IDE 集成 | 全覆盖 (9) | 独立 IDE (7) | 插件齐全 (8) | 多形态 (8) |
| 价格策略 | $10/月起 (7) | $20/月 (6) | 个人免费 (9) | 额度友好 (8) |
| 目标用户 | 全球开发者 (9) | 进阶玩家 (8) | 国内企业 (7) | 腾讯生态 (7) |

## 三、分维度深度对比

### 核心功能
GitHub Copilot 以补全、对话、Workspace 的组合保持全面均衡；Cursor 的 Agent 模式可跨文件自动改写，是四者中最激进的形态；CodeBuddy 通过 Craft/Plan/Ask 多模式覆盖从需求到实现的任务流；通义灵码在中文注释生成与解释场景表现扎实。

### 模型能力
Copilot 与 Cursor 均支持多模型切换，可调用 GPT、Claude 等旗舰模型；CodeBuddy 采用混元与 DeepSeek 双引擎；通义灵码依托通义千问，在中文语义理解上有本土优势。

### IDE 集成
Copilot 覆盖 VS Code、JetBrains、Visual Studio 等主流环境；Cursor 为独立 IDE，体验一体化但有迁移成本；通义灵码与 CodeBuddy 均提供主流 IDE 插件，CodeBuddy 另有 CLI 形态。

### 价格策略
通义灵码个人版免费，门槛最低；CodeBuddy 个人额度友好；Copilot $10/月起且学生免费；Cursor Pro $20/月，免费额度有限。

### 目标用户
Copilot 面向全球个人与大型企业；Cursor 聚焦追求极致效率的进阶开发者；通义灵码深耕国内企业与阿里云用户；CodeBuddy 对国内团队与微信生态开发者更友好。

## 四、各竞品优劣势

### GitHub Copilot
- 优势：生态与规模领先；企业治理能力强
- 劣势：国内访问稳定性一般；Agent 自动化偏保守

### Cursor
- 优势：AI 原生交互领先；代码库理解出色
- 劣势：价格偏高；独立 IDE 有迁移成本

### 通义灵码
- 优势：中文场景与私有化部署；个人免费
- 劣势：复杂工程任务能力一般；国际生态较弱

### CodeBuddy
- 优势：工程化协作模式完整；腾讯生态联动
- 劣势：全球社区规模较小；插件生态仍在建设

## 五、结论与选型建议

- **个人深度玩家**：优先 Cursor，体验最前沿的 Agent 式编程；
- **国内企业团队**：在通义灵码与 CodeBuddy 之间，按既有云/协作生态选择；
- **国际化团队**：已深度使用 GitHub 者首选 Copilot；
- **微信/腾讯生态开发者**：CodeBuddy 具备原生联动优势。

## 六、信息来源

- https://github.com/features/copilot
- https://www.cursor.com
- https://tongyi.aliyun.com/lingma
- https://copilot.tencent.com

> 演示模式说明：以上内容为内置样例，部分细节可能过时；真实模式下的报告将附检索来源。
"""


def demo_pipeline(topic: str, competitors: List[str], focus: str) -> Generator[Dict, None, None]:
    """按真实管线的同样事件序列回放（带节奏延迟）。"""
    plan = {"competitors": DEMO["competitors"], "dimensions": DEMO["dimensions"],
            "questions": DEMO["questions"]}
    if competitors:
        plan["competitors"] = (competitors + DEMO["competitors"])[:4]

    yield ev("agent_start", agent="planner")
    time.sleep(0.6)
    yield ev("agent_log", agent="planner", msg="正在拆解调研目标，制定调研方案…（演示数据）")
    time.sleep(0.8)
    yield ev("agent_log", agent="planner", msg=f"方案确定：{len(plan['competitors'])} 个竞品 × {len(plan['dimensions'])} 个维度")
    yield ev("plan", data=plan)
    yield ev("agent_done", agent="planner")

    yield ev("agent_start", agent="researcher")
    for card in CARDS:
        name = card["name"]
        yield ev("agent_log", agent="researcher", msg=f"检索：{name} 产品 介绍 特点（演示数据）")
        time.sleep(0.5)
        yield ev("evidence", competitor=name, count=8)
        yield ev("agent_log", agent="researcher", msg=f"提炼「{name}」资料卡片（证据 8 条）…")
        time.sleep(0.5)
        yield ev("card", data=card)
    yield ev("agent_done", agent="researcher")

    yield ev("agent_start", agent="analyst")
    time.sleep(0.6)
    yield ev("agent_log", agent="analyst", msg="正在横向对比各竞品，生成结构化结论与评分…（演示数据）")
    time.sleep(0.9)
    yield ev("agent_log", agent="analyst", msg="对比矩阵完成：5 个维度，4 个竞品画像")
    yield ev("comparison", data=COMPARISON)
    yield ev("agent_done", agent="analyst")

    yield ev("agent_start", agent="writer")
    yield ev("agent_log", agent="writer", msg="基于结构化结论撰写报告，流式输出中…（演示数据）")
    step = 48
    for i in range(0, len(REPORT), step):
        yield ev("report_chunk", text=REPORT[i:i + step])
        time.sleep(0.03)
    yield ev("agent_done", agent="writer")
    yield ev("done", report=REPORT, plan=plan, comparison=COMPARISON,
             cards=[{"name": c["name"], "sources": c["sources"]} for c in CARDS])
