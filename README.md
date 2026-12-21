# EduAnim Studio — AI 教学动画与课程资源生成系统

> **郑州大学卓越工程师学院 ·「大模型与算法」课题设计（项目三）**  
> 一站式面向教师的 **AI 辅助备课与多形态数字化课程资源创作工作台**，打通 **「知识理解 — 内容策划 — 视觉表达 — 资源合成 — 教学复用」** 五阶段智能化流水线。

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi&logoColor=white)
![Manim](https://img.shields.io/badge/Manim_CE-0.19.0_Cairo-4F46E5)
![React](https://img.shields.io/badge/React-18_+_Remotion_4-61DAFB?logo=react&logoColor=black)
![LLM](https://img.shields.io/badge/LLM-DeepSeek_/_OpenAI_Compatible-0EA5E9)
![Tests](https://img.shields.io/badge/Automated_Tests-22%2F22_Passing-10B981)

---

## 一、项目简介与界面实景

传统制作 3Blue1Brown 风格的数学、算法或实验原理教学动画门槛极高，而通用文生视频模型又难以准确绘制严谨公式与逻辑推演、且无法局部二次编辑。  
**EduAnim Studio** 深度吸收论文 **LLM2Manim (`arXiv:2604.05266`)** 的教学法引导思想，采用 **“云端大模型推理 + 本地 Manim/Remotion 双引擎精准渲染”** 的轻量化混合架构（**无需本地高端显卡、无需安装 LaTeX**），输入一个知识点或实验任务，即可自动生成带中文配音、短句同步字幕、程序化矢量动画以及全套可复用课程资源（知识卡片、交互随堂习题、符号账本、离线交互 HTML 课件与 MP4 成片）。

### 1. 初始创作首页 & AI 教研小助手「小智」
支持 **先选教学对象 → 动态联动 K12 全科 / 大学工理文医经管大类**、四大教学场景卡片、一键秒开预置精品课程，以及右下角可对话构思提示词并 **一键回填创作表单** 的动态 SVG 小机器人「小智」。

![EduAnim Studio 初始创作首页](docs/ppt_assets/01_home.png)

### 2. 人机协同（HITL）审阅工作台与倍速播放
内置 Remotion 实时视频合成播放器，支持 **`0.5× ~ 2.0×` 音画字幕同步变速**、分镜快切、全要素二次编辑（标题、讲解词、画面描述、LaTeX 公式、同步字幕、主题色与 Manim 源码）以及 **单分镜局部重生成**。

![工作台视频播放与分镜编辑](docs/ppt_assets/03_studio_video.png)

### 3. 多形态配套课程资源自动生成（知识卡片 · 随堂交互练习 · 符号账本 · 课件）
一次生成即同步产出 **KaTeX 知识点卡片**、**带自动判分与原理解析的随堂交互习题**、**全局符号账本（Symbol Ledger）** 与 **可离线双击打开的交互式 HTML 课件**。

| 随堂交互练习（即时判分 + 解析） | 全局符号账本（Symbol Ledger） |
| :---: | :---: |
| ![随堂交互练习](docs/ppt_assets/05_quizzes.png) | ![全局符号账本](docs/ppt_assets/06_symbol_ledger.png) |

---

## 二、核心功能亮点

- **🤖 AI 教研小助手「小智」（`POST /api/assistant/chat`）**：面向不熟悉 Prompt 编写的一线教师，对话式优化教学思路与动画描述，自动输出结构化推荐卡片，点击 **「一键填入创作表单」** 即可完成全部参数配置。
- **🎯 全学段联动与四大教学场景**：覆盖 `小学高年级 / 初中生 / 高中生 / 大学本科生 / 硕士博士研究生 / 职业教育与工程实训`，智能联动对应学科与大学五大门类分组（支持自定义学科），适配 **微课讲解、课堂导入、实验演示、复习巩固** 场景。
- **📐 LLM2Manim 范式工程化落地**：
  - **教学法对齐**：按导入 → 原理剖析 → 动态演示 → 案例对比 → 总结巩固组织 4~6 幕分镜；
  - **全局符号账本（Symbol Ledger）**：强约束全片数学符号与配色一致，降低学习认知负荷；
  - **AST 安全校验 + 3 轮自修复 + 100% 兜底**：严格限制安全导入并拦截危险调用与死循环，Manim 渲染报错自动回传大模型修复（最多 3 轮），超限优雅降级为 Remotion 概念图文卡，端到端永不崩溃。
- **⚡ 并行配音加速 + 双层音画精准同步**：
  - `asyncio.gather` 并发合成 Edge-TTS 中文语音与句级时间戳（较串行提速 **4~5×**，断网自动降级 Windows 本机语音）；
  - 前后端双保险将长字幕按逗号/分号拆分为 `≤26` 字短句，避免底部遮挡；
  - 将句级字幕时间轴注入大模型引导分步 `self.wait(...)` 停顿，并在渲染后用 FFmpeg `setpts` 自动校准时长至 **`±0.1s`**，彻底告别“动画播太快、字幕跟不上”。
- **⏳ 透明化进度与实时 ETA 倒计时**：实时展示五阶段步骤条、生成日志、已用时间与动态校准的预计剩余分钟进度条。
- **📦 一键多形态资源导出**：支持导出 **完整成片 MP4**、**单文件离线交互 HTML 课件**、**分镜脚本 Markdown** 与 **完整工程 JSON**。

---

## 三、系统技术架构

```text
[浏览器前端工作台 · localhost:5173]
  React 18 + TypeScript + Vite + Remotion 4 Player + KaTeX + 小智 AI 助手
                         │  REST API (/api/*) & 静态媒体 (/static/*)
                         ▼
┌────────────────────────────────────────────────────────────────────────┐
│            本地统一调度与渲染后端 · FastAPI (localhost:8000)             │
│  • 统一契约与路由层：8+1 标准 REST API / 异步状态机 / 动态 ETA / 防缓存  │
│  • 本地 Manim CE 0.19 (Cairo CPU)：AST 校验 + 3 轮自修复 + 概念卡兜底   │
│  • 本地 FFmpeg 媒体管线：setpts 音画时长校准 + SRT 烧录 + MP4 成片合成   │
│  • 持久化与秒开预置库：backend/storage/presets/（梯度下降 & 快速排序）    │
└──────────────────┬───────────────────────────────────┬─────────────────┘
                   │ OpenAI 兼容 JSON API              │ 并发语音合成
                   ▼                                   ▼
         ☁️ 云端大模型（DeepSeek 等）          ☁️ 微软 Edge-TTS（免费）
      • 知识解析 / 符号账本 / 脚本与习题          • 自然中文配音 MP3
      • Manim 代码生成与报错自动修复             • 句级精准字幕时间戳
      • AI 教研小助手对话与一键选题推荐          （断网自动降级本机语音）
```

---

## 四、快速开始（本地一键运行）

> **环境要求**：Windows / macOS / Linux，Python `3.12`（无需独立显卡与 LaTeX），Node.js `20+`。  
> **零密钥即可体验**：仓库已内置 **《梯度下降算法原理与几何直观》** 与 **《快速排序的分治思想与分区过程》** 两套带真实中文配音与 Manim 动画的预置精品案例；填入大模型 API Key 后即可解锁**任意全新知识点实时生成与小智在线对话**。

### 1. 克隆仓库并配置环境变量（可选）
```powershell
git clone https://github.com/sleepbear001/edu-anim-studio.git
cd edu-anim-studio

# 复制环境变量模板并填入自己的 OpenAI 兼容 API Key（推荐 DeepSeek / 通义千问等）
Copy-Item .env.example .env
```

`.env` 核心配置示例（`.env` 已在 `.gitignore` 屏蔽，仅存本地）：
```env
LLM_API_KEY=your_api_key_here
LLM_BASE_URL=https://api.deepseek.com/v1
LLM_MODEL=deepseek-chat
```

### 2. 启动统一后端（端口 `8000`）
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt

# 启动 FastAPI 服务（Swagger 交互文档: http://localhost:8000/docs）
.\.venv\Scripts\uvicorn.exe backend.main:app --host 127.0.0.1 --port 8000
```

### 3. 启动前端工作台（端口 `5173`）
另开一个终端窗口：
```powershell
cd frontend
npm install
npm run dev
```
打开浏览器访问 **http://localhost:5173/**，即可直接体验完整系统！

---

## 五、自动化测试与常用脚本

全栈内置 **22 项自动化单元测试**（后端引擎 6 项 + 前端逻辑 16 项）及全链路集成冒烟测试：

```powershell
# 1. 后端引擎单元测试（6 项：Schema 校验、重规划修复、Manim 语法自修复、安全拦截、超时与时间戳）
.\.venv\Scripts\python.exe -m unittest backend.engine.test_engine -v

# 2. 后端全链路 8 接口集成测试（真实配音 + Manim 渲染 + 局部重生成 + MP4/HTML/MD/JSON 导出）
.\.venv\Scripts\python.exe backend/tests/test_api.py

# 3. 前端单元测试（16 项：时间轴、短句字幕、习题判分、轮询、学段联动、剩余时间估算与审阅流）与生产构建
npm --prefix frontend test
npm --prefix frontend run build

# 4. 重新构建答辩预置音视频案例
.\.venv\Scripts\python.exe backend/scripts/build_presets.py
```

---

## 六、项目目录结构与文档导航

```text
edu-anim-studio/
├── contracts/                                # 全局唯一数据契约
│   ├── project_schema.json                   # ProjectData JSON Schema (Draft 2020-12)
│   └── mock_project.json                     # 标准示范数据结构
├── docs/                                     # 完整设计、协作与答辩交付材料
│   ├── 01_系统设计方案与三人分工说明书.md     # 总体架构、分工与评测方案
│   ├── 02_后端API与引擎接口规范.md            # REST API 契约与 Python 引擎函数签名
│   ├── 03_Git代码上传与协作操作手册.md        # 三人分支隔离协作手册
│   ├── 04_上台答辩逐字演讲稿.md               # 6~7 分钟逐页答辩讲稿
│   ├── EduAnim_Studio_答辩演示PPT.pptx        # 12 页 16:9 答辩 PPT（内嵌 2 段实录视频）
│   └── ppt_assets/                           # 高清实景截图与 PPT 生成脚本
├── backend/                                  # FastAPI 统一后端 + Python 多模态引擎
│   ├── main.py                               # 服务入口、CORS、静态托管与预置初始化
│   ├── schemas.py                            # 统一请求/响应 Pydantic 模型
│   ├── routers/projects.py                   # 8+1 核心 REST API 路由
│   ├── services/                             # pipeline_service / storage_service / assistant_service
│   ├── engine/                               # planner / tts_engine / manim_engine / video / composer
│   ├── scripts/build_presets.py              # 一键固化答辩预置精品案例脚本
│   ├── storage/presets/                      # 预渲染的真实音视频示范案例（梯度下降 & 快速排序）
│   └── tests/test_api.py                     # 全链路 API 冒烟测试
└── frontend/                                 # React 18 + Vite + Remotion 4 Web 工作台
    ├── main.tsx                              # 首页创作中心 & 审阅工作台主应用
    ├── Workspace.tsx                         # 实时 ETA 进度页、分镜时间线与品牌组件
    ├── AssistantWidget.tsx                   # 「小智」动态 SVG 形象与 AI 教研小助手
    ├── Film.tsx                              # Remotion 4 套教学视频模板与短句字幕合成
    ├── core.mjs / flow.mjs                   # 时间轴、字幕切分、学段联动与状态纯逻辑
    └── tests.mjs                             # 16 项前端自动化测试
```

---

## 七、参考论文与开源致谢

- **LLM2Manim**: *Pedagogy-Aware AI Generation of STEM Animations* ([arXiv:2604.05266](https://arxiv.org/abs/2604.05266))
- **Manim Community**: [https://github.com/ManimCommunity/manim](https://github.com/ManimCommunity/manim)
- **Remotion**: [https://github.com/remotion-dev/remotion](https://github.com/remotion-dev/remotion)
- **Edge-TTS / FastAPI / KaTeX**: 为本项目提供语音合成、异步接口编排与公式排版支撑。

> 欢迎各位老师与同学 Star、试用并提出宝贵意见！
