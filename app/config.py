# -*- coding: utf-8 -*-
"""全局配置：从环境变量 / .env 读取 Hy3 接入信息"""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")


class Settings:
    HY3_API_KEY: str = os.getenv("HY3_API_KEY", "").strip()
    HY3_BASE_URL: str = os.getenv("HY3_BASE_URL", "https://api.hunyuan.cloud.tencent.com/v1").strip()
    HY3_MODEL: str = os.getenv("HY3_MODEL", "hy3").strip()
    HY3_REASONING_EFFORT: str = os.getenv("HY3_REASONING_EFFORT", "no_think").strip()
    HY3_TIMEOUT: float = float(os.getenv("HY3_TIMEOUT", "180"))
    HY3_MAX_RETRIES: int = int(os.getenv("HY3_MAX_RETRIES", "2"))
    ENABLE_WEB_SEARCH: bool = os.getenv("ENABLE_WEB_SEARCH", "true").lower() == "true"

    @classmethod
    def hy3_ready(cls) -> bool:
        return bool(cls.HY3_API_KEY)


settings = Settings()
