"""Constrained Manim subset for local, teacher-reviewed lessons."""
import ast
import json
import os
import re
import subprocess
import sys
from pathlib import Path

from backend.config import settings
from .animations import example_code
from .workdir import scratch
from .llm_client import get_openai_client, has_llm_key

CALLS = set("""Text VGroup Group Circle Square Rectangle RoundedRectangle Triangle
    Line DashedLine Arrow Dot Vector Axes NumberLine Polygon Arc Brace
    FadeIn FadeOut Write Create Transform ReplacementTransform GrowArrow GrowFromCenter
    Indicate LaggedStart AnimationGroup MoveAlongPath Rotate ValueTracker
    range enumerate zip str int float len abs min max round""".split())
ATTRS = set("""camera background_color add remove play wait animate shift move_to scale
    to_edge to_corner next_to arrange align_to set_color set_fill set_stroke set_opacity
    get_center get_left get_right get_top get_bottom copy rotate plot c2p number_to_point
    append set_value get_value width height""".split())


def _check(code):
    if len(code) > 16000:
        raise ValueError("代码过长")
    tree = ast.parse(code)
    if len(tree.body) != 2 or not isinstance(tree.body[0], ast.ImportFrom) or ast.unparse(tree.body[0]) != "from manim import *":
        raise ValueError("仅允许 from manim import * 和一个 Scene 类")
    cls = tree.body[1]
    if not (isinstance(cls, ast.ClassDef) and len(cls.bases) == 1 and ast.unparse(cls.bases[0]) == "Scene"
            and not cls.decorator_list and not cls.keywords and len(cls.body) == 1
            and isinstance(cls.body[0], ast.FunctionDef) and cls.body[0].name == "construct"
            and ast.unparse(cls.body[0].args) == "self"):
        raise ValueError("需要一个 Scene 子类及 construct(self)")
    for node in ast.walk(cls):
        if isinstance(node, (ast.Import, ast.ImportFrom, ast.While, ast.With, ast.Try, ast.Delete,
                             ast.Global, ast.Nonlocal, ast.AsyncFunctionDef)):
            raise ValueError("不允许 " + type(node).__name__)
        if isinstance(node, ast.FunctionDef) and (node is not cls.body[0] or node.decorator_list):
            raise ValueError("不允许嵌套函数或装饰器")
        if isinstance(node, ast.Name) and node.id.startswith("_"):
            raise ValueError("不允许私有名称")
        if isinstance(node, ast.Attribute) and node.attr not in ATTRS:
            raise ValueError("不支持属性 " + node.attr)
        if isinstance(node, ast.Call) and not (isinstance(node.func, ast.Attribute) or
                                               isinstance(node.func, ast.Name) and node.func.id in CALLS):
            raise ValueError("不支持调用 " + ast.unparse(node.func))
    return cls.name


def _render(code, output):
    name = _check(code)
    output.parent.mkdir(exist_ok=True, parents=True)
    env = {k: v for k, v in os.environ.items() if k.upper() in
           {"PATH", "SYSTEMROOT", "WINDIR", "TEMP", "TMP", "USERPROFILE", "APPDATA", "LOCALAPPDATA", "LANG"}}
    with scratch(output.parent) as work:
        (work / "lesson.py").write_text(code, "utf8")
        cmd = [sys.executable, "-I", "-X", "utf8", "-m", "manim", settings.manim_quality,
               "--renderer", "cairo", "--disable_caching", "--media_dir", "media", "-o", "result.mp4",
               "lesson.py", name]
        proc = subprocess.run(cmd, cwd=work, env=env, timeout=120, capture_output=True,
                              encoding="utf8", errors="replace")
        result = next(work.rglob("result.mp4"), None)
        if proc.returncode or not result or not result.stat().st_size:
            raise RuntimeError((proc.stderr or proc.stdout or "无视频输出")[-1600:].replace(str(work), "<work>"))
        result.replace(output)


def _generate(scene, ledger, duration, code, error):
    prompt = ("生成或修复 Manim CE 0.19 Cairo 代码，只输出 Python。首行 from manim import *，"
              "其余只有 class Lesson(Scene) 和 construct(self)，无文档字符串、无文件或系统访问。"
              "中文 Text 用 Microsoft YaHei，禁用 LaTeX。画面底部留字幕空间，"
              "play 和 wait 总时长匹配秒数。可调用 " + " ".join(sorted(CALLS))
              + "，可用属性 " + " ".join(sorted(ATTRS)))
    payload = dict(title=scene["title"], narration=scene["narration"], visual=scene["visual_description"],
                   symbols=ledger, seconds=duration, previous_code=code, error=error)
    response = get_openai_client().chat.completions.create(
        model=settings.manim_llm_model, messages=[dict(role="system", content=prompt),
                                                 dict(role="user", content=json.dumps(payload, ensure_ascii=False))])
    return re.sub(r"^\x60\x60\x60(?:python|py)?\s*|\x60\x60\x60$", "", response.choices[0].message.content.strip()).strip()


def generate_and_render_manim_scene(scene: dict, symbol_ledger: list[dict], target_duration_sec: float,
                                    output_dir: str, existing_code: str | None = None,
                                    max_retries: int = 3) -> dict:
    code, error = existing_code, None
    limit = min(3, max(0, max_retries))
    for retry in range(limit + 1):
        try:
            sid = scene["scene_id"]
            if not re.fullmatch(r"[a-zA-Z0-9_-]+", sid):
                raise ValueError("无效分镜编号")
            output = (Path(output_dir) / (sid + ".mp4")).resolve()
            if code is None or retry:
                if has_llm_key():
                    code = _generate(scene, symbol_ledger, target_duration_sec, code, error)
                elif code is None:
                    code = example_code(scene, symbol_ledger, target_duration_sec)
                elif error.startswith("SyntaxError"):
                    code = re.sub(r"(?m)^(\s*(?:class \w+\(Scene\)|def construct\(self\))) *$", r"\1:", code)
                else:
                    break
            _render(code, output)
            return dict(render_status="ready", video_path=output.as_posix(), manim_code=code,
                        fallback_used=False, retry_count=retry, error_log=None)
        except Exception as exc:
            error = f"{type(exc).__name__}: {exc}" if isinstance(exc, (ValueError, SyntaxError, RuntimeError,
                                                                       OSError, subprocess.TimeoutExpired)) else type(exc).__name__
            if not has_llm_key() and not isinstance(exc, SyntaxError):
                break
    return dict(render_status="fallback_ready", video_path=None, video_url=None, manim_code=code,
                fallback_used=True, retry_count=retry, error_log=error)
