import asyncio
import json
import unittest
from pathlib import Path
from unittest.mock import patch, Mock

from . import planner, manim_engine, tts_engine
from .composer import export_courseware_html
from .examples import quicksort
from .workdir import scratch

BAD = """from manim import *
class Lesson(Scene):
    def construct(self)
        self.add(Circle())
        self.wait(1)
"""


class EngineTests(unittest.TestCase):
    @patch.object(planner, "has_llm_key", return_value=False)
    def test_examples(self, _):
        for topic in ["快速排序", "梯度下降"]:
            data = planner.plan_course_project(topic, "算法")
            planner.VALIDATOR.validate(data)
            for s in data["scenes"]:
                self.assertEqual(s["audio"]["status"], "pending")
                self.assertEqual(s["visual"]["render_status"], "pending")
            data["resources"]["quizzes"][0]["question"] = "</script><script>alert(1)</script>"
            with scratch(Path.cwd()) as tmp:
                file = tmp / "test.html"
                export_courseware_html(data, str(file))
                self.assertNotIn("</script><script>", file.read_text("utf8"))

    @patch.object(planner, "has_llm_key", return_value=True)
    @patch.object(planner, "get_openai_client")
    def test_invalid_plan_retried(self, client, _):
        def answer(body):
            return Mock(usage=Mock(total_tokens=5), choices=[Mock(message=Mock(content=json.dumps(body)))])
        client.return_value.chat.completions.create.side_effect = [answer({}), answer(quicksort())]
        data = planner.plan_course_project("快速排序", "数据结构")
        self.assertEqual(data["metrics"]["llm_token_total"], 10)

    @patch.object(manim_engine, "has_llm_key", return_value=False)
    def test_teacher_code_repair(self, _):
        with scratch(Path.cwd()) as tmp:
            result = manim_engine.generate_and_render_manim_scene(
                {"scene_id": "test"}, [], 1, str(tmp), existing_code=BAD)
            self.assertEqual(result["retry_count"], 1, result)
            self.assertEqual(result["render_status"], "ready", result)
            self.assertTrue(Path(result["video_path"]).stat().st_size)

    @patch.object(manim_engine, "has_llm_key", return_value=True)
    @patch.object(manim_engine, "_generate")
    def test_loop_is_rejected(self, generate, _):
        loop = BAD.replace("self)","self):").replace("self.wait(1)", "while True: pass")
        generate.return_value = loop
        result = manim_engine.generate_and_render_manim_scene(
            {"scene_id": "test"}, [], 1, ".", existing_code=loop)
        self.assertEqual(result["render_status"], "fallback_ready")
        self.assertEqual(result["retry_count"], 3)
        self.assertEqual(generate.call_count, 3)
        self.assertIn("While", result["error_log"])

    @patch.object(manim_engine, "has_llm_key", return_value=False)
    def test_timeout(self, _):
        with patch.object(manim_engine.subprocess, "run",
                          side_effect=manim_engine.subprocess.TimeoutExpired("manim", 120)):
            result = manim_engine.generate_and_render_manim_scene(
                {"scene_id": "test"}, [], 1, ".", existing_code=BAD.replace("self)", "self):"))
            self.assertTrue(result["fallback_used"])
            self.assertIn("TimeoutExpired", result["error_log"])

    def test_timing(self):
        async def fake(text, path, voice, rate):
            path.write_bytes(b"mock")
            return [dict(start_sec=0., end_sec=1.1, text="甲"), dict(start_sec=1., end_sec=3., text="乙")]
        with (scratch(Path.cwd()) as tmp,
              patch.dict(tts_engine.os.environ, ENGINE_LOCAL_TTS="0"),
              patch.object(tts_engine, "_edge", fake),
              patch.object(tts_engine, "MP3", return_value=Mock(info=Mock(length=2.)))):
            result = asyncio.run(tts_engine.synthesize_scene_audio("甲乙", str(tmp / "x.mp3")))
            self.assertEqual([x["end_sec"] for x in result["subtitles"]], [1., 2.])


if __name__ == "__main__":
    unittest.main()
