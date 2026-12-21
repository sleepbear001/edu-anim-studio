"""首页 AI 教研小助手服务：支持选题策划、知识点优化，并输出可一键回填表单的结构化推荐方案。"""

from __future__ import annotations

import json
from typing import Any

from backend.config import settings
from backend.engine.llm_client import get_openai_client, has_llm_key
from backend.schemas import AssistantChatRequest

VALID_AUDIENCES = [
    "小学高年级",
    "初中生",
    "高中生",
    "大学本科生",
    "硕士/博士研究生",
    "职业教育/工程实训",
]
VALID_SCENARIOS = ["微课讲解", "课堂导入", "实验演示", "复习巩固"]

SYSTEM_PROMPT = """你是 EduAnim Studio（AI 教学动画与课程资源生成系统）的「AI 教研小助手」。
你的职责：
1. 帮教师构思适合做成教学动画的知识点或实验主题，优化知识点表述，给出简洁实用的教学设计建议；
2. 解答关于本系统功能的问题（支持教学目标拆解、符号账本、并行配音、Manim 矢量动画、Remotion 实时编辑预览、导出 MP4/交互 HTML 课件/习题/知识卡片）。

请严格输出单个 JSON 对象，包含两个字段：
- "reply": 字符串，用自然、专业、简洁的中文回复（100~260字，分点清晰，不要输出 Markdown 代码块包裹）。
- "suggestion": 对象或 null。当用户在求推荐主题、策划课程、或希望你把某个模糊想法整理成可直接生成的课程配置时，务必给出具体的 suggestion 对象；如果只是普通闲聊或问系统操作，可设为 null。
  suggestion 必须包含：
  - "topic": 明确、具体、适合做可视化动画的知识点标题（10~28字）
  - "target_audience": 必须从以下 6 项中选一个：["小学高年级","初中生","高中生","大学本科生","硕士/博士研究生","职业教育/工程实训"]
  - "subject": 对应学科名（如 数学/物理/化学/人工智能与机器学习/数据结构与算法/高等数学与线性代数 等）
  - "teaching_scenario": 必须从以下 4 项中选一个：["微课讲解","课堂导入","实验演示","复习巩固"]
"""


def _fallback_reply(user_text: str, audience: str | None, subject: str | None) -> dict[str, Any]:
    aud = audience if audience in VALID_AUDIENCES else "大学本科生"
    subj = subject or "人工智能与机器学习"
    if any(k in user_text for k in ("物理", "高中", "振动", "电磁", "力学")):
        return {
            "reply": "推荐从现象与图像的对应关系切入！高中物理中「简谐振动的位移与速度相位关系」非常适合用动态波形与矢量箭头对比呈现，学生能一眼看懂为什么速度超前位移 π/2。你可以点击下方按钮一键填入表单开始生成。",
            "suggestion": {
                "topic": "简谐振动的位移与速度相位关系",
                "target_audience": "高中生",
                "subject": "物理",
                "teaching_scenario": "微课讲解",
            },
        }
    if any(k in user_text for k in ("化学", "实验", "燃烧", "初中")):
        return {
            "reply": "实验类微课建议突出「对照组 + 微观分子机理」！推荐用「火柴在空气与纯氧中的燃烧对比实验」，左屏展示反应剧烈程度，右屏用氧气分子碰撞频率解释本质原因。点击下方即可一键填入表单。",
            "suggestion": {
                "topic": "火柴在空气与纯氧中的燃烧对比实验",
                "target_audience": "初中生",
                "subject": "化学",
                "teaching_scenario": "实验演示",
            },
        }
    if any(k in user_text for k in ("算法", "数据结构", "排序", "树", "图", "大学")):
        return {
            "reply": "数据结构与算法非常适合用 Manim 演示指针移动与节点高亮！推荐「二叉树的前序、中序与后序遍历」，通过统一色标标记访问顺序，学生极易建立递归直觉。点击下方按钮即可一键填入。",
            "suggestion": {
                "topic": "二叉树的前序、中序与后序遍历过程",
                "target_audience": "大学本科生",
                "subject": "数据结构与算法",
                "teaching_scenario": "微课讲解",
            },
        }
    return {
        "reply": (
            "你好！我是 EduAnim Studio AI 教研小助手。为了让生成的教学动画效果更好，建议你在知识点里写清"
            "「核心对象 + 关键过程/对比点」（例如“定积分的几何意义与黎曼和逼近”）。"
            "下面给你准备了一个示范配置，也可以直接告诉我你想教什么课，我来帮你定制！"
        ),
        "suggestion": {
            "topic": "定积分的几何意义与黎曼和逼近",
            "target_audience": aud,
            "subject": subj,
            "teaching_scenario": "微课讲解",
        },
    }


def chat_with_assistant(req: AssistantChatRequest) -> dict[str, Any]:
    last_user = next((m.content for m in reversed(req.messages) if m.role == "user"), "")
    if not has_llm_key():
        return _fallback_reply(last_user, req.current_audience, req.current_subject)

    context_hint = f"用户当前页面已选教学对象：{req.current_audience or '未指定'}，已选学科：{req.current_subject or '未指定'}。"
    messages: list[dict[str, str]] = [
        {"role": "system", "content": SYSTEM_PROMPT + "\n" + context_hint},
        *[{"role": m.role, "content": m.content} for m in req.messages[-10:]],
    ]
    try:
        client = get_openai_client()
        resp = client.chat.completions.create(
            model=settings.llm_model,
            messages=messages,
            response_format={"type": "json_object"},
            max_tokens=600,
        )
        raw = (resp.choices[0].message.content or "").strip()
        data = json.loads(raw)
        reply = str(data.get("reply") or "").strip()
        if not reply:
            return _fallback_reply(last_user, req.current_audience, req.current_subject)
        sug = data.get("suggestion")
        clean_sug = None
        if isinstance(sug, dict) and str(sug.get("topic") or "").strip():
            aud = str(sug.get("target_audience") or "").strip()
            scen = str(sug.get("teaching_scenario") or "").strip()
            clean_sug = {
                "topic": str(sug["topic"]).strip()[:100],
                "target_audience": aud if aud in VALID_AUDIENCES else (req.current_audience or "大学本科生"),
                "subject": str(sug.get("subject") or req.current_subject or "人工智能与机器学习").strip()[:60],
                "teaching_scenario": scen if scen in VALID_SCENARIOS else "微课讲解",
            }
        return {"reply": reply, "suggestion": clean_sug}
    except Exception:  # noqa: BLE001
        return _fallback_reply(last_user, req.current_audience, req.current_subject)
