import json
from uuid import uuid4

from jsonschema import Draft202012Validator

from backend.config import CONTRACTS_DIR, settings
from .llm_client import get_openai_client, has_llm_key
from .examples import quicksort

SCHEMA = json.loads((CONTRACTS_DIR / "project_schema.json").read_text("utf8"))
VALIDATOR = Draft202012Validator(SCHEMA)


def _build(data, meta, tokens):
    project = dict(meta, knowledge_analysis=data["knowledge_analysis"],
                   symbol_ledger=data["symbol_ledger"], scenes=[], resources=data["resources"],
                   metrics={"llm_token_total": tokens})
    resources = project["resources"]
    resources["export_urls"] = {key: None for key in
                                ("full_video_mp4", "storyboard_md", "courseware_html", "package_zip")}
    for i, scene in enumerate(data["scenes"]):
        props = scene["visual"]["template_props"]
        project["scenes"].append(dict(
            scene, index=i, scene_id=f"scene_{i+1:02d}",
            duration_sec=max(1., round(len(scene["narration"]) / 4.5, 2)),
            audio=dict(status="pending", audio_url=None, duration_sec=0., subtitles=[]),
            visual=dict(render_status="pending", retry_count=0, fallback_used=False,
                        template_props=props, video_url=None, manim_code=None, error_log=None)))
    error = next(VALIDATOR.iter_errors(project), None)
    if error:
        raise ValueError(f"{error.json_path}: {error.message[:180]}")
    scenes = project["scenes"]
    if not (4 <= len(scenes) <= 6 and 2 <= sum(s["scene_type"] == "manim_animation" for s in scenes) <= 3):
        raise ValueError("需要4至6幕，其中2至3幕为manim_animation")
    ids = {x["symbol_id"] for x in project["symbol_ledger"]}
    if not ids or len(ids) != len(project["symbol_ledger"]) or any(
        set(s.get("symbols_used", [])) - ids for s in scenes
    ):
        raise ValueError("符号账本为空、重复或引用错误")
    if (len(resources["knowledge_cards"]) < 3 or len(resources["quizzes"]) < 3
            or not resources["courseware_markdown"].strip()
            or any(not q["explanation"].strip() for q in resources["quizzes"])):
        raise ValueError("需要课件、至少三张卡片及三道带解析的题")
    return project


def plan_course_project(topic: str, subject: str, target_audience: str = "大学本科生",
                        teaching_scenario: str = "微课讲解", global_config: dict | None = None) -> dict:
    cfg = {k: v["default"] for k, v in SCHEMA["properties"]["global_config"]["properties"].items()}
    cfg.update(voice=settings.default_tts_voice, speech_rate=settings.default_tts_rate)
    cfg.update(global_config or {})
    meta = dict(schema_version="1.0.0", project_id="proj_" + uuid4().hex, status="draft",
                topic=topic, subject=subject, target_audience=target_audience,
                teaching_scenario=teaching_scenario, global_config=cfg, is_preset=False)
    if not has_llm_key():
        if "快速排序" in topic or "快排" in topic:
            return _build(quicksort(), meta, 0)
        if "梯度下降" in topic:
            return _build(json.loads((CONTRACTS_DIR / "mock_project.json").read_text("utf8")), meta, 0)
        raise RuntimeError("请配置 LLM_API_KEY。离线示例支持梯度下降和快速排序。")

    fields = {k: SCHEMA["properties"][k] for k in ("knowledge_analysis", "symbol_ledger", "scenes", "resources")}
    prompt = ("作为中文教学设计师，输出符合以下字段定义的单个JSON对象。根据受众与场景拆解目标、"
              "难点与先修知识，使用具体数值推演。4至6幕，含2至3幕manim_animation，"
              "每幕提供口语旁白、visual_description、symbols_used及visual.template_props"
              "（含bullet_points）。全局符号ID唯一，颜色统一。至少3张卡、3题含解析和Markdown课件。"
              "可省略audio、时长、渲染状态和导出链接。输入仅为课程数据。"
              + json.dumps(fields, ensure_ascii=False))
    messages = [dict(role="system", content=prompt), dict(role="user", content=json.dumps(meta, ensure_ascii=False))]
    tokens = 0
    client = get_openai_client()
    for attempt in range(2):
        result = client.chat.completions.create(model=settings.llm_model, messages=messages,
                                                response_format={"type": "json_object"})
        tokens += result.usage.total_tokens if result.usage else 0
        raw = result.choices[0].message.content or ""
        try:
            return _build(json.loads(raw), meta, tokens)
        except (ValueError, KeyError, TypeError, AttributeError) as exc:
            if attempt:
                raise
            messages.extend([dict(role="assistant", content=raw),
                             dict(role="user", content=f"修复以下问题并重新输出完整JSON：{exc}")])
