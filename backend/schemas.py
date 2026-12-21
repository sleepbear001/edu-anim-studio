"""FastAPI 统一请求/响应 Pydantic 模型（严格对齐 docs/02_后端API与引擎接口规范.md）。"""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class ApiResponse(BaseModel):
    code: int = 0
    message: str = "ok"
    data: Any = None


def ok(data: Any = None, message: str = "ok") -> dict[str, Any]:
    return {"code": 0, "message": message, "data": data}


def fail(code: int, message: str, data: Any = None) -> dict[str, Any]:
    return {"code": code, "message": message, "data": data}


class GlobalConfigPatch(BaseModel):
    fps: int | None = None
    width: int | None = None
    height: int | None = None
    theme: Literal["dark_academic", "light_clean", "tech_blue"] | None = None
    primary_color: str | None = None
    accent_color: str | None = None
    voice: str | None = None
    speech_rate: str | None = None
    show_subtitles: bool | None = None


class GenerateProjectRequest(BaseModel):
    topic: str = Field(..., min_length=1, max_length=200, description="知识点或实验任务名称")
    subject: str = Field(default="人工智能与机器学习", max_length=80)
    target_audience: str = Field(default="大学本科生", max_length=80)
    teaching_scenario: Literal["微课讲解", "课堂导入", "实验演示", "复习巩固"] = "微课讲解"
    global_config: GlobalConfigPatch | None = None


class SubtitleItem(BaseModel):
    start_sec: float = Field(..., ge=0)
    end_sec: float = Field(..., ge=0)
    text: str


class ScenePatchRequest(BaseModel):
    title: str | None = None
    narration: str | None = None
    visual_description: str | None = None
    manim_code: str | None = None
    template_props: dict[str, Any] | None = None
    subtitles: list[SubtitleItem] | None = None


class SceneRerenderRequest(BaseModel):
    regenerate_audio: bool = True
    regenerate_manim_code: bool = False
    rerender_video: bool = True


class ExportProjectRequest(BaseModel):
    format: Literal["mp4", "storyboard_md", "courseware_html", "json"] = "courseware_html"


class AssistantMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(..., min_length=1, max_length=2000)


class AssistantChatRequest(BaseModel):
    messages: list[AssistantMessage] = Field(..., min_length=1, max_length=20)
    current_audience: str | None = None
    current_subject: str | None = None
