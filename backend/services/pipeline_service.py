"""全链路任务编排、进度追踪、单分镜局部重渲染与多形态导出服务。"""

from __future__ import annotations

import asyncio
import json
import time
import uuid
from pathlib import Path
from typing import Any

from backend.config import PROJECTS_DIR, settings
from backend.engine import composer, manim_engine, planner, tts_engine
from backend.schemas import GenerateProjectRequest, SceneRerenderRequest
from backend.services.storage_service import (
    load_project,
    now_iso,
    resolve_existing_project_dir,
    save_project,
    to_static_url,
)

# 内存级任务进度状态表（供 GET /api/projects/{project_id}/status 轮询）
TASK_STATUS: dict[str, dict[str, Any]] = {}


def _update_task(
    project_id: str,
    *,
    status: str,
    progress_percent: int,
    current_stage: str,
    log: str | None = None,
    estimated_remaining_sec: float | None = None,
) -> None:
    now = time.time()
    state = TASK_STATUS.setdefault(
        project_id,
        {
            "project_id": project_id,
            "status": status,
            "progress_percent": progress_percent,
            "current_stage": current_stage,
            "stage_logs": [],
            "_started_at": now,
            "_eta_anchor_at": now,
            "_eta_anchor_sec": 120.0,
        },
    )
    state["status"] = status
    state["progress_percent"] = progress_percent
    state["current_stage"] = current_stage
    if estimated_remaining_sec is not None:
        state["_eta_anchor_at"] = now
        state["_eta_anchor_sec"] = max(0.0, float(estimated_remaining_sec))
    if log:
        state["stage_logs"].append(log)


def get_task_status(project_id: str) -> dict[str, Any] | None:
    if project_id in TASK_STATUS:
        st = TASK_STATUS[project_id]
        now = time.time()
        elapsed = max(0.0, now - float(st.get("_started_at", now)))
        if st["status"] in ("ready", "partial_failed", "failed"):
            rem = 0.0
        else:
            since_anchor = max(0.0, now - float(st.get("_eta_anchor_at", now)))
            # 平滑递减，但任务未完成前保底显示 >= 5 秒，避免卡在 0 秒造成困惑
            rem = max(5.0, float(st.get("_eta_anchor_sec", 90.0)) - since_anchor)
        return {
            "project_id": st["project_id"],
            "status": st["status"],
            "progress_percent": st["progress_percent"],
            "current_stage": st["current_stage"],
            "stage_logs": list(st["stage_logs"]),
            "elapsed_sec": round(elapsed, 1),
            "estimated_remaining_sec": round(rem, 1),
        }
    project = load_project(project_id)
    if project is None:
        return None
    status = project.get("status", "ready")
    return {
        "project_id": project_id,
        "status": status,
        "progress_percent": 100 if status in ("ready", "partial_failed") else 0,
        "current_stage": "已完成" if status in ("ready", "partial_failed") else status,
        "stage_logs": ["✓ 已加载持久化项目数据"],
        "elapsed_sec": 0.0,
        "estimated_remaining_sec": 0.0,
    }


def create_project_stub(req: GenerateProjectRequest) -> str:
    project_id = f"proj_{time.strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"
    _update_task(
        project_id,
        status="planning",
        progress_percent=5,
        current_stage="任务已创建，准备执行知识点语义解析与分镜规划...",
        log=f"▶ 接收任务：{req.topic}（{req.subject} / {req.target_audience}）",
        estimated_remaining_sec=130.0,
    )
    return project_id


def run_full_generation_pipeline(project_id: str, req: GenerateProjectRequest) -> None:
    """后台异步全链路执行：规划 → 批量配音 → Manim 分镜渲染与自修复 → 指标汇总与持久化。"""
    t0 = time.perf_counter()
    project_dir = PROJECTS_DIR / project_id
    audio_dir = project_dir / "audio"
    video_dir = project_dir / "video"
    audio_dir.mkdir(parents=True, exist_ok=True)
    video_dir.mkdir(parents=True, exist_ok=True)

    try:
        # 1) 知识解析、符号账本与分镜/伴生资源规划
        _update_task(
            project_id,
            status="planning",
            progress_percent=15,
            current_stage="正在解析知识点、构建符号账本与分镜脚本...",
            estimated_remaining_sec=120.0,
        )
        t_plan = time.perf_counter()
        global_cfg = req.global_config.model_dump(exclude_none=True) if req.global_config else {}
        project_data = planner.plan_course_project(
            topic=req.topic,
            subject=req.subject,
            target_audience=req.target_audience,
            teaching_scenario=req.teaching_scenario,
            global_config=global_cfg,
        )
        project_data["project_id"] = project_id
        project_data["created_at"] = project_data.get("created_at") or now_iso()
        project_data["status"] = "rendering"
        save_project(project_data)
        manim_scenes = [s for s in project_data["scenes"] if s.get("scene_type") == "manim_animation"]
        est_after_plan = 22.0 + len(manim_scenes) * 35.0
        _update_task(
            project_id,
            status="rendering",
            progress_percent=35,
            current_stage="脚本与伴生资源规划完成，正在并行生成分镜配音与字幕...",
            log=f"✓ 知识解析、符号账本与 {len(project_data['scenes'])} 个分镜脚本规划完成（{time.perf_counter() - t_plan:.1f}s）",
            estimated_remaining_sec=est_after_plan,
        )

        # 2) 并行生成全部 TTS 配音与精确时长（大幅缩短等待时间）
        voice = project_data["global_config"].get("voice", settings.default_tts_voice)
        rate = project_data["global_config"].get("speech_rate", settings.default_tts_rate)
        t_tts = time.perf_counter()

        async def _synth_all() -> None:
            async def _one(scene: dict[str, Any]) -> None:
                sid = scene["scene_id"]
                mp3_path = audio_dir / f"{sid}.mp3"
                audio_res = await tts_engine.synthesize_scene_audio(
                    text=scene["narration"],
                    output_mp3_path=str(mp3_path),
                    voice=voice,
                    rate=rate,
                )
                if audio_res.get("status") == "ready" and mp3_path.exists():
                    audio_res["audio_url"] = to_static_url(mp3_path, cache_bust=True)
                else:
                    audio_res["audio_url"] = None
                scene["audio"] = audio_res
                if audio_res.get("duration_sec", 0) > 0:
                    scene["duration_sec"] = round(float(audio_res["duration_sec"]) + 0.8, 2)

            await asyncio.gather(*(_one(s) for s in project_data["scenes"]))

        asyncio.run(_synth_all())
        save_project(project_data)
        est_after_tts = max(10.0, len(manim_scenes) * 35.0)
        _update_task(
            project_id,
            status="rendering",
            progress_percent=55,
            current_stage="配音与时间戳生成完成，开始渲染 Manim 核心动画分镜...",
            log=f"✓ 全部 {len(project_data['scenes'])} 个分镜配音与字幕时间戳就绪（{time.perf_counter() - t_tts:.1f}s）",
            estimated_remaining_sec=est_after_tts,
        )

        # 3) 渲染 Manim 动画分镜（其余模板分镜直接标记 ready）
        manim_pass_at_1 = 0
        manim_final_ok = 0
        total_retries = 0
        fallback_count = 0
        manim_durations: list[float] = []
        manim_done = 0

        for idx, scene in enumerate(project_data["scenes"]):
            sid = scene["scene_id"]
            if scene.get("scene_type") != "manim_animation":
                scene["visual"]["render_status"] = "ready"
                continue

            remaining_manim = max(1, len(manim_scenes) - manim_done)
            avg_per_manim = (sum(manim_durations) / len(manim_durations)) if manim_durations else 35.0
            pct = 55 + int(40 * manim_done / max(len(manim_scenes), 1))
            _update_task(
                project_id,
                status="rendering",
                progress_percent=pct,
                current_stage=f"正在渲染分镜 {sid}（{scene['title']}）的 Manim 动画（{manim_done + 1}/{len(manim_scenes)}）...",
                estimated_remaining_sec=remaining_manim * avg_per_manim + 3.0,
            )
            t_m = time.perf_counter()
            render_res = manim_engine.generate_and_render_manim_scene(
                scene=scene,
                symbol_ledger=project_data.get("symbol_ledger", []),
                target_duration_sec=float(scene.get("duration_sec", 10.0)),
                output_dir=str(video_dir),
                existing_code=scene.get("visual", {}).get("manim_code"),
                max_retries=settings.manim_max_retries,
            )
            elapsed_m = time.perf_counter() - t_m
            manim_durations.append(elapsed_m)
            manim_done += 1

            video_path_str = render_res.pop("video_path", None)
            if video_path_str and Path(video_path_str).exists():
                render_res["video_url"] = to_static_url(Path(video_path_str), cache_bust=True)
            else:
                render_res["video_url"] = None

            scene["visual"].update(render_res)
            retries = int(render_res.get("retry_count", 0))
            total_retries += retries
            if render_res.get("render_status") == "ready" and not render_res.get("fallback_used"):
                manim_final_ok += 1
                if retries == 0:
                    manim_pass_at_1 += 1
                log_msg = f"✓ 分镜 {sid} Manim 渲染成功（重试 {retries} 次，耗时 {elapsed_m:.1f}s）"
            else:
                fallback_count += 1
                log_msg = f"⚠ 分镜 {sid} 触发自动降级为概念卡片（重试 {retries} 次）"

            save_project(project_data)
            rem_after = max(0, len(manim_scenes) - manim_done) * (sum(manim_durations) / len(manim_durations)) + 2.0
            _update_task(
                project_id,
                status="rendering",
                progress_percent=55 + int(40 * manim_done / max(len(manim_scenes), 1)),
                current_stage=log_msg,
                log=log_msg,
                estimated_remaining_sec=rem_after,
            )

        # 4) 汇总评测指标并收尾
        final_status = "partial_failed" if fallback_count > 0 else "ready"
        project_data["status"] = final_status
        project_data["metrics"] = {
            "total_generation_sec": round(time.perf_counter() - t0, 2),
            "manim_scene_count": len(manim_scenes),
            "manim_pass_at_1_count": manim_pass_at_1,
            "manim_final_success_count": manim_final_ok,
            "total_repair_retries": total_retries,
            "fallback_count": fallback_count,
            "llm_token_total": int(project_data.get("metrics", {}).get("llm_token_total", 0)),
        }
        save_project(project_data)
        _update_task(
            project_id,
            status=final_status,
            progress_percent=100,
            current_stage="全链路生成完成，可在工作台实时预览、编辑与导出！",
            log=f"🎉 全部流程完成（总耗时 {project_data['metrics']['total_generation_sec']}s）",
        )

    except Exception as exc:  # noqa: BLE001
        _update_task(
            project_id,
            status="failed",
            progress_percent=100,
            current_stage=f"流水线执行失败：{exc}",
            log=f"✗ 异常中断：{exc}",
        )


def rerender_single_scene(
    project_id: str,
    scene_id: str,
    req: SceneRerenderRequest,
) -> dict[str, Any]:
    """教师人工二次编辑后的单分镜局部重生成/重渲染（HITL 核心能力）。"""
    project_data = load_project(project_id)
    if project_data is None:
        raise FileNotFoundError(f"未找到项目: {project_id}")

    target_scene = next((s for s in project_data["scenes"] if s["scene_id"] == scene_id), None)
    if target_scene is None:
        raise KeyError(f"未找到分镜: {scene_id}")

    project_dir = PROJECTS_DIR / project_id
    audio_dir = project_dir / "audio"
    video_dir = project_dir / "video"
    audio_dir.mkdir(parents=True, exist_ok=True)
    video_dir.mkdir(parents=True, exist_ok=True)

    # 1) 局部重生成音频与字幕时间戳
    if req.regenerate_audio:
        mp3_path = audio_dir / f"{scene_id}.mp3"
        voice = project_data["global_config"].get("voice", settings.default_tts_voice)
        rate = project_data["global_config"].get("speech_rate", settings.default_tts_rate)
        audio_res = asyncio.run(
            tts_engine.synthesize_scene_audio(
                text=target_scene["narration"],
                output_mp3_path=str(mp3_path),
                voice=voice,
                rate=rate,
            )
        )
        if audio_res.get("status") == "ready" and mp3_path.exists():
            audio_res["audio_url"] = to_static_url(mp3_path, cache_bust=True)
        else:
            audio_res["audio_url"] = None
        target_scene["audio"] = audio_res
        if audio_res.get("duration_sec", 0) > 0:
            target_scene["duration_sec"] = round(float(audio_res["duration_sec"]) + 0.8, 2)

    # 2) 局部重渲染 Manim 视频
    if req.rerender_video and target_scene.get("scene_type") == "manim_animation":
        existing_code = None if req.regenerate_manim_code else target_scene["visual"].get("manim_code")
        render_res = manim_engine.generate_and_render_manim_scene(
            scene=target_scene,
            symbol_ledger=project_data.get("symbol_ledger", []),
            target_duration_sec=float(target_scene.get("duration_sec", 10.0)),
            output_dir=str(video_dir),
            existing_code=existing_code,
            max_retries=settings.manim_max_retries,
        )
        video_path_str = render_res.pop("video_path", None)
        if video_path_str and Path(video_path_str).exists():
            render_res["video_url"] = to_static_url(Path(video_path_str), cache_bust=True)
        else:
            render_res["video_url"] = None
        target_scene["visual"].update(render_res)

    save_project(project_data)
    return target_scene


def export_project_resource(project_id: str, fmt: str) -> dict[str, Any]:
    """统一多形态课程资源导出：storyboard_md / courseware_html / json / mp4。"""
    project_data = load_project(project_id)
    if project_data is None:
        raise FileNotFoundError(f"未找到项目: {project_id}")

    source_dir = resolve_existing_project_dir(project_id) or (PROJECTS_DIR / project_id)
    export_dir = PROJECTS_DIR / project_id / "exports"
    export_dir.mkdir(parents=True, exist_ok=True)

    if fmt == "json":
        out_path = export_dir / f"{project_id}.json"
        out_path.write_text(json.dumps(project_data, ensure_ascii=False, indent=2), encoding="utf-8")

    elif fmt == "storyboard_md":
        out_path = export_dir / f"{project_id}_storyboard.md"
        out_path.write_text(_build_storyboard_markdown(project_data), encoding="utf-8")
        project_data["resources"]["export_urls"]["storyboard_md"] = to_static_url(out_path)
        save_project(project_data)

    elif fmt == "courseware_html":
        out_path = export_dir / f"{project_id}_courseware.html"
        composer.export_courseware_html(project_data, str(out_path))
        project_data["resources"]["export_urls"]["courseware_html"] = to_static_url(out_path)
        save_project(project_data)

    elif fmt == "mp4":
        out_path = export_dir / f"{project_id}_full.mp4"
        composer.export_full_mp4(project_data, str(source_dir), str(out_path))
        project_data["resources"]["export_urls"]["full_video_mp4"] = to_static_url(out_path)
        save_project(project_data)

    else:
        raise ValueError(f"不支持的导出格式: {fmt}")

    return {
        "format": fmt,
        "download_url": to_static_url(out_path, cache_bust=True),
        "file_size_bytes": out_path.stat().st_size if out_path.exists() else 0,
    }


def _build_storyboard_markdown(project: dict[str, Any]) -> str:
    ka = project.get("knowledge_analysis", {})
    lines = [
        f"# 分镜教学脚本：{project['topic']}",
        "",
        f"- **学科**：{project.get('subject', '')}",
        f"- **受众**：{project.get('target_audience', '')}",
        f"- **教学场景**：{project.get('teaching_scenario', '')}",
        f"- **核心概括**：{ka.get('summary', '')}",
        "",
        "## 一、全局符号账本（Symbol Ledger）",
        "",
        "| 符号 | 名称 | 含义 | 色标 | 视觉角色 |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ]
    for sym in project.get("symbol_ledger", []):
        lines.append(
            f"| `${sym['latex']}$` | {sym['name']} | {sym['meaning']} | `{sym['color_hex']}` | {sym.get('visual_role', '')} |"
        )
    lines.extend(["", "## 二、分镜脚本明细", ""])
    for s in project.get("scenes", []):
        lines.extend(
            [
                f"### {s['index'] + 1}. {s['title']}（`{s['scene_type']}` · {s['duration_sec']}s）",
                f"- **教学阶段**：{s.get('pedagogy_phase', '')}",
                f"- **讲解词**：{s['narration']}",
                f"- **画面设计**：{s['visual_description']}",
                "",
            ]
        )
    return "\n".join(lines)
