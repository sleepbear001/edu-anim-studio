r"""一键生成并固化答辩精品预置案例到 backend/storage/presets/。

用法（在项目根目录执行）：
    .\.venv\Scripts\python.exe backend/scripts/build_presets.py
"""

from __future__ import annotations

import asyncio
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.config import PRESETS_DIR, settings  # noqa: E402
from backend.engine import manim_engine, planner, tts_engine  # noqa: E402
from backend.services.storage_service import now_iso, save_project, to_static_url  # noqa: E402

PRESET_SPECS = [
    {
        "project_id": "proj_grad_descent_demo",
        "topic": "梯度下降算法原理与几何直观",
        "subject": "人工智能与机器学习",
        "target_audience": "大学本科生",
        "teaching_scenario": "微课讲解",
    },
    {
        "project_id": "proj_quicksort_demo",
        "topic": "快速排序的分治思想与分区过程",
        "subject": "数据结构与算法",
        "target_audience": "大学本科生",
        "teaching_scenario": "微课讲解",
    },
]


def build_one(spec: dict[str, str]) -> None:
    t0 = time.perf_counter()
    pid = spec["project_id"]
    pdir = PRESETS_DIR / pid
    audio_dir = pdir / "audio"
    video_dir = pdir / "video"
    audio_dir.mkdir(parents=True, exist_ok=True)
    video_dir.mkdir(parents=True, exist_ok=True)

    print(f"▶ 开始构建预置案例：{spec['topic']} ({pid}) ...")
    project_data = planner.plan_course_project(
        topic=spec["topic"],
        subject=spec["subject"],
        target_audience=spec["target_audience"],
        teaching_scenario=spec["teaching_scenario"],
        global_config={"width": 1280, "height": 720, "fps": 30},
    )
    project_data["project_id"] = pid
    project_data["is_preset"] = True
    project_data["created_at"] = now_iso()

    voice = project_data["global_config"].get("voice", settings.default_tts_voice)
    rate = project_data["global_config"].get("speech_rate", settings.default_tts_rate)

    for scene in project_data["scenes"]:
        sid = scene["scene_id"]
        mp3_path = audio_dir / f"{sid}.mp3"
        audio_res = asyncio.run(
            tts_engine.synthesize_scene_audio(
                text=scene["narration"],
                output_mp3_path=str(mp3_path),
                voice=voice,
                rate=rate,
            )
        )
        if audio_res.get("status") == "ready" and mp3_path.exists():
            audio_res["audio_url"] = to_static_url(mp3_path)
        else:
            audio_res["audio_url"] = None
        scene["audio"] = audio_res
        if audio_res.get("duration_sec", 0) > 0:
            scene["duration_sec"] = round(float(audio_res["duration_sec"]) + 0.8, 2)

    manim_scenes = [s for s in project_data["scenes"] if s.get("scene_type") == "manim_animation"]
    pass_at_1 = 0
    final_ok = 0
    retries = 0
    fallbacks = 0

    for scene in project_data["scenes"]:
        if scene.get("scene_type") != "manim_animation":
            scene["visual"]["render_status"] = "ready"
            continue
        res = manim_engine.generate_and_render_manim_scene(
            scene=scene,
            symbol_ledger=project_data.get("symbol_ledger", []),
            target_duration_sec=float(scene.get("duration_sec", 10.0)),
            output_dir=str(video_dir),
            existing_code=None,
            max_retries=settings.manim_max_retries,
        )
        vpath = res.pop("video_path", None)
        res["video_url"] = to_static_url(Path(vpath)) if vpath and Path(vpath).exists() else None
        scene["visual"].update(res)
        r_cnt = int(res.get("retry_count", 0))
        retries += r_cnt
        if res.get("render_status") == "ready" and not res.get("fallback_used"):
            final_ok += 1
            if r_cnt == 0:
                pass_at_1 += 1
        else:
            fallbacks += 1

    project_data["status"] = "partial_failed" if fallbacks > 0 else "ready"
    project_data["metrics"] = {
        "total_generation_sec": round(time.perf_counter() - t0, 2),
        "manim_scene_count": len(manim_scenes),
        "manim_pass_at_1_count": pass_at_1,
        "manim_final_success_count": final_ok,
        "total_repair_retries": retries,
        "fallback_count": fallbacks,
        "llm_token_total": int(project_data.get("metrics", {}).get("llm_token_total", 0)),
    }
    save_project(project_data, as_preset=True)
    print(f"✅ 预置案例 {pid} 构建完成！状态={project_data['status']}，Manim成功={final_ok}/{len(manim_scenes)}，耗时={project_data['metrics']['total_generation_sec']}s")


if __name__ == "__main__":
    for item in PRESET_SPECS:
        build_one(item)
