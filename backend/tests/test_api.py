"""全部 8 个 REST API 接口的端到端冒烟测试（无需外部 API Key，直接验证契约闭环）。"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from fastapi.testclient import TestClient  # noqa: E402

from backend.main import app  # noqa: E402


def run_smoke_tests() -> None:
    with TestClient(app) as client:
        # 0. 健康检查
        r = client.get("/api/health")
        assert r.status_code == 200 and r.json()["code"] == 0

        # 1. 获取预置精品案例列表
        r = client.get("/api/presets")
        assert r.status_code == 200
        presets = r.json()["data"]["items"]
        assert len(presets) >= 1, "应至少自动加载 1 个预置案例"
        preset_id = presets[0]["project_id"]

        # 2. 触发新建项目异步全链路生成
        r = client.post(
            "/api/projects/generate",
            json={
                "topic": "快速排序的分治思想与分区过程",
                "subject": "数据结构与算法",
                "target_audience": "大学本科生",
                "teaching_scenario": "微课讲解",
            },
        )
        assert r.status_code == 200 and r.json()["code"] == 0
        new_id = r.json()["data"]["project_id"]

        # 3. 轮询生成状态（TestClient 会同步执行完 BackgroundTasks）
        r = client.get(f"/api/projects/{new_id}/status")
        assert r.status_code == 200
        status_data = r.json()["data"]
        assert status_data["progress_percent"] == 100
        assert status_data["status"] in ("ready", "partial_failed")

        # 4. 获取完整 ProjectData
        r = client.get(f"/api/projects/{new_id}")
        assert r.status_code == 200
        proj = r.json()["data"]
        assert proj["topic"] == "快速排序的分治思想与分区过程"
        assert len(proj["scenes"]) >= 1
        first_scene_id = proj["scenes"][0]["scene_id"]

        # 5. 更新全局配置
        r = client.patch(f"/api/projects/{new_id}/config", json={"theme": "tech_blue", "show_subtitles": False})
        assert r.status_code == 200 and r.json()["data"]["theme"] == "tech_blue"

        # 6. 教师编辑单分镜
        r = client.patch(
            f"/api/projects/{new_id}/scenes/{first_scene_id}",
            json={"narration": "这是教师在工作台修改后的全新讲解词。"},
        )
        assert r.status_code == 200
        assert r.json()["data"]["narration"] == "这是教师在工作台修改后的全新讲解词。"

        # 7. 单分镜局部重渲染（验证真实配音与防缓存时间戳 URL）
        r = client.post(
            f"/api/projects/{new_id}/scenes/{first_scene_id}/rerender",
            json={"regenerate_audio": True, "regenerate_manim_code": False, "rerender_video": True},
        )
        assert r.status_code == 200 and r.json()["code"] == 0
        rerendered = r.json()["data"]
        assert rerendered["audio"]["status"] == "ready"
        assert "?v=" in (rerendered["audio"]["audio_url"] or "")

        # 8. 多形态资源导出（courseware_html + storyboard_md + json + mp4）
        for fmt in ("courseware_html", "storyboard_md", "json", "mp4"):
            r = client.post(f"/api/projects/{new_id}/export", json={"format": fmt})
            assert r.status_code == 200 and r.json()["code"] == 0, f"导出 {fmt} 失败: {r.text}"
            dl_url = r.json()["data"]["download_url"]
            assert r.json()["data"]["file_size_bytes"] > 0, f"导出 {fmt} 文件为空"
            static_resp = client.get(dl_url)
            assert static_resp.status_code == 200, f"静态资源不可访问: {dl_url}"

        # 9. 验证预置案例可读
        r = client.get(f"/api/projects/{preset_id}")
        assert r.status_code == 200 and r.json()["data"]["project_id"] == preset_id

    print("✅ 全部 8 个核心 API + 预置案例 + 静态导出访问冒烟测试通过！")


if __name__ == "__main__":
    run_smoke_tests()
