"""生成项目三《EduAnim Studio — AI 教学动画与课程资源生成系统》12 页 16:9 答辩演示 PPT。"""

from __future__ import annotations

from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent.parent
ASSETS = ROOT / "docs" / "ppt_assets"
USER_MEDIA = ROOT / "素材"
OUT_PPTX = ROOT / "docs" / "EduAnim_Studio_答辩演示PPT.pptx"

# === 统一视觉色板 ===
C_NAVY = RGBColor(0x0B, 0x17, 0x2C)
C_NAVY_CARD = RGBColor(0x13, 0x24, 0x42)
C_BG_LIGHT = RGBColor(0xF6, 0xF8, 0xFD)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_BORDER = RGBColor(0xDC, 0xE4, 0xF3)
C_INDIGO = RGBColor(0x4F, 0x46, 0xE5)
C_INDIGO_SOFT = RGBColor(0xEE, 0xF2, 0xFF)
C_CYAN = RGBColor(0x0E, 0xA5, 0xE9)
C_CYAN_LIGHT = RGBColor(0x38, 0xBD, 0xF8)
C_CYAN_SOFT = RGBColor(0xE0, 0xF2, 0xFE)
C_AMBER = RGBColor(0xF5, 0x9E, 0x0B)
C_AMBER_SOFT = RGBColor(0xFE, 0xF3, 0xC7)
C_GREEN = RGBColor(0x10, 0xB9, 0x81)
C_GREEN_SOFT = RGBColor(0xEC, 0xFD, 0xF5)
C_ROSE = RGBColor(0xF4, 0x3F, 0x5E)
C_TEXT = RGBColor(0x0F, 0x17, 0x2A)
C_SUB = RGBColor(0x47, 0x55, 0x69)
C_MUTED = RGBColor(0x64, 0x74, 0x8B)
C_LIGHT_TEXT = RGBColor(0xE2, 0xE8, 0xF0)

FONT = "Microsoft YaHei"


def set_bg(slide, color: RGBColor) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    fill_color: RGBColor,
    line_color: RGBColor | None = None,
    line_pt: float = 1.0,
    rounded: bool = True,
):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(left), Inches(top), Inches(width), Inches(height))
    if rounded:
        try:
            shp.adjustments[0] = 0.06
        except Exception:
            pass
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_color
    if line_color is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line_color
        shp.line.width = Pt(line_pt)
    return shp


def add_text(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    text: str,
    *,
    size: float = 14,
    bold: bool = False,
    color: RGBColor = C_TEXT,
    align: PP_ALIGN = PP_ALIGN.LEFT,
    valign: MSO_ANCHOR = MSO_ANCHOR.TOP,
    line_spacing: float = 1.25,
):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Pt(2)
    tf.margin_right = Pt(2)
    tf.margin_top = Pt(2)
    tf.margin_bottom = Pt(2)
    for idx, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        run = p.add_run()
        run.text = line
        run.font.name = FONT
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = color
    return tb


def add_pill(slide, left: float, top: float, width: float, height: float, text: str, bg: RGBColor, fg: RGBColor, size: float = 11):
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    try:
        shp.adjustments[0] = 0.5
    except Exception:
        pass
    shp.fill.solid()
    shp.fill.fore_color.rgb = bg
    shp.line.fill.background()
    tf = shp.text_frame
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.name = FONT
    r.font.size = Pt(size)
    r.font.bold = True
    r.font.color.rgb = fg
    return shp


def add_header(slide, section_tag: str, title: str, subtitle: str, page_no: int) -> None:
    set_bg(slide, C_BG_LIGHT)
    # 顶部细装饰条
    add_rect(slide, 0, 0, 13.333, 0.08, C_INDIGO, rounded=False)
    add_pill(slide, 0.55, 0.28, 2.35, 0.32, section_tag, C_INDIGO_SOFT, C_INDIGO, size=10.5)
    add_text(slide, 0.55, 0.66, 11.6, 0.48, title, size=24, bold=True, color=C_TEXT)
    add_text(slide, 0.55, 1.12, 11.8, 0.34, subtitle, size=12.5, color=C_SUB)
    # 底部页脚
    add_rect(slide, 0.55, 7.12, 12.23, 0.015, C_BORDER, rounded=False)
    add_text(slide, 0.55, 7.16, 8.0, 0.28, "EduAnim Studio · AI 教学动画与课程资源生成系统（郑州大学卓越工程师学院课题设计）", size=9.5, color=C_MUTED)
    add_text(slide, 11.6, 7.16, 1.18, 0.28, f"{page_no:02d} / 12", size=9.5, bold=True, color=C_INDIGO, align=PP_ALIGN.RIGHT)


def add_framed_image(
    slide,
    img_path: Path,
    left: float,
    top: float,
    max_w: float,
    max_h: float,
    caption: str | None = None,
) -> None:
    """保持原图纵横比居中放置在白底卡片框中，避免任何拉伸变形。"""
    cap_h = 0.34 if caption else 0.0
    add_rect(slide, left, top, max_w, max_h, C_WHITE, line_color=C_BORDER, line_pt=1.2, rounded=True)
    pad = 0.10
    avail_w = max_w - 2 * pad
    avail_h = max_h - 2 * pad - cap_h
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = min(avail_w / iw, avail_h / ih)
    w = iw * ratio
    h = ih * ratio
    x = left + (max_w - w) / 2
    y = top + pad + (avail_h - h) / 2
    slide.shapes.add_picture(str(img_path), Inches(x), Inches(y), width=Inches(w), height=Inches(h))
    if caption:
        add_text(
            slide,
            left + 0.14,
            top + max_h - cap_h - 0.02,
            max_w - 0.28,
            cap_h,
            caption,
            size=10.5,
            bold=True,
            color=C_SUB,
            align=PP_ALIGN.CENTER,
            valign=MSO_ANCHOR.MIDDLE,
        )


def add_feature_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    badge: str,
    title: str,
    body: str,
    accent: RGBColor = C_INDIGO,
    badge_bg: RGBColor = C_INDIGO_SOFT,
) -> None:
    add_rect(slide, left, top, width, height, C_WHITE, line_color=C_BORDER, line_pt=1.0, rounded=True)
    add_rect(slide, left, top + 0.16, 0.07, height - 0.32, accent, rounded=False)
    add_pill(slide, left + 0.20, top + 0.16, min(1.55, width - 0.4), 0.28, badge, badge_bg, accent, size=9.5)
    add_text(slide, left + 0.20, top + 0.50, width - 0.34, 0.36, title, size=14.5, bold=True, color=C_TEXT)
    add_text(slide, left + 0.20, top + 0.88, width - 0.34, height - 1.0, body, size=11.5, color=C_SUB, line_spacing=1.32)


def add_embedded_video(
    slide,
    mp4_path: Path,
    poster_path: Path,
    left: float,
    top: float,
    max_w: float,
    max_h: float,
) -> None:
    add_rect(slide, left, top, max_w, max_h, C_NAVY, line_color=C_INDIGO, line_pt=1.5, rounded=True)
    pad = 0.10
    avail_w = max_w - 2 * pad
    avail_h = max_h - 2 * pad - 0.34
    with Image.open(poster_path) as im:
        iw, ih = im.size
    ratio = min(avail_w / iw, avail_h / ih)
    w = iw * ratio
    h = ih * ratio
    x = left + (max_w - w) / 2
    y = top + pad + (avail_h - h) / 2
    slide.shapes.add_movie(
        str(mp4_path),
        Inches(x),
        Inches(y),
        Inches(w),
        Inches(h),
        poster_frame_image=str(poster_path),
        mime_type="video/mp4",
    )
    add_text(
        slide,
        left + 0.14,
        top + max_h - 0.34,
        max_w - 0.28,
        0.30,
        "▶ 放映模式下点击视频画面即可直接播放（已内嵌高清音视频，无需外部文件）",
        size=10,
        color=C_CYAN_LIGHT,
        align=PP_ALIGN.CENTER,
        valign=MSO_ANCHOR.MIDDLE,
    )


def build_presentation() -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1: 封面页（深色科技学术风）
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    set_bg(s1, C_NAVY)
    # 几何氛围装饰色块
    add_rect(s1, 0, 0, 13.333, 0.10, C_CYAN_LIGHT, rounded=False)
    add_rect(s1, 8.9, -0.6, 5.2, 5.2, C_NAVY_CARD, rounded=True)
    add_rect(s1, -0.8, 5.2, 4.2, 3.0, C_NAVY_CARD, rounded=True)

    add_pill(s1, 0.85, 1.15, 4.45, 0.40, "郑州大学卓越工程师学院 · 大模型与算法课题设计（项目三）", C_NAVY_CARD, C_CYAN_LIGHT, size=11)
    add_text(s1, 0.85, 1.85, 11.5, 0.90, "EduAnim Studio", size=48, bold=True, color=C_WHITE)
    add_text(s1, 0.85, 2.75, 11.5, 0.72, "AI 教学动画与课程资源生成系统", size=32, bold=True, color=C_CYAN_LIGHT)
    add_text(
        s1,
        0.85,
        3.62,
        10.5,
        0.80,
        "面向课堂教学、微课制作与虚拟仿真实验的「知识理解 — 内容策划 — 视觉表达 — 资源合成 — 教学复用」\n智能化一站式创作工作台",
        size=15.5,
        color=C_LIGHT_TEXT,
        line_spacing=1.4,
    )

    # 5 阶段胶囊展示条
    phases = ["01 知识理解", "02 内容策划", "03 视觉表达", "04 资源合成", "05 教学复用"]
    for i, label in enumerate(phases):
        add_pill(s1, 0.85 + i * 2.35, 4.95, 2.12, 0.44, label, C_NAVY_CARD, C_WHITE, size=12)

    add_rect(s1, 0.85, 5.95, 11.6, 0.02, C_INDIGO, rounded=False)
    add_text(s1, 0.85, 6.18, 7.5, 0.45, "技术栈：DeepSeek LLM · LLM2Manim 范式 · Manim CE · Remotion · FastAPI · Edge-TTS", size=12, color=C_LIGHT_TEXT)
    add_text(s1, 8.8, 6.18, 3.65, 0.45, "项目汇报 · 2026 年 12 月", size=12.5, bold=True, color=C_AMBER, align=PP_ALIGN.RIGHT)

    # =========================================================================
    # SLIDE 2: 第一部分（上）—— 工作台定位：它是什么、用来干什么？
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    add_header(s2, "01 · 系统定位与价值", "EduAnim Studio 是什么？解决什么教学痛点？", "将抽象知识、算法推演与实验过程一键转化为“看得懂、改得了、可复用”的教学动画与全套课程资源", 2)

    # 左侧：3 大现实痛点
    add_text(s2, 0.55, 1.60, 5.6, 0.38, "传统可视化教学资源建设的三大痛点", size=16, bold=True, color=C_ROSE)
    pains = [
        ("制作门槛极高", "制作 3Blue1Brown 风格的数学/算法/实验演示动画需要同时掌握编程、动画脚本、配音与剪辑，单节微课耗时数天。"),
        ("通用 AI 不可控", "纯文生视频模型（Sora/可灵等）难以准确绘制公式推导与严谨实验逻辑，且生成后无法修改单句台词或局部画面。"),
        ("课程资源割裂", "动画视频、知识点卡片、随堂习题与教学课件往往分开制作，教师备课重复劳动大、难以在课堂灵活复用。"),
    ]
    for idx, (pt, pb) in enumerate(pains):
        y = 2.08 + idx * 1.58
        add_feature_card(s2, 0.55, y, 5.75, 1.40, f"痛点 0{idx+1}", pt, pb, accent=C_ROSE, badge_bg=RGBColor(0xFF, 0xE4, 0xE6))

    # 右侧：我们的工作台定位与 5 阶段闭环
    add_rect(s2, 6.62, 1.60, 6.15, 5.20, C_WHITE, line_color=C_INDIGO, line_pt=1.4, rounded=True)
    add_pill(s2, 6.88, 1.82, 2.30, 0.32, "我们的解决方案", C_INDIGO, C_WHITE, size=10.5)
    add_text(s2, 6.88, 2.24, 5.65, 0.42, "一站式 AI 教学动画与课程资源创作工作台", size=17, bold=True, color=C_TEXT)
    add_text(
        s2,
        6.88,
        2.70,
        5.65,
        0.58,
        "以大模型为核心策划引擎、程序化代码动画为视觉底座，构建面向教师人机协同（HITL）的全链路生成流水线：",
        size=11.5,
        color=C_SUB,
    )
    loops = [
        ("① 知识理解", "语义解析知识点/实验任务，自动拆解前置知识、重难点与教学目标", C_INDIGO),
        ("② 内容策划", "构建全局符号账本（Symbol Ledger）与 4~6 幕结构化分镜脚本", C_CYAN),
        ("③ 视觉表达", "Edge-TTS 并行配音 + Manim 矢量动画生成与 3 轮报错自修复", C_AMBER),
        ("④ 资源合成", "Remotion 实时合成预览，支持改字幕/台词/代码并局部重渲染", C_GREEN),
        ("⑤ 教学复用", "一键输出 MP4 成片、交互 HTML 课件、知识卡片、随堂习题与脚本", C_INDIGO),
    ]
    for i, (lt, lb, col) in enumerate(loops):
        y = 3.38 + i * 0.65
        add_rect(s2, 6.88, y, 5.65, 0.54, C_BG_LIGHT, line_color=C_BORDER, line_pt=0.8, rounded=True)
        add_text(s2, 7.02, y + 0.11, 1.38, 0.32, lt, size=11.5, bold=True, color=col)
        add_text(s2, 8.38, y + 0.11, 4.05, 0.34, lb, size=10.8, color=C_TEXT)

    # =========================================================================
    # SLIDE 3: 第一部分（下）—— 初始前端页面实景展示
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    add_header(s3, "01 · 初始页面展示", "工作台初始创作首页：全学科、多场景一键直达", "极简高质感 Web 创作中心，支持 K12 全科与高校工/理/文/医/经管各专业知识点及实验任务创作", 3)

    add_framed_image(s3, ASSETS / "01_home.png", 0.55, 1.58, 8.25, 5.30, "EduAnim Studio 初始创作首页实景截图（含引擎状态、灵感快填、学段联动与小智助手）")

    add_feature_card(
        s3,
        9.05,
        1.58,
        3.73,
        1.64,
        "亮点 01",
        "教学对象 → 学科动态联动",
        "先选学段（小学/初中/高中/本科/研博/职教），自动联动 K12 九科或大学工、理、文、医、经管大类分组，并支持自定义学科。",
        accent=C_INDIGO,
        badge_bg=C_INDIGO_SOFT,
    )
    add_feature_card(
        s3,
        9.05,
        3.40,
        3.73,
        1.64,
        "亮点 02",
        "四大教学场景 + 灵感快填",
        "内置微课讲解、课堂导入、实验演示、复习巩固 4 种可视化场景卡片，一键填入热门示例即可触发全链路生成。",
        accent=C_CYAN,
        badge_bg=C_CYAN_SOFT,
    )
    add_feature_card(
        s3,
        9.05,
        5.22,
        3.73,
        1.66,
        "亮点 03",
        "精品课程秒开 + 在线状态",
        "顶部实时显示 AI 引擎连通状态；下方陈列预渲染精品示范课程（梯度下降、快速排序），课堂演示即点即播。",
        accent=C_GREEN,
        badge_bg=C_GREEN_SOFT,
    )

    # =========================================================================
    # SLIDE 4: 第二部分 —— 核心技术栈与系统架构
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    add_header(s4, "02 · 核心技术架构", "核心技术选型：云端大模型推理 + 本地双引擎精准渲染", "深度吸收论文 LLM2Manim 核心思想，采用无需本地高端显卡的轻量化混合架构", 4)

    # 三层架构卡片（上排 3 列）
    layers = [
        (
            "☁️ 云端智能推理层",
            C_INDIGO,
            C_INDIGO_SOFT,
            "• DeepSeek 大模型（OpenAI 兼容 JSON 模式）\n  负责知识点拆解、符号账本构建、分镜规划、\n  Manim 源码编写与报错自修复，以及小智对话。\n• Edge-TTS 云端语音引擎\n  并行合成自然中文配音 + 句级精确时间戳；\n  断网自动降级本地 Windows 语音兜底。",
        ),
        (
            "⚙️ 本地调度与渲染引擎层",
            C_CYAN,
            C_CYAN_SOFT,
            "• FastAPI 统一异步后端（8+1 标准 REST API）\n  任务状态机、实时 ETA 估算、单分镜局部重渲染。\n• Manim CE 0.19（Cairo 纯 CPU 渲染）\n  免 GPU / 免 LaTeX；AST 安全校验 + 3 轮报错自\n  修复 + 失败自动降级概念卡，确保 100% 不崩溃。\n• FFmpeg 音画校准与合片\n  setpts 自动变速同步 + SRT 字幕烧录成片。",
        ),
        (
            "🖥️ 前端交互与实时合成层",
            C_GREEN,
            C_GREEN_SOFT,
            "• React 18 + TypeScript + Vite\n  现代化双栏审阅工作台与学段联动表单。\n• Remotion 4 (@remotion/player)\n  内置 4 套教学模板（封面/Manim+字幕/概念卡/\n  总结卡），浏览器端实时合片、倍速播放与预览。\n• KaTeX + Markdown + 离线 HTML 导出\n  精准渲染公式，导出单文件可交互随堂课件。",
        ),
    ]
    for i, (lt, col, bg, desc) in enumerate(layers):
        x = 0.55 + i * 4.16
        add_rect(s4, x, 1.62, 3.92, 3.55, C_WHITE, line_color=C_BORDER, line_pt=1.2, rounded=True)
        add_rect(s4, x, 1.62, 3.92, 0.52, col, rounded=True)
        add_text(s4, x + 0.16, 1.71, 3.60, 0.36, lt, size=14.5, bold=True, color=C_WHITE)
        add_text(s4, x + 0.18, 2.28, 3.56, 2.75, desc, size=11.0, color=C_TEXT, line_spacing=1.35)

    # 底部：LLM2Manim 论文三大机制落地横幅
    add_rect(s4, 0.55, 5.38, 12.23, 1.50, C_NAVY, line_color=C_INDIGO, line_pt=1.2, rounded=True)
    add_pill(s4, 0.78, 5.56, 3.15, 0.30, "理论支撑 · LLM2Manim (arXiv:2604.05266)", C_INDIGO, C_WHITE, size=10)
    add_text(s4, 4.10, 5.56, 8.4, 0.32, "将教育心理学与代码自修复工程化落地到每一幕教学动画中", size=12.5, bold=True, color=C_CYAN_LIGHT)

    pillars = [
        ("教学法对齐（Pedagogy-Aware）", "落实分段(Segmentation)、提示(Signaling)、双编码(Dual Coding) 原则"),
        ("全局符号账本（Symbol Ledger）", "强约束跨分镜数学符号、配色与视觉角色完全一致，降低认知负荷"),
        ("细粒度错误隔离（Error Isolation）", "分镜级独立生成与 3 轮报错自修复，局部重渲染无需整片重跑"),
    ]
    for i, (pt, pb) in enumerate(pillars):
        x = 0.78 + i * 3.98
        add_rect(s4, x, 5.98, 3.80, 0.74, C_NAVY_CARD, rounded=True)
        add_text(s4, x + 0.14, 6.03, 3.54, 0.28, pt, size=11, bold=True, color=C_AMBER)
        add_text(s4, x + 0.14, 6.32, 3.54, 0.36, pb, size=9.8, color=C_LIGHT_TEXT, line_spacing=1.2)

    # =========================================================================
    # SLIDE 5: 模块一 —— AI 教研小助手“小智”与一键提示词回填
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    add_header(s5, "03 · 功能分块介绍（一）", "AI 教研小助手“小智”：对话构思提示词，一键回填表单", "不知道怎么写知识点描述？和右下角萌态小机器人聊两句，自动产出结构化课程方案并一键导入", 5)

    # 左上主图（小智对话与推荐方案卡片）
    add_framed_image(s5, USER_MEDIA / "879ace0d00e9ff51db4e521b3e89c296.png", 0.55, 1.58, 7.65, 3.50, "实景演示：小智助手根据教学需求优化动画提示词，并输出「一键填入创作表单」卡片")
    # 左下辅图（回填成功 + 精品课）
    add_framed_image(s5, USER_MEDIA / "a5d8b86860fccb8c918f86deaa56ccc4.png", 0.55, 5.18, 7.65, 1.72, "点击回填后自动同步教学对象、所属学科与教学场景，下方可直接秒开精品示范课程")

    # 右侧说明卡片
    add_feature_card(
        s5,
        8.45,
        1.58,
        4.33,
        1.64,
        "智能提示词优化",
        "把模糊想法变成动画友好表述",
        "教师只需说出大概想法（如“讲堆排序”），小智自动补充动态关键词（节点高亮、指针移动、区间收缩），显著提升 Manim 成片质量。",
        accent=C_INDIGO,
        badge_bg=C_INDIGO_SOFT,
    )
    add_feature_card(
        s5,
        8.45,
        3.40,
        4.33,
        1.64,
        "表单一键联动",
        "JSON 结构化输出，1 秒导入",
        "后端 /api/assistant/chat 同步返回自然语言建议与结构化配置，点击「一键填入创作表单」自动匹配学段、学科与教学场景。",
        accent=C_CYAN,
        badge_bg=C_CYAN_SOFT,
    )
    add_feature_card(
        s5,
        8.45,
        5.22,
        4.33,
        1.68,
        "拟人化伴学形象",
        "动态交互萌宠，零距离体验",
        "纯 SVG 矢量微动效（悬浮呼吸、眨眼、招手、悬停微笑），配合 3 条高频快捷提问，让教师与学生上手零门槛。",
        accent=C_AMBER,
        badge_bg=C_AMBER_SOFT,
    )

    # =========================================================================
    # SLIDE 6: 模块二 —— 智能流水线进度、并行提速与音画同步引擎
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    add_header(s6, "03 · 功能分块介绍（二）", "透明化生成流水线：并行加速、动态剩余时间与自修复闭环", "全流程状态可视化追踪，结合并发配音与 FFmpeg 自动时长校准，大幅缩短等待并保障音画同频", 6)

    add_framed_image(s6, USER_MEDIA / "012d5245c3431762c8deda061fe337ef.png", 0.55, 1.58, 7.55, 5.30, "实时生成进度页实拍：展示百分比进度、已用时间、预计剩余分钟条、5 阶段步骤与实时日志")

    cards6 = [
        ("⚡ 并行配音 4~5× 提速", "采用 asyncio.gather 并发合成全部分镜语音与时间戳，将 6 幕配音从 100s+ 压缩至 20s 级。", C_INDIGO, C_INDIGO_SOFT),
        ("⏳ 实时校准剩余时间", "前端每秒平滑倒计时，后端每完成 1 幕 Manim 渲染即按实测均值重新校准预计总耗时与剩余分钟数。", C_CYAN, C_CYAN_SOFT),
        ("🛡️ 自修复与 100% 兜底", "AST 安全校验拦截危险调用；渲染报错自动回传 DeepSeek 修复（最多 3 轮），失败优雅降级概念卡。", C_GREEN, C_GREEN_SOFT),
        ("🎯 音画字幕双层同步", "将句级字幕时间轴喂给模型编排分步 wait 停顿，渲染后自动用 FFmpeg setpts 校准视频速率对齐旁白。", C_AMBER, C_AMBER_SOFT),
    ]
    for i, (ct, cb, col, bg) in enumerate(cards6):
        y = 1.58 + i * 1.35
        add_rect(s6, 8.32, y, 4.46, 1.22, C_WHITE, line_color=C_BORDER, line_pt=1.0, rounded=True)
        add_rect(s6, 8.32, y + 0.14, 0.07, 0.94, col, rounded=False)
        add_text(s6, 8.52, y + 0.10, 4.14, 0.32, ct, size=13, bold=True, color=col)
        add_text(s6, 8.52, y + 0.44, 4.14, 0.72, cb, size=10.5, color=C_SUB, line_spacing=1.28)

    # =========================================================================
    # SLIDE 7: 实景视频展示（一）—— 微课讲解场景：《大顶堆构建与堆排序》
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    add_header(s7, "04 · 场景演示（一）· 微课讲解", "微课讲解实景视频：《大顶堆构建与堆排序的动态过程演示》", "大学本科生 · 数据结构与算法 · 由 AI 小智一键策划、DeepSeek + Manim 实时生成全套动画与语音", 7)

    add_embedded_video(s7, ASSETS / "video_teaching.mp4", ASSETS / "video_teaching_poster.png", 0.55, 1.58, 8.55, 5.30)

    add_feature_card(
        s7,
        9.32,
        1.58,
        3.46,
        1.64,
        "抽象数据结构具象化",
        "数组与二叉树双视图联动",
        "同步绘制数组索引 [0..4] 与完全二叉树节点，高亮父子节点比较与向下调整（sift-down）交换过程。",
        accent=C_INDIGO,
        badge_bg=C_INDIGO_SOFT,
    )
    add_feature_card(
        s7,
        9.32,
        3.40,
        3.46,
        1.64,
        "丝滑课堂播控体验",
        "多档倍速 + 分镜快切",
        "播放器支持 0.5× ~ 2.0× 音画字幕同频变速，以及上一幕/下一幕一键跳转，完美适配课堂讲解节奏。",
        accent=C_CYAN,
        badge_bg=C_CYAN_SOFT,
    )
    add_feature_card(
        s7,
        9.32,
        5.22,
        3.46,
        1.66,
        "全套资源同步产出",
        "6 幕 221 秒完整微课",
        "同步产出大顶堆定义知识卡片、随堂习题、符号账本与 Markdown 课件，一次生成即可直接上讲台。",
        accent=C_GREEN,
        badge_bg=C_GREEN_SOFT,
    )

    # =========================================================================
    # SLIDE 8: 实景视频展示（二）—— 实验演示场景：《火柴在纯氧中剧烈燃烧》
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    add_header(s8, "04 · 场景演示（二）· 实验演示", "实验演示实景视频：《火柴在纯氧中剧烈燃烧对比实验》", "初中生 · 化学 · 通过矢量实验装置与微观分子碰撞动画，直观呈现氧气浓度对燃烧剧烈程度的影响", 8)

    add_embedded_video(s8, ASSETS / "video_experiment.mp4", ASSETS / "video_experiment_poster.png", 0.55, 1.58, 8.55, 5.30)

    add_feature_card(
        s8,
        9.32,
        1.58,
        3.46,
        1.64,
        "虚拟仿真实验对照",
        "宏观现象 + 微观机理结合",
        "用几何容器、动态摇曳火焰、实时计时器与氧气分子密度直观对比空气（21%）与纯氧（100%）燃烧差异。",
        accent=C_AMBER,
        badge_bg=C_AMBER_SOFT,
    )
    add_feature_card(
        s8,
        9.32,
        3.40,
        3.46,
        1.64,
        "清爽短句同步字幕",
        "防遮挡自适应字号",
        "前后端双保险将长句按逗号/分号拆分为 ≤26 字短句，紧贴画面底部安全区，不遮挡实验装置主体。",
        accent=C_CYAN,
        badge_bg=C_CYAN_SOFT,
    )
    add_feature_card(
        s8,
        9.32,
        5.22,
        3.46,
        1.66,
        "教学安全与低成本",
        "突破实验室条件限制",
        "无耗材、无危险，支持理化生各学科抽象原理与高危实验过程的低成本可视化教学演示。",
        accent=C_GREEN,
        badge_bg=C_GREEN_SOFT,
    )

    # =========================================================================
    # SLIDE 9: 模块三 —— 教师人机协同审阅与二次编辑工作台（HITL）
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    add_header(s9, "05 · 人机协同工作台（HITL）", "教师人工审阅、全要素二次编辑与单分镜局部重渲染", "AI 负责 90% 的重体力生成，教师掌握 100% 的教学终审与精细修改权", 9)

    add_framed_image(s9, USER_MEDIA / "97acf2b8529b67d1d3345347bf49bb1d.png", 0.55, 1.58, 8.20, 5.30, "工作台全景截图：多 Tab 资源视图 + 右侧全要素分镜编辑器 + 底部逐幕审阅时间线")

    add_feature_card(
        s9,
        8.98,
        1.58,
        3.80,
        1.64,
        "全要素可编辑",
        "所见即所得实时预览",
        "右侧支持编辑标题、讲解词、画面描述、LaTeX 公式、同步字幕、主题配色（学术深色/科技蓝/浅色）与 Manim 源码。",
        accent=C_INDIGO,
        badge_bg=C_INDIGO_SOFT,
    )
    add_feature_card(
        s9,
        8.98,
        3.40,
        3.80,
        1.64,
        "细粒度局部重渲染",
        "三种刷新模式互不干扰",
        "支持「重做讲解配音 / 按现有代码渲染 / AI 重写代码并渲染」，仅更新当前单幕并带防缓存时间戳，秒级生效。",
        accent=C_CYAN,
        badge_bg=C_CYAN_SOFT,
    )
    add_feature_card(
        s9,
        8.98,
        5.22,
        3.80,
        1.66,
        "严谨教研审阅流",
        "逐幕确认 + 一键导出保护",
        "底部时间线支持按「全部/待审阅/已确认」筛选，修改内容自动退回待审状态；导出前智能提醒未确认分镜。",
        accent=C_GREEN,
        badge_bg=C_GREEN_SOFT,
    )

    # =========================================================================
    # SLIDE 10: 模块四 —— 多形态课程资源生成与教学复用（四宫格实景展示）
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    add_header(s10, "06 · 多形态课程资源复用", "一次生成，同步产出全套可复用的数字化教学资产", "除动画成片外，自动配套知识卡片、交互随堂练习、全局符号账本与离线交互 HTML 课件", 10)

    quads = [
        (0.55, 1.56, 6.00, 2.60, ASSETS / "04_knowledge_cards.png", "① 知识点卡片（核心定义 · KaTeX 公式 · 易错点提炼）"),
        (6.78, 1.56, 6.00, 2.60, ASSETS / "05_quizzes.png", "② 随堂交互习题（选择题/判断题 · 点击即时判分与解析）"),
        (0.55, 4.30, 6.00, 2.60, ASSETS / "06_symbol_ledger.png", "③ 全局符号账本 Symbol Ledger（跨分镜符号与色标统一）"),
        (6.78, 4.30, 6.00, 2.60, USER_MEDIA / "227ff307efb0679c2898147286e230da.png", "④ 分镜脚本 & 课件预览（支持导出 MP4 / 离线 HTML / MD / JSON）"),
    ]
    for x, y, w, h, img, cap in quads:
        add_framed_image(s10, img, x, y, w, h, cap)

    # =========================================================================
    # SLIDE 11: 工程评测指标、团队协作与未来展望
    # =========================================================================
    s11 = prs.slides.add_slide(blank)
    add_header(s11, "07 · 工程验证与展望", "系统质量评测、三人契约协作与后续演进方向", "以严格自动化测试和真实工程调优保障系统稳定性，满足课程实战与教学落地要求", 11)

    # 顶部 4 块 KPI 大字卡
    kpis = [
        ("22 / 22", "自动化测试全通过", "前端 16 项 + 引擎 6 项\n+ 8 接口全链路集成验证", C_INDIGO),
        ("4 ~ 5×", "配音并发提速", "asyncio.gather 并行合成\n6 幕配音 102s → ~20s 级", C_CYAN),
        ("±0.1 s", "音画时长精准对齐", "字幕时间轴引导停顿\n+ FFmpeg setpts 物理校准", C_GREEN),
        ("100%", "端到端链路可用率", "AST 安全校验 + 3 轮自修复\n+ 概念卡优雅降级兜底", C_AMBER),
    ]
    for i, (num, title, sub, col) in enumerate(kpis):
        x = 0.55 + i * 3.11
        add_rect(s11, x, 1.62, 2.90, 1.98, C_WHITE, line_color=C_BORDER, line_pt=1.1, rounded=True)
        add_rect(s11, x, 1.62, 2.90, 0.08, col, rounded=False)
        add_text(s11, x + 0.16, 1.80, 2.58, 0.62, num, size=32, bold=True, color=col, align=PP_ALIGN.CENTER)
        add_text(s11, x + 0.16, 2.46, 2.58, 0.34, title, size=13, bold=True, color=C_TEXT, align=PP_ALIGN.CENTER)
        add_text(s11, x + 0.16, 2.84, 2.58, 0.64, sub, size=10.5, color=C_SUB, align=PP_ALIGN.CENTER, line_spacing=1.28)

    # 下左：三人契约先行协作模式
    add_rect(s11, 0.55, 3.86, 5.95, 3.00, C_WHITE, line_color=C_BORDER, line_pt=1.1, rounded=True)
    add_pill(s11, 0.78, 4.06, 2.25, 0.30, "工程协作 · 契约先行", C_INDIGO_SOFT, C_INDIGO, size=10)
    add_text(s11, 0.78, 4.44, 5.50, 0.36, "三人并行开发、零冲突高质量整合", size=15, bold=True, color=C_TEXT)
    add_text(
        s11,
        0.78,
        4.86,
        5.50,
        1.85,
        "• 统一数据契约：全组严格对齐 contracts/project_schema.json 与 8 个 REST API；\n"
        "• 职责与分支隔离：\n"
        "   - 架构与整合：FastAPI 主控、前后端联调、防缓存刷新、体验优化与汇报；\n"
        "   - AI 与渲染引擎（feat/ai-manim-engine）：规划、TTS、Manim 自修复与合片；\n"
        "   - Web 工作台（feat/web-studio-ui）：React + Remotion 预览与教师审阅流。",
        size=11.0,
        color=C_SUB,
        line_spacing=1.35,
    )

    # 下右：后续演进展望
    add_rect(s11, 6.82, 3.86, 5.96, 3.00, C_WHITE, line_color=C_BORDER, line_pt=1.1, rounded=True)
    add_pill(s11, 7.05, 4.06, 2.25, 0.30, "未来演进 · 扩展规划", C_CYAN_SOFT, C_CYAN, size=10)
    add_text(s11, 7.05, 4.44, 5.50, 0.36, "迈向更强多模态与全课程智能化建课", size=15, bold=True, color=C_TEXT)
    add_text(
        s11,
        7.05,
        4.86,
        5.50,
        1.85,
        "• 多模态视觉路由扩展：在 Manim 精确原理动画基础上，接入可插拔文生图 / 文生视频\n"
        "  引擎，实现「数学推导精确可控 + 写实实验画面逼真」优势互补；\n"
        "• 视觉帧自动质检（VLM-Judge）：引入多模态大模型对渲染关键帧做自动美学与重叠检测；\n"
        "• 融合学科知识图谱：从单知识点微课升级为整门课程大纲的一键批量数字化建设。",
        size=11.0,
        color=C_SUB,
        line_spacing=1.35,
    )

    # =========================================================================
    # SLIDE 12: 结束页 —— 开源 GitHub 地址 & 致谢
    # =========================================================================
    s12 = prs.slides.add_slide(blank)
    set_bg(s12, C_NAVY)
    add_rect(s12, 0, 0, 13.333, 0.10, C_CYAN_LIGHT, rounded=False)
    add_rect(s12, -0.8, -0.8, 4.2, 4.2, C_NAVY_CARD, rounded=True)
    add_rect(s12, 9.8, 4.5, 4.4, 3.8, C_NAVY_CARD, rounded=True)

    add_pill(s12, 5.20, 1.05, 2.93, 0.38, "EduAnim Studio · 汇报完毕", C_NAVY_CARD, C_CYAN_LIGHT, size=11.5)
    add_text(s12, 1.0, 1.72, 11.33, 0.85, "感谢各位老师聆听 · 欢迎批评指正！", size=40, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)
    add_text(s12, 1.5, 2.62, 10.33, 0.50, "让每一份抽象知识，都看得见、听得懂、改得了、用得上", size=16.5, color=C_CYAN_LIGHT, align=PP_ALIGN.CENTER)

    # GitHub 仓库高亮大卡片
    add_rect(s12, 2.25, 3.52, 8.83, 1.88, C_NAVY_CARD, line_color=C_CYAN_LIGHT, line_pt=1.6, rounded=True)
    add_pill(s12, 5.42, 3.72, 2.50, 0.32, "GitHub 开源项目仓库", C_INDIGO, C_WHITE, size=10.5)
    add_text(
        s12,
        2.50,
        4.18,
        8.33,
        0.52,
        "https://github.com/sleepbear001/edu-anim-studio",
        size=22,
        bold=True,
        color=C_AMBER,
        align=PP_ALIGN.CENTER,
    )
    add_text(
        s12,
        2.50,
        4.78,
        8.33,
        0.42,
        "包含完整前后端源码 · 统一数据契约 · 22 项自动化测试 · 双音视频答辩预置案例 · 一键启动说明",
        size=11.5,
        color=C_LIGHT_TEXT,
        align=PP_ALIGN.CENTER,
    )

    add_text(s12, 1.0, 6.15, 11.33, 0.45, "Q & A   |   欢迎各位老师与同学交流探讨", size=16, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)

    OUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PPTX))
    print(f"SAVED PPTX: {OUT_PPTX} ({OUT_PPTX.stat().st_size / 1024 / 1024:.2f} MB)")


if __name__ == "__main__":
    build_presentation()
