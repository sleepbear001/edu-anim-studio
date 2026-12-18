"""统一配置加载（从项目根目录 .env 读取）。"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

# 项目根目录：.../edu-anim-studio
ROOT_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = ROOT_DIR / "backend"
CONTRACTS_DIR = ROOT_DIR / "contracts"
STORAGE_DIR = BACKEND_DIR / "storage"
PRESETS_DIR = STORAGE_DIR / "presets"
PROJECTS_DIR = STORAGE_DIR / "projects"

load_dotenv(ROOT_DIR / ".env")


class Settings:
    llm_api_key: str = os.getenv("LLM_API_KEY", "")
    llm_base_url: str = os.getenv("LLM_BASE_URL", "https://api.deepseek.com/v1")
    llm_model: str = os.getenv("LLM_MODEL", "deepseek-chat")
    manim_llm_model: str = os.getenv("MANIM_LLM_MODEL", "") or os.getenv("LLM_MODEL", "deepseek-chat")

    default_tts_voice: str = os.getenv("DEFAULT_TTS_VOICE", "zh-CN-YunxiNeural")
    default_tts_rate: str = os.getenv("DEFAULT_TTS_RATE", "+0%")

    backend_host: str = os.getenv("BACKEND_HOST", "0.0.0.0")
    backend_port: int = int(os.getenv("BACKEND_PORT", "8000"))
    manim_quality: str = os.getenv("MANIM_QUALITY", "-ql")
    manim_max_retries: int = int(os.getenv("MANIM_MAX_RETRIES", "3"))


settings = Settings()

# 确保本地存储目录存在
PRESETS_DIR.mkdir(parents=True, exist_ok=True)
PROJECTS_DIR.mkdir(parents=True, exist_ok=True)
