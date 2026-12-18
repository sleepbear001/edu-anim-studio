"""【队友 1 模块 1】知识解析、符号账本、分镜脚本与伴生教学资源规划。

TODO (队友 1):
1. 使用 backend.engine.llm_client.get_openai_client() 调用大模型；
2. 建议采用两段式/结构化 JSON Prompt：
   - Stage A: 知识语义解析 + 教学目标 + 全局符号账本 (symbol_ledger)
   - Stage B: 4~6 幕结构化分镜 (scenes) + 知识卡片 + 随堂习题 + Markdown 课件
3. 严格保证返回字典符合 contracts/project_schema.json，其中：
   - 每个 scene 的 audio.status = "pending"
   - 每个 scene 的 visual.render_status = "pending"
"""

from __future__ import annotations

import copy
import json
from typing import Any

from backend.config import CONTRACTS_DIR, settings


def plan_course_project(
    topic: str,
    subject: str,
    target_audience: str = "大学本科生",
    teaching_scenario: str = "微课讲解",
    global_config: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """当前为联调占位实现：基于 contracts/mock_project.json 动态替换主题，保证契约 100% 合规。"""
    mock_path = CONTRACTS_DIR / "mock_project.json"
    template = copy.deepcopy(json.loads(mock_path.read_text(encoding="utf-8")))

    template["topic"] = topic
    template["subject"] = subject
    template["target_audience"] = target_audience
    template["teaching_scenario"] = teaching_scenario
    template["is_preset"] = False
    template["status"] = "planning"

    default_cfg = {
        "fps": 30,
        "width": 1920,
        "height": 1080,
        "theme": "dark_academic",
        "primary_color": "#38BDF8",
        "accent_color": "#F59E0B",
        "voice": settings.default_tts_voice,
        "speech_rate": settings.default_tts_rate,
        "show_subtitles": True,
    }
    if global_config:
        default_cfg.update(global_config)
    template["global_config"] = default_cfg

    # 替换标题与概要方便前端直观辨认新生成的知识点
    template["knowledge_analysis"]["summary"] = f"（引擎联调占位）围绕《{topic}》展开的知识点解析与结构化微课设计。"
    if template["scenes"]:
        template["scenes"][0]["title"] = f"片头导入：{topic}"
        template["scenes"][0]["visual"]["template_props"]["subtitle"] = f"{subject} · {target_audience}"

    for scene in template["scenes"]:
        scene["audio"]["status"] = "pending"
        scene["audio"]["audio_url"] = None
        scene["visual"]["render_status"] = "pending"
        scene["visual"]["video_url"] = None
        scene["visual"]["retry_count"] = 0
        scene["visual"]["fallback_used"] = False
        scene["visual"]["error_log"] = None

    template["resources"]["export_urls"] = {
        "full_video_mp4": None,
        "storyboard_md": None,
        "courseware_html": None,
        "package_zip": None,
    }
    return template
