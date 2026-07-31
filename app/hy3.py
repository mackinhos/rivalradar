# -*- coding: utf-8 -*-
"""Hy3 API 客户端封装（OpenAI 兼容协议）。

官方推荐参数：temperature=0.9, top_p=1.0
思考模式通过 extra_body.chat_template_kwargs.reasoning_effort 控制：
  no_think（默认直接回答）/ low / high（深度思维链）
"""
import json
import re
import time
from typing import Any, Callable, Dict, Generator, List, Optional

from openai import OpenAI

from .config import settings


class Hy3Error(Exception):
    pass


_client: Optional[OpenAI] = None


def get_client() -> OpenAI:
    global _client
    if _client is None:
        _client = OpenAI(
            api_key=settings.HY3_API_KEY,
            base_url=settings.HY3_BASE_URL,
            timeout=settings.HY3_TIMEOUT,
            max_retries=0,  # 重试由本模块统一管理
        )
    return _client


def _extra_body(effort: Optional[str]) -> Dict[str, Any]:
    effort = (effort or settings.HY3_REASONING_EFFORT or "no_think").strip()
    return {"chat_template_kwargs": {"reasoning_effort": effort}}


def chat(
    messages: List[Dict[str, str]],
    *,
    temperature: float = 0.9,
    top_p: float = 1.0,
    max_tokens: int = 4096,
    reasoning_effort: Optional[str] = None,
) -> str:
    """同步调用 Hy3，带指数退避重试，返回文本内容。"""
    last_err: Optional[Exception] = None
    for attempt in range(settings.HY3_MAX_RETRIES + 1):
        try:
            resp = get_client().chat.completions.create(
                model=settings.HY3_MODEL,
                messages=messages,
                temperature=temperature,
                top_p=top_p,
                max_tokens=max_tokens,
                extra_body=_extra_body(reasoning_effort),
            )
            content = resp.choices[0].message.content or ""
            return content.strip()
        except Exception as e:  # noqa: BLE001
            last_err = e
            if attempt < settings.HY3_MAX_RETRIES:
                time.sleep(min(2 ** attempt * 1.5, 8))
    raise Hy3Error(f"Hy3 调用失败（重试 {settings.HY3_MAX_RETRIES} 次后仍失败）: {last_err}")


def chat_stream(
    messages: List[Dict[str, str]],
    *,
    temperature: float = 0.9,
    top_p: float = 1.0,
    max_tokens: int = 8192,
    reasoning_effort: Optional[str] = None,
) -> Generator[str, None, None]:
    """流式调用 Hy3，逐 chunk yield 文本。失败时抛 Hy3Error。"""
    try:
        stream = get_client().chat.completions.create(
            model=settings.HY3_MODEL,
            messages=messages,
            temperature=temperature,
            top_p=top_p,
            max_tokens=max_tokens,
            stream=True,
            extra_body=_extra_body(reasoning_effort),
        )
        for chunk in stream:
            if not chunk.choices:
                continue
            delta = chunk.choices[0].delta
            piece = getattr(delta, "content", None)
            if piece:
                yield piece
    except Exception as e:  # noqa: BLE001
        raise Hy3Error(f"Hy3 流式调用失败: {e}")


_JSON_BLOCK = re.compile(r"```(?:json)?\s*(.*?)```", re.S)


def extract_json(text: str) -> Any:
    """从模型输出中稳健提取 JSON（容忍 ```json 包裹与前后杂文本）。"""
    text = text.strip()
    m = _JSON_BLOCK.search(text)
    if m:
        text = m.group(1).strip()
    # 尝试直接解析；失败则截取第一个 {/[ 到最后一个 }/]
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    start = min([i for i in (text.find("{"), text.find("[")) if i >= 0], default=-1)
    end = max(text.rfind("}"), text.rfind("]"))
    if start >= 0 and end > start:
        return json.loads(text[start:end + 1])
    raise Hy3Error("无法从 Hy3 输出中解析 JSON")


def chat_json(
    messages: List[Dict[str, str]],
    *,
    temperature: float = 0.6,
    max_tokens: int = 4096,
    reasoning_effort: Optional[str] = None,
    on_retry: Optional[Callable[[str], None]] = None,
) -> Any:
    """调用 Hy3 并解析 JSON 输出；解析失败自动纠偏重试一次。"""
    raw = chat(messages, temperature=temperature, max_tokens=max_tokens,
               reasoning_effort=reasoning_effort or "no_think")
    try:
        return extract_json(raw)
    except Exception:
        if on_retry:
            on_retry(raw[:200])
        fix_messages = messages + [
            {"role": "assistant", "content": raw},
            {"role": "user", "content": "你的输出不是合法 JSON。请只输出修复后的完整 JSON，不要输出任何其他文字。"},
        ]
        raw2 = chat(fix_messages, temperature=0.2, max_tokens=max_tokens,
                    reasoning_effort="no_think")
        return extract_json(raw2)
