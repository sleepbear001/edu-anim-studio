"""项目持久化与预置精品案例管理服务。"""

from __future__ import annotations

import json
import re
import shutil
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from backend.config import CONTRACTS_DIR, PRESETS_DIR, PROJECTS_DIR, STORAGE_DIR


def now_iso() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def sanitize_id(raw_id: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,80}", raw_id):
        raise ValueError(f"非法 project_id: {raw_id}")
    return raw_id


def bootstrap_default_presets() -> None:
    """若 presets/ 中尚无默认示范案例，则自动从 contracts/mock_project.json 同步一份。"""
    mock_file = CONTRACTS_DIR / "mock_project.json"
    if not mock_file.exists():
        return
    data = json.loads(mock_file.read_text(encoding="utf-8"))
    project_id = data.get("project_id", "proj_grad_descent_demo")
    target_dir = PRESETS_DIR / project_id
    target_json = target_dir / "project.json"
    if not target_json.exists():
        target_dir.mkdir(parents=True, exist_ok=True)
        target_json.write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )


def get_project_dir(project_id: str, prefer_preset: bool = True) -> Path:
    pid = sanitize_id(project_id)
    preset_dir = PRESETS_DIR / pid
    project_dir = PROJECTS_DIR / pid
    if prefer_preset and (preset_dir / "project.json").exists() and not (project_dir / "project.json").exists():
        return preset_dir
    return project_dir


def resolve_existing_project_dir(project_id: str) -> Path | None:
    pid = sanitize_id(project_id)
    # 若用户对预置案例进行了编辑，优先读取 projects/ 下的工作副本，保护原始 preset 不被破坏
    for base in (PROJECTS_DIR, PRESETS_DIR):
        candidate = base / pid
        if (candidate / "project.json").exists():
            return candidate
    return None


def load_project(project_id: str) -> dict[str, Any] | None:
    pdir = resolve_existing_project_dir(project_id)
    if pdir is None:
        return None
    return json.loads((pdir / "project.json").read_text(encoding="utf-8"))


def save_project(project_data: dict[str, Any], as_preset: bool = False) -> Path:
    pid = sanitize_id(project_data["project_id"])
    project_data["updated_at"] = now_iso()
    base = PRESETS_DIR if as_preset else PROJECTS_DIR
    pdir = base / pid
    pdir.mkdir(parents=True, exist_ok=True)
    # 首次编辑预置案例时，将原预置目录的 audio/ 与 video/ 拷贝到工作副本，避免导出 MP4 跨目录找不到未修改分镜素材
    if not as_preset:
        preset_dir = PRESETS_DIR / pid
        if preset_dir.exists():
            for sub in ("audio", "video"):
                src_sub = preset_dir / sub
                dst_sub = pdir / sub
                if src_sub.is_dir() and not dst_sub.exists():
                    shutil.copytree(src_sub, dst_sub)
    target = pdir / "project.json"
    target.write_text(json.dumps(project_data, ensure_ascii=False, indent=2), encoding="utf-8")
    return target


def list_presets() -> list[dict[str, Any]]:
    bootstrap_default_presets()
    items: list[dict[str, Any]] = []
    if not PRESETS_DIR.exists():
        return items
    for child in sorted(PRESETS_DIR.iterdir()):
        pjson = child / "project.json"
        if not pjson.is_file():
            continue
        data = json.loads(pjson.read_text(encoding="utf-8"))
        scenes = data.get("scenes", [])
        total_duration = round(sum(float(s.get("duration_sec", 0)) for s in scenes), 1)
        items.append(
            {
                "project_id": data["project_id"],
                "topic": data["topic"],
                "subject": data.get("subject", ""),
                "target_audience": data.get("target_audience", ""),
                "duration_sec": total_duration,
                "scene_count": len(scenes),
                "status": data.get("status", "ready"),
            }
        )
    return items


def to_static_url(file_path: Path, cache_bust: bool = False) -> str:
    """将 backend/storage 下的本地文件路径转换为前端可访问的 /static/... URL。"""
    rel = file_path.resolve().relative_to(STORAGE_DIR.resolve())
    url = "/static/" + rel.as_posix()
    if cache_bust:
        url += f"?v={int(time.time() * 1000)}"
    return url
