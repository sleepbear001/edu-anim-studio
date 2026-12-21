"""Constrained Manim subset for local, teacher-reviewed lessons."""
import ast
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import av
import imageio_ffmpeg

from backend.config import settings
from .animations import example_code
from .workdir import scratch
from .llm_client import get_openai_client, has_llm_key

SAFE_IMPORTS = {
    "from manim import *",
    "import math",
    "import numpy as np",
    "import numpy",
    "import random",
}
BLOCKED_CALLS = {
    "open", "eval", "exec", "compile", "input", "breakpoint", "__import__",
    "globals", "locals", "vars", "dir", "getattr", "setattr", "delattr",
    "type", "object", "memoryview", "help", "exit", "quit",
    "Tex", "MathTex", "SingleStringMathTex", "TexTemplate",
}


def _check(code):
    if len(code) > 24000:
        raise ValueError("代码过长")
    tree = ast.parse(code)
    imports = [n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom))]
    classes = [n for n in tree.body if isinstance(n, ast.ClassDef)]
    other = [n for n in tree.body if n not in imports and n not in classes]
    # 允许可选模块级文档字符串、常量赋值与普通辅助函数
    if not imports or len(classes) != 1 or any(
        not (
            isinstance(n, (ast.FunctionDef, ast.Assign, ast.AnnAssign))
            or (isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant) and isinstance(n.value.value, str))
        )
        for n in other
    ):
        raise ValueError("仅允许顶层 from manim import *（可选 math/numpy/random）、辅助函数/常量和一个 Scene 类")
    if ast.unparse(imports[0]) != "from manim import *" or any(ast.unparse(n) not in SAFE_IMPORTS for n in imports):
        raise ValueError("仅允许 from manim import *、import math、import numpy as np、import random")
    cls = classes[0]
    if not (len(cls.bases) == 1 and ast.unparse(cls.bases[0]) == "Scene"
            and not cls.decorator_list and not cls.keywords
            and any(isinstance(m, ast.FunctionDef) and m.name == "construct" and ast.unparse(m.args) == "self" for m in cls.body)):
        raise ValueError("需要一个 Scene 子类及 construct(self)")
    for top in [cls, *other]:
        for node in ast.walk(top):
            if isinstance(node, (ast.Import, ast.ImportFrom, ast.While, ast.With, ast.Try, ast.Delete,
                                 ast.Global, ast.Nonlocal, ast.AsyncFunctionDef)):
                raise ValueError("不允许 " + type(node).__name__)
            if isinstance(node, ast.FunctionDef) and (node.decorator_list or node.name.startswith("__")):
                raise ValueError("不允许装饰器或双下划线魔术函数")
            if isinstance(node, ast.Name):
                if node.id.startswith("__"):
                    raise ValueError("不允许双下划线名称 " + node.id)
                if node.id in BLOCKED_CALLS:
                    raise ValueError("禁止使用 " + node.id)
            if isinstance(node, ast.Attribute) and node.attr.startswith("__"):
                raise ValueError("不允许双下划线属性 " + node.attr)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in BLOCKED_CALLS:
                raise ValueError("不支持调用 " + node.func.id)
    return cls.name


def _probe_duration(video_path: Path) -> float:
    try:
        with av.open(str(video_path)) as container:
            if container.duration:
                return float(container.duration) / 1_000_000.0
            for stream in container.streams.video:
                if stream.duration and stream.time_base:
                    return float(stream.duration * stream.time_base)
    except Exception:
        pass
    return 0.0


def _sync_video_duration(video_path: Path, target_duration_sec: float) -> None:
    """若 Manim 动画比旁白明显偏快或偏慢，自动用 FFmpeg 平滑变速校准节奏并补足尾帧停顿，实现音画字幕同频。"""
    if target_duration_sec <= 2.0:
        return
    actual = _probe_duration(video_path)
    if actual <= 0.5:
        return
    ratio = target_duration_sec / actual
    if 0.90 <= ratio <= 1.12:
        return
    # 平滑拉伸系数限制在 [0.65, 2.4]，避免过慢卡顿或过快鬼畜；剩余尾差通过克隆尾帧停顿补齐
    pts_factor = max(0.65, min(2.4, ratio))
    stretched = actual * pts_factor
    pad_sec = max(0.0, target_duration_sec - stretched)
    vf = f"setpts={pts_factor:.4f}*PTS,fps=30"
    if pad_sec > 0.15:
        vf += f",tpad=stop_mode=clone:stop_duration={pad_sec:.2f}"
    synced = video_path.with_name(video_path.stem + "_sync.mp4")
    try:
        subprocess.run(
            [
                imageio_ffmpeg.get_ffmpeg_exe(),
                "-nostdin", "-loglevel", "error", "-y",
                "-i", str(video_path),
                "-vf", vf,
                "-t", f"{target_duration_sec:.2f}",
                "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p",
                str(synced),
            ],
            check=True,
            timeout=90,
            capture_output=True,
        )
        if synced.exists() and synced.stat().st_size > 0:
            synced.replace(video_path)
    except Exception:
        synced.unlink(missing_ok=True)


def _render(code, output, target_duration_sec: float = 0.0):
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
    if target_duration_sec > 0:
        _sync_video_duration(output, target_duration_sec)


def _generate(scene, ledger, duration, code, error):
    prompt = ("生成或修复 Manim CE 0.19 Cairo 代码，只输出纯 Python 代码（不要 Markdown 解释）。"
              "顶层首行必须是 from manim import *，可按需添加 import math、import numpy as np、import random，"
              "然后只有一个 class Lesson(Scene) 及 construct(self)。"
              "严格禁止：while 循环、try/with、__import__/getattr/setattr/open/eval/exec、以及所有 LaTeX 类(Tex/MathTex)。"
              "所有中文、公式与数字标签统一使用 Text(..., font='Microsoft YaHei') 和 Unicode 符号（如 O₂、θ、π、→、²），"
              "确保元素不重叠、不超屏；画面底部留出 18% 空白给系统字幕（不要自己画底部字幕条）。"
              "【关键节奏要求】必须严格对照输入中的 subtitles 时间轴分步编排动画："
              "每演示完一个动作/步骤后，必须调用 self.wait(...) 暂停停顿等待该段旁白讲完，再进入下一步演示，"
              "切忌一口气快进演完；全部 play 与 wait 的累计总时长必须贴近目标 seconds（误差 ±1 秒内）。")
    subtitles = [
        {"start": round(c["start_sec"], 1), "end": round(c["end_sec"], 1), "text": c["text"]}
        for c in (scene.get("audio") or {}).get("subtitles", [])
    ]
    payload = dict(title=scene["title"], narration=scene["narration"], visual=scene["visual_description"],
                   symbols=ledger, seconds=round(float(duration), 1), subtitles=subtitles,
                   previous_code=code, error=error)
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
            _render(code, output, target_duration_sec=float(target_duration_sec))
            return dict(render_status="ready", video_path=output.as_posix(), manim_code=code,
                        fallback_used=False, retry_count=retry, error_log=None)
        except Exception as exc:
            error = f"{type(exc).__name__}: {exc}" if isinstance(exc, (ValueError, SyntaxError, RuntimeError,
                                                                       OSError, subprocess.TimeoutExpired)) else type(exc).__name__
            if not has_llm_key() and not isinstance(exc, SyntaxError):
                break
    return dict(render_status="fallback_ready", video_path=None, video_url=None, manim_code=code,
                fallback_used=True, retry_count=retry, error_log=error)
