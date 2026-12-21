"""统一 REST API 路由层（严格实现 docs/02_后端API与引擎接口规范.md 的全部 8 个接口）。"""

from __future__ import annotations

from fastapi import APIRouter, BackgroundTasks

from backend.schemas import (
    AssistantChatRequest,
    ExportProjectRequest,
    GenerateProjectRequest,
    GlobalConfigPatch,
    ScenePatchRequest,
    SceneRerenderRequest,
    fail,
    ok,
)
from backend.services import assistant_service, pipeline_service, storage_service

router = APIRouter(prefix="/api", tags=["EduAnim Studio API"])


@router.get("/health", summary="服务健康检查")
def health_check():
    return ok({"service": "EduAnim Studio Unified Backend", "version": "1.0.0"})


@router.post("/assistant/chat", summary="AI 教研小助手对话与一键选题推荐")
def assistant_chat(req: AssistantChatRequest):
    return ok(assistant_service.chat_with_assistant(req))


@router.get("/presets", summary="1. 获取预置精品案例列表（答辩秒开）")
def get_presets():
    return ok({"items": storage_service.list_presets()})


@router.post("/projects/generate", summary="2. 创建并异步触发全链路生成")
def generate_project(req: GenerateProjectRequest, background_tasks: BackgroundTasks):
    project_id = pipeline_service.create_project_stub(req)
    background_tasks.add_task(pipeline_service.run_full_generation_pipeline, project_id, req)
    return ok({"project_id": project_id, "status": "planning"})


@router.get("/projects/{project_id}/status", summary="3. 轮询项目生成进度")
def get_project_status(project_id: str):
    try:
        storage_service.sanitize_id(project_id)
    except ValueError as exc:
        return fail(4001, str(exc))
    state = pipeline_service.get_task_status(project_id)
    if state is None:
        return fail(4004, f"未找到项目 {project_id}")
    return ok(state)


@router.get("/projects/{project_id}", summary="4. 获取完整 ProjectData 数据")
def get_project(project_id: str):
    try:
        project_data = storage_service.load_project(project_id)
    except ValueError as exc:
        return fail(4001, str(exc))
    if project_data is None:
        return fail(4004, f"未找到项目 {project_id}")
    return ok(project_data)


@router.patch("/projects/{project_id}/config", summary="5. 更新全局样式/字幕/音色配置")
def update_global_config(project_id: str, patch: GlobalConfigPatch):
    try:
        project_data = storage_service.load_project(project_id)
    except ValueError as exc:
        return fail(4001, str(exc))
    if project_data is None:
        return fail(4004, f"未找到项目 {project_id}")

    updates = patch.model_dump(exclude_none=True)
    project_data["global_config"].update(updates)
    storage_service.save_project(project_data)
    return ok(project_data["global_config"])


@router.patch("/projects/{project_id}/scenes/{scene_id}", summary="6. 教师人工编辑单分镜内容")
def update_scene(project_id: str, scene_id: str, patch: ScenePatchRequest):
    try:
        project_data = storage_service.load_project(project_id)
    except ValueError as exc:
        return fail(4001, str(exc))
    if project_data is None:
        return fail(4004, f"未找到项目 {project_id}")

    scene = next((s for s in project_data["scenes"] if s["scene_id"] == scene_id), None)
    if scene is None:
        return fail(4004, f"未找到分镜 {scene_id}")

    if patch.title is not None:
        scene["title"] = patch.title
    if patch.narration is not None:
        scene["narration"] = patch.narration
    if patch.visual_description is not None:
        scene["visual_description"] = patch.visual_description
    if patch.manim_code is not None:
        scene["visual"]["manim_code"] = patch.manim_code
    if patch.template_props is not None:
        scene["visual"].setdefault("template_props", {}).update(patch.template_props)
    if patch.subtitles is not None:
        scene["audio"]["subtitles"] = [item.model_dump() for item in patch.subtitles]

    storage_service.save_project(project_data)
    return ok(scene)


@router.post("/projects/{project_id}/scenes/{scene_id}/rerender", summary="7. 单分镜局部重生成/重渲染（HITL）")
def rerender_scene(project_id: str, scene_id: str, req: SceneRerenderRequest):
    try:
        updated_scene = pipeline_service.rerender_single_scene(project_id, scene_id, req)
        return ok(updated_scene)
    except ValueError as exc:
        return fail(4001, str(exc))
    except (FileNotFoundError, KeyError) as exc:
        return fail(4004, str(exc))
    except Exception as exc:  # noqa: BLE001
        return fail(5002, f"局部重渲染失败: {exc}")


@router.post("/projects/{project_id}/export", summary="8. 一键导出多形态教学资源")
def export_project(project_id: str, req: ExportProjectRequest):
    try:
        result = pipeline_service.export_project_resource(project_id, req.format)
        return ok(result)
    except ValueError as exc:
        return fail(4001, str(exc))
    except FileNotFoundError as exc:
        return fail(4004, str(exc))
    except NotImplementedError as exc:
        return fail(5003, str(exc))
    except Exception as exc:  # noqa: BLE001
        return fail(5002, f"导出失败: {exc}")
