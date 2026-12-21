# Python 教学动画引擎

从仓库根目录执行以下命令。本模块只修改 backend/engine。组长的 FastAPI 通过 backend/services/pipeline_service.py 调用四个模块的五个函数。合并后请安装本目录的 requirements.txt，它也会安装原后端依赖。

## 环境与运行

Windows、Python 3.12、PowerShell。使用 Cairo CPU 渲染，imageio-ffmpeg 提供 FFmpeg，示例用 Text 绘制数学符号，无需 CUDA、独显或 LaTeX。Windows 需要微软雅黑，Linux 请安装 Noto Sans CJK，必要时设置 ENGINE_FONT 为中文字体路径。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/engine/requirements.txt
if (!(Test-Path .env)) { Copy-Item .env.example .env }
.\.venv\Scripts\python.exe -m backend.engine.demo 快速排序 --subject 数据结构 --out backend/storage/projects/demo_sort
.\.venv\Scripts\python.exe -m backend.engine.demo 梯度下降 --subject 机器学习 --out backend/storage/projects/demo_grad
.\.venv\Scripts\python.exe -m unittest backend.engine.test_engine -v
.\.venv\Scripts\python.exe backend/tests/test_api.py
```

生成目录包含 project.json、audio、video、lesson.mp4、lesson.html 和 lesson.md。用 --audio-only 单测规划和配音，随后指定相同 --out 和 --resume 可复用讲稿与配音。重复运行会覆盖该目录的同名结果。直接双击 HTML 即可答题。

## 配置与联调

- 未配置密钥时，快速排序使用内置脚本，梯度下降复用 contracts/mock_project.json 的教学内容。两者都重新生成语音、字幕与动画。其他主题需要在仓库根目录 .env 中配置 LLM_API_KEY、LLM_BASE_URL 和 LLM_MODEL。可选 MANIM_LLM_MODEL 指定代码模型。选用支持 JSON 对象输出的 OpenAI 兼容接口。不要提交 .env。
- 配置密钥后，规划器向所选模型发送课程信息和字段定义，校验 Schema、分镜数、符号引用及资源数。格式错误允许再生成一次。指标中的 token 数仅统计规划请求。可用上方命令换成新主题测试。模型、网络和计算机性能都会影响总耗时。
- 默认配音会将旁白发送到 Edge-TTS。MP3 时长来自 mutagen，分句时间来自语音服务。Windows 在网络失败时尝试本机中文语音，也可在 PowerShell 设置 $env:ENGINE_LOCAL_TTS='1'。本机音色不同，字幕按句长估算。合成失败返回 failed。
- 渲染器优先使用教师源码。支持 from manim import * 及单个 Scene 子类中的 construct(self)，可用方法见 manim_engine.py。配置模型后会将分镜、符号、错误和待修代码发给模型，最多修复三次。无密钥时可补全类或 construct 缺失的冒号。失败返回 fallback_ready，导出时由卡片代替。默认 -ql，预览动画约 480p，成片按 global_config 缩放，演示 CLI 采用 720p、24 fps。
- 渲染采用 AST 限制、独立临时目录、精简环境变量和 120 秒子进程超时。这些措施无法提供操作系统级安全隔离。仅在可信本地环境演示，切勿将代码执行接口直接对公网开放。多用户部署应将渲染移到禁网、限时限内存、无密钥的独立容器。
- FFmpeg 读取项目目录内的本地素材或后端 /static/ 映射。无音频时使用静音，无视频时用卡片，按字幕时间烧录。HTML 沿用组长离线模板并处理题目文本转义、无选项题与字母答案。
