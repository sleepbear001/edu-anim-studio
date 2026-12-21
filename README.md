# EduAnim Studio — AI 教学动画与课程资源生成系统

> 郑州大学卓越工程师学院「大模型与算法」课题设计 — 项目三

面向课堂教学、线上微课与数字化课程资源建设，基于 **LLM + LLM2Manim 教学规划与符号账本 + Manim 程序化动画 + Remotion 组件化合成** 构建“知识理解—内容策划—视觉表达—资源合成—教学复用”的智能化教学动画创作工作台。

---

## 一、核心文档与契约（开工必读）

| 文件 | 用途 | 面向角色 |
| :--- | :--- | :--- |
| [docs/01_系统设计方案与三人分工说明书.md](docs/01_系统设计方案与三人分工说明书.md) | 架构总览、三人职责边界、7天冲刺计划、评测与汇报方案 | 全员必读 |
| [docs/02_后端API与引擎接口规范.md](docs/02_后端API与引擎接口规范.md) | 8 个 REST API 契约 + 4 个 Python 核心引擎函数签名 | 负责人 / 队友1 / 队友2 |
| [docs/03_Git代码上传与协作操作手册.md](docs/03_Git代码上传与协作操作手册.md) | 零基础 Git 克隆、切分支、代码上传与 PR 合并手册 | 全员实操必看 |
| [contracts/project_schema.json](contracts/project_schema.json) | 全系统唯一统一数据结构 `ProjectData`（JSON Schema） | 全员严格遵守 |
| [contracts/mock_project.json](contracts/mock_project.json) | 《梯度下降算法原理与几何直观》完整示范数据 | 队友2 前端脱离开发基准 |

---

## 二、目录结构与文件所有权

```text
.
├── contracts/                  # 【负责人】唯一数据契约与 Mock 基准
├── docs/                       # 【负责人】设计文档、API 规范、评测报告与 PPT
├── backend/
│   ├── routers/                # 【负责人】FastAPI 路由层
│   ├── services/               # 【负责人】任务调度、进度追踪、预置案例与持久化
│   ├── engine/                 # 【队友 1】planner / tts / manim自修复 / composer 纯 Python 模块
│   └── storage/presets/        # 【负责人】答辩预置精品缓存案例
└── frontend/                   # 【队友 2】React + Vite + Tailwind + Remotion Player 工作台
```

---

## 三、三人 Git 协作规范（防止代码冲突）

为了 1 周冲刺期间互不覆盖代码，请严格按**分支隔离 + 目录隔离**开发：

| 成员 | 负责目录 | 个人开发分支 | 同步方式 |
| :--- | :--- | :--- | :--- |
| **负责人（整合/汇报）** | `contracts/`, `docs/`, `backend/routers/`, `backend/services/` | `main` / `feat/backend-integration` | 审核并合并各分支到 `main` |
| **队友 1（Python 内核）** | `backend/engine/` | `feat/ai-manim-engine` | 每日晚间 push 并向 `main` 提 PR |
| **队友 2（前端工作台）** | `frontend/` | `feat/web-studio-ui` | 每日晚间 push 并向 `main` 提 PR |

### 常用协作命令速查

```bash
# 1. 首次拉取仓库并切到自己的分支（以队友 1 为例）
git clone <你的GitHub仓库地址>
cd <仓库目录>
git checkout -b feat/ai-manim-engine

# 2. 每天开工前先同步主干最新契约与更新
git checkout main
git pull origin main
git checkout feat/ai-manim-engine
git merge main

# 3. 写完一个功能后提交并推送
git add .
git commit -m "feat(engine): 完成 planner 与符号账本生成"
git push -u origin feat/ai-manim-engine
```

> **安全提醒**：复制 `.env.example` 为 `.env` 并填写自己的 `LLM_API_KEY`，`.env` 已在 `.gitignore` 中排除，**切勿将真实密钥提交到仓库**。

---

## 四、三合一完整系统快速启动（已联调验证）

本仓库 `main` 分支已完成 **统一后端 + AI/Manim 渲染引擎 + React/Remotion 工作台** 全链路合并，并预置了 **《梯度下降》** 和 **《快速排序》** 两套带真实配音与 Manim 动画的秒开案例（无 API Key 也可直接演示；填入 `.env` 的 `LLM_API_KEY` 后可实时生成任意新知识点）。

### 1. 启动后端（端口 `8000`）
```powershell
# 首次运行需安装依赖
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt

# 启动 FastAPI 服务（Swagger 文档: http://localhost:8000/docs）
.\.venv\Scripts\uvicorn.exe backend.main:app --reload --port 8000
```

### 2. 启动前端工作台（端口 `5173`）
另开一个终端窗口：
```powershell
cd frontend
npm install
npm run dev
```
打开浏览器访问 `http://localhost:5173`，勾选首页 **“使用后端服务”**，即可一键秒开预置精品案例或输入知识点实时生成、二次编辑与导出（MP4 / 交互 HTML 课件 / Markdown 脚本 / JSON）。

### 3. 全量自动化测试与预置案例重建
```powershell
# 后端引擎单元测试（6项）
.\.venv\Scripts\python.exe -m unittest backend.engine.test_engine -v

# 后端 8 接口全链路集成测试（含真实配音、Manim 渲染与 MP4 导出）
.\.venv\Scripts\python.exe backend/tests/test_api.py

# 前端单元测试（14项）与构建
npm --prefix frontend test
npm --prefix frontend run build

# 重新生成答辩预置案例
.\.venv\Scripts\python.exe backend/scripts/build_presets.py
```

