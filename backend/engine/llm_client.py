"""统一 OpenAI 兼容 LLM 调用封装（供队友 1 在 planner.py 与 manim_engine.py 中复用）。"""

from __future__ import annotations

from backend.config import settings


def has_llm_key() -> bool:
    return bool(settings.llm_api_key and settings.llm_api_key != "your_api_key_here")


def get_openai_client():
    """延迟导入 openai，确保未安装 openai 或未配 Key 时后端骨架仍可正常运行。"""
    from openai import OpenAI

    if not has_llm_key():
        raise RuntimeError("未检测到有效 LLM_API_KEY，请先复制 .env.example 为 .env 并填入密钥。")
    return OpenAI(api_key=settings.llm_api_key, base_url=settings.llm_base_url, timeout=90, max_retries=1)
