"""Run from repository root with python -m backend.engine.demo."""
import argparse
import asyncio
import json
from pathlib import Path

from .planner import plan_course_project, VALIDATOR
from .tts_engine import synthesize_scene_audio


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("topic", nargs="?", default="快速排序的分治思想与分区过程")
    parser.add_argument("--subject", default="数据结构")
    parser.add_argument("--out", default="backend/storage/projects/demo")
    parser.add_argument("--audio-only", action="store_true")
    parser.add_argument("--resume", action="store_true", help="复用指定目录已生成的脚本和音频")
    args = parser.parse_args()
    root = Path(args.out).resolve()
    root.mkdir(exist_ok=True, parents=True)
    file = root / "project.json"
    if args.resume:
        data = json.loads(file.read_text("utf8"))
    else:
        data = plan_course_project(args.topic, args.subject, global_config=dict(width=1280, height=720, fps=24))

        async def speak(scene):
            audio = await synthesize_scene_audio(scene["narration"], str(root / "audio" / (scene["scene_id"] + ".mp3")))
            if audio["status"] != "ready":
                raise RuntimeError("配音失败 " + scene["scene_id"])
            audio["audio_url"] = Path(audio["audio_url"]).relative_to(root).as_posix()
            scene.update(audio=audio, duration_sec=audio["duration_sec"] + 0.5)

        await asyncio.gather(*(speak(s) for s in data["scenes"]))
        VALIDATOR.validate(data)
        file.write_text(json.dumps(data, ensure_ascii=False, indent=2), "utf8")
    if args.audio_only:
        return
    from .manim_engine import generate_and_render_manim_scene
    from .composer import export_full_mp4, export_courseware_html
    for scene in data["scenes"]:
        visual = scene["visual"]
        if scene["scene_type"] == "manim_animation":
            result = generate_and_render_manim_scene(scene, data["symbol_ledger"], scene["duration_sec"],
                                                     str(root / "video"))
            path = result.pop("video_path")
            visual.update(result, video_url=Path(path).relative_to(root).as_posix() if path else None)
            print(scene["title"], result["render_status"], result["error_log"] or "")
        else:
            visual["render_status"] = "ready"
    data["status"] = "partial_failed" if any(s["visual"]["fallback_used"] for s in data["scenes"]) else "ready"
    VALIDATOR.validate(data)
    file.write_text(json.dumps(data, ensure_ascii=False, indent=2), "utf8")
    (root / "lesson.md").write_text(data["resources"]["courseware_markdown"], "utf8")
    export_courseware_html(data, str(root / "lesson.html"))
    print(export_full_mp4(data, str(root), str(root / "lesson.mp4")))


if __name__ == "__main__":
    asyncio.run(main())
