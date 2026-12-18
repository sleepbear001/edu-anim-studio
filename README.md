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

## 四、统一后端快速启动（负责人已就绪）

后端骨架已完整实现 8 个 REST API、预置案例自动加载、离线交互 HTML 课件导出，并自带可联调占位引擎（队友 1 合入真实引擎前即可直接供前端调通）：

```bash
# 1. 创建并激活虚拟环境（Windows PowerShell）
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. 安装依赖
pip install -r backend/requirements.txt

# 3. 启动 FastAPI 统一后端（自动重载）
uvicorn backend.main:app --reload --port 8000

# 4. 打开交互式 Swagger API 文档测试所有接口
# 浏览器访问: http://localhost:8000/docs

# 5. 运行全接口冒烟测试
python backend/tests/test_api.py
```

