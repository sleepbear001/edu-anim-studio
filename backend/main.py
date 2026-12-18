"""EduAnim Studio 统一后端主入口（由负责人维护）。

启动命令（在项目根目录执行）：
    uvicorn backend.main:app --reload --port 8000
启动后访问 Swagger 交互接口文档：
    http://localhost:8000/docs
"""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from backend.config import STORAGE_DIR, settings
from backend.routers.projects import router as projects_router
from backend.services.storage_service import bootstrap_default_presets


@asynccontextmanager
async def lifespan(_app: FastAPI):
    bootstrap_default_presets()
    yield


app = FastAPI(
    title="EduAnim Studio — AI 教学动画与课程资源生成系统后端",
    description="统一整合知识规划、符号账本、TTS配音、Manim自修复渲染与多形态资源导出接口。",
    version="1.0.0",
    lifespan=lifespan,
)

# 允许 React / Vite / Remotion 前端本地开发跨域访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 挂载静态媒体目录（音频/视频/导出课件）
app.mount("/static", StaticFiles(directory=str(STORAGE_DIR)), name="static")

# 注册业务路由
app.include_router(projects_router)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "backend.main:app",
        host=settings.backend_host,
        port=settings.backend_port,
        reload=True,
    )
