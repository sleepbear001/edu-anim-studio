"""队友 1 负责的核心 AI 与渲染引擎包。

负责人已在 backend/services/pipeline_service.py 中对接好了以下 4 个模块的入口函数：
- planner.plan_course_project(...)
- tts_engine.synthesize_scene_audio(...)
- manim_engine.generate_and_render_manim_scene(...)
- composer.export_full_mp4(...) / composer.export_courseware_html(...)

当前文件均提供了“可运行占位实现（Stub）”，保证在队友 1 尚未合入真实引擎前，
前后端全链路即可直接联调演示；队友 1 只需在各自模块中替换为真实 LLM / Edge-TTS / Manim 逻辑即可无缝接入！
"""
