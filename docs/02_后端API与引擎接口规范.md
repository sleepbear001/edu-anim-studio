# 后端 API 契约与 Python 引擎接口规范

> **适用对象**：
> - **负责人（你）**：据此实现统一 FastAPI 主控后端，保证前后端与引擎的对接零返工。
> - **队友 1（Python 内核）**：严格按 **第二部分** 暴露 4 个 Python 函数签名，黑盒交付给后端调用。
> - **队友 2（前端工作台）**：严格按 **第一部分** 联调接口；Day 1~Day 3 先基于 `contracts/mock_project.json` 开发。

---

## 一、统一后端 REST API 规范（前端 ↔ 负责人 FastAPI）

* **基础地址（本地开发）**：`http://localhost:8000`
* **静态媒体挂载**：`http://localhost:8000/static/...`（存放各项目的 `.mp3`、分镜 `.mp4`、导出成片与课件）
* **统一响应包装格式**：所有 JSON 接口统一遵循以下外层结构，前端无需猜测字段：

```json
{
  "code": 0,
  "message": "ok",
  "data": {}
}
```
> `code = 0` 表示成功；非 0 表示业务/系统异常（如 `4001` 参数校验失败、`5001` 模型调用异常、`5002` 渲染失败），`message` 给前端 Toast 弹窗展示。

---

### 1. 获取预置精品案例列表（答辩“秒开”核心接口）
* **Endpoint**：`GET /api/presets`
* **用途**：前端首页或左上角下拉框一键加载已缓存好的精品 Demo 案例，确保答辩绝不冷场。
* **响应 `data`**：
```json
{
  "items": [
    {
      "project_id": "proj_grad_descent_demo",
      "topic": "梯度下降算法原理与几何直观",
      "subject": "人工智能与机器学习",
      "duration_sec": 73.0,
      "scene_count": 5,
      "status": "ready"
    }
  ]
}
```

### 2. 创建并异步触发全链路生成
* **Endpoint**：`POST /api/projects/generate`
* **请求体**：
```json
{
  "topic": "快速排序的分治思想与分区过程",
  "subject": "数据结构与算法",
  "target_audience": "大学本科生",
  "teaching_scenario": "微课讲解",
  "global_config": {
    "theme": "dark_academic",
    "voice": "zh-CN-YunxiNeural",
    "speech_rate": "+0%"
  }
}
```
* **响应 `data`**（立即返回 `project_id`，后端用 FastAPI `BackgroundTasks` 异步执行流水线）：
```json
{
  "project_id": "proj_20261218_a1b2c3",
  "status": "planning"
}
```

### 3. 轮询项目生成进度（供前端展示流水线进度条）
* **Endpoint**：`GET /api/projects/{project_id}/status`
* **建议轮询间隔**：前端每 `1500ms` 轮询一次，直到 `status` 变为 `ready` / `partial_failed` / `failed`。
* **响应 `data`**：
```json
{
  "project_id": "proj_20261218_a1b2c3",
  "status": "rendering",
  "progress_percent": 65,
  "current_stage": "正在渲染第 3/5 个分镜（Manim 自修复第 1 次重试）",
  "stage_logs": [
    "✓ 知识解析与符号账本生成完成（4.2s）",
    "✓ 5 个分镜配音与字幕时间戳生成完成（3.1s）",
    "✓ 分镜 02 Manim 动画渲染成功（11.5s）",
    "⏳ 正在渲染分镜 03 Manim 动画..."
  ]
}
```

### 4. 获取完整项目数据（驱动工作台与 Remotion Player）
* **Endpoint**：`GET /api/projects/{project_id}`
* **响应 `data`**：完整符合 [project_schema.json](../contracts/project_schema.json) 的 `ProjectData` 对象（结构与 [mock_project.json](../contracts/mock_project.json) 完全一致）。

### 5. 更新全局样式/字幕/音色配置（毫秒级响应前端预览）
* **Endpoint**：`PATCH /api/projects/{project_id}/config`
* **请求体**（支持部分字段更新）：
```json
{
  "theme": "tech_blue",
  "primary_color": "#38BDF8",
  "show_subtitles": true
}
```
* **响应 `data`**：更新后的 `global_config` 对象。

### 6. 教师人工编辑单分镜内容（不立即重渲染，仅保存草稿）
* **Endpoint**：`PATCH /api/projects/{project_id}/scenes/{scene_id}`
* **用途**：教师在工作台修改某分镜的讲解词、画面描述、字幕文本、模板要点或 Manim 源码。
* **请求体**（传哪些改哪些）：
```json
{
  "title": "核心公式：负梯度为什么指向下坡？",
  "narration": "修改后的教师讲解词...",
  "visual_description": "把切线颜色加粗并增加原点标注",
  "manim_code": "from manim import * ...",
  "template_props": {
    "subtitle": "更新后的副标题"
  }
}
```
* **响应 `data`**：更新后的该 `Scene` 对象。

### 7. 单分镜局部重生成/重渲染（HITL 核心亮点接口）
* **Endpoint**：`POST /api/projects/{project_id}/scenes/{scene_id}/rerender`
* **请求体**：
```json
{
  "regenerate_audio": true,
  "regenerate_manim_code": false,
  "rerender_video": true
}
```
> **说明**：
> - 如果教师只改了讲解词 → `regenerate_audio: true, rerender_video: false`（2 秒内刷新配音与时长）。
> - 如果教师直接改了 `manim_code` → `regenerate_manim_code: false, rerender_video: true`（直接用教师改好的代码重新渲染该分镜）。
> - 如果教师改了 `visual_description` 想让 AI 重写代码 → `regenerate_manim_code: true, rerender_video: true`。
* **响应 `data`**：更新后的该 `Scene` 对象（含最新 `audio_url`、`video_url`、`duration_sec` 与 `render_status`）。

### 8. 一键导出多形态教学资源
* **Endpoint**：`POST /api/projects/{project_id}/export`
* **请求体**：
```json
{
  "format": "mp4"
}
```
> `format` 可选值：`"mp4"`（完整合成视频）、`"storyboard_md"`（分镜脚本 Markdown）、`"courseware_html"`（独立可离线打开的 HTML 交互课件，含知识卡片+可交互习题+脚本）、`"json"`（完整工程数据）。
* **响应 `data`**：
```json
{
  "format": "mp4",
  "download_url": "/static/projects/proj_grad_descent_demo/exports/full_video.mp4",
  "file_size_bytes": 12458900
}
```

---

## 二、Python 核心引擎函数契约（负责人 FastAPI ↔ 队友 1 内核）

队友 1 的代码全部放在 `backend/engine/` 目录下，**不需要写任何 FastAPI 路由代码**，只需严格实现以下 4 个模块的入口函数。负责人将在 `backend/services/pipeline_service.py` 中直接 `import` 调用。

### 模块 1：`backend/engine/planner.py`（知识解析 + 脚本 + 伴生资源）
```python
def plan_course_project(
    topic: str,
    subject: str,
    target_audience: str = "大学本科生",
    teaching_scenario: str = "微课讲解",
    global_config: dict | None = None,
) -> dict:
    """
    输入知识点，调用 LLM 生成符合 project_schema.json 的初始 ProjectData 字典：
    - 必须完整填好: knowledge_analysis, symbol_ledger, scenes (含 narration, visual_description, template_props), resources (knowledge_cards, quizzes, courseware_markdown)
    - 此时每个 scene 的 audio.status = "pending", visual.render_status = "pending"
    - 建议控制总分镜数为 4~6 个，其中 manim_animation 分镜 2~3 个，确保总生成时间在 1~2 分钟内
    """
```

### 模块 2：`backend/engine/tts_engine.py`（配音 + 精准时长 + 字幕）
```python
async def synthesize_scene_audio(
    text: str,
    output_mp3_path: str,
    voice: str = "zh-CN-YunxiNeural",
    rate: str = "+0%",
) -> dict:
    """
    调用 edge-tts 生成 MP3 并解析时间戳，返回可直接写回 scene["audio"] 的字典：
    {
        "status": "ready",
        "audio_url": "...",          # 由后端填充或返回相对路径
        "duration_sec": 12.4,        # 音频真实时长（秒），用于精确驱动动画时长
        "subtitles": [
            {"start_sec": 0.0, "end_sec": 4.1, "text": "..."}
        ]
    }
    """
```

### 模块 3：`backend/engine/manim_engine.py`（代码生成 + 沙箱渲染 + 自动报错修复）
```python
def generate_and_render_manim_scene(
    scene: dict,
    symbol_ledger: list[dict],
    target_duration_sec: float,
    output_dir: str,
    existing_code: str | None = None,
    max_retries: int = 3,
) -> dict:
    """
    分镜级 Manim 渲染与细粒度自修复引擎：
    1. 若 existing_code 为空，则结合 scene + symbol_ledger + target_duration_sec 调用 LLM 生成 Manim 源码；
       若 existing_code 不为空（教师人工修改了代码），则直接跳过生成执行渲染。
    2. 在独立子进程沙箱中执行 `manim -ql ...`（720p/30fps 或 480p 加速预览，答辩案例可用 -qm/-qh）。
    3. 若返回码非 0，捕获 stderr 报错回传 LLM 局部修复，最多重试 max_retries 次。
    4. 若超过重试次数仍失败，不抛崩溃异常，返回降级标记 fallback_used=True！

    返回可直接更新 scene["visual"] 的字典：
    {
        "render_status": "ready" | "fallback_ready",
        "video_path": ".../scene_02.mp4" | None,
        "manim_code": "from manim import * ...",
        "fallback_used": False,
        "retry_count": 1,
        "error_log": None
    }
    """
```

### 模块 4：`backend/engine/composer.py`（多形态资源导出器）
```python
def export_full_mp4(project_data: dict, project_dir: str, output_mp4_path: str) -> str:
    """
    将所有分镜视频（含 Remotion 导出或 FFmpeg 兜底合成的卡片页 + Manim 片段）、
    对应音频轨与烧录字幕拼接为完整成片 MP4，返回 output_mp4_path。
    """

def export_courseware_html(project_data: dict, output_html_path: str) -> str:
    """
    基于 Jinja2 模板将知识解析、符号账本、知识点卡片、可交互随堂习题、分镜脚本
    渲染为一个单文件离线可打开的精美 HTML 课件，返回 output_html_path。
    """
```

---

## 三、协作铁律（防止联调翻车的 4 条约定）

1. **字段名禁止私自改动**：任何字段增删必须先告知负责人，由负责人统一更新 `contracts/project_schema.json` 并同步到群里。
2. **所有时间统一用秒（`float`），所有路径统一用正斜杠（`/`）**：前端 Remotion 内部按 `Math.round(duration_sec * fps)` 换算帧数，避免前后端帧率换算不一致。
3. **LLM 调用统一走环境变量**：全组统一使用 `.env` 中的 `LLM_API_KEY`、`LLM_BASE_URL`、`LLM_MODEL`（OpenAI 兼容格式），绝不把 Key 硬编码进代码或提交到 Git。
4. **单分镜必须“故障隔离”**：任何单个 Manim 分镜渲染失败都不允许导致整个项目接口 500 报错，必须落到 `fallback_ready` 状态，由前端自动用 `concept_card` 模板兜底呈现。
