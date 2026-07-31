# -*- coding: utf-8 -*-
"""FastAPI 入口：SSE 事件流 + 前端静态托管。"""
import json
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel, Field

from .agents import AGENT_META
from .config import settings
from .orchestrator import run_pipeline

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND = BASE_DIR / "frontend" / "index.html"

app = FastAPI(title="RivalRadar 竞品雷达", version="0.1.0")


class AnalyzeReq(BaseModel):
    topic: str = Field(..., min_length=2, max_length=200)
    competitors: str = ""          # 逗号分隔，可空
    focus: str = ""                # 关注维度，可空


@app.get("/")
def index():
    return FileResponse(FRONTEND)


@app.get("/api/health")
def health():
    return {
        "hy3_ready": settings.hy3_ready(),
        "model": settings.HY3_MODEL,
        "base_url": settings.HY3_BASE_URL,
        "web_search": settings.ENABLE_WEB_SEARCH,
    }


@app.get("/api/agents")
def agents_meta():
    return AGENT_META


@app.post("/api/analyze")
def analyze(req: AnalyzeReq):
    competitors = [c.strip() for c in req.competitors.replace("，", ",").split(",") if c.strip()]

    def stream():
        for event in run_pipeline(req.topic.strip(), competitors, req.focus.strip()):
            yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"
        yield "data: {\"type\": \"_eof\"}\n\n"

    return StreamingResponse(
        stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
