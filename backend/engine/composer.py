"""【队友 1 模块 4】多形态教学资源导出器（成片 MP4 + 单文件离线交互 HTML 课件）。

说明：
- export_courseware_html 已由负责人提供完整可用的精美离线交互 HTML 课件实现（支持随堂习题自动判分与解析展开）！
- TODO (队友 1): 补全 export_full_mp4，用 FFmpeg 或 Remotion CLI 合成完整带配音和字幕的 .mp4 成片。
"""

from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any


def export_full_mp4(project_data: dict[str, Any], project_dir: str, output_mp4_path: str) -> str:
    """TODO (队友 1): 将分镜视频、音频与字幕合成为完整 MP4 成片。"""
    _ = (project_data, project_dir, output_mp4_path)
    raise NotImplementedError(
        "MP4 合成引擎尚未接入（待队友 1 完成 backend/engine/composer.py 中的 export_full_mp4）。"
        "当前可先导出 courseware_html / storyboard_md / json，或在前端 Remotion Player 中实时预览。"
    )


def export_courseware_html(project_data: dict[str, Any], output_html_path: str) -> str:
    """生成开箱即用的离线交互式 HTML 课件（含教学目标、符号账本、知识卡片、可交互随堂习题与分镜脚本）。"""
    esc = html.escape
    ka = project_data.get("knowledge_analysis", {})
    symbols = project_data.get("symbol_ledger", [])
    cards = project_data.get("resources", {}).get("knowledge_cards", [])
    quizzes = project_data.get("resources", {}).get("quizzes", [])
    scenes = project_data.get("scenes", [])

    objectives_html = "".join(f"<li>{esc(o)}</li>" for o in ka.get("learning_objectives", []))
    symbols_html = "".join(
        f"""<tr>
            <td><span class="swatch" style="background:{esc(s['color_hex'])}"></span><code>{esc(s['latex'])}</code></td>
            <td>{esc(s['name'])}</td>
            <td>{esc(s['meaning'])}</td>
            <td>{esc(s.get('visual_role', ''))}</td>
        </tr>"""
        for s in symbols
    )
    cards_html = "".join(
        f"""<div class="card">
            <span class="badge">{esc(c.get('tag', '知识点'))}</span>
            <h3>{esc(c['title'])}</h3>
            {f'<div class="formula"><code>{esc(c["formula_latex"])}</code></div>' if c.get("formula_latex") else ''}
            <p>{esc(c['content'])}</p>
            <div class="takeaway">💡 {esc(c.get('key_takeaway', ''))}</div>
        </div>"""
        for c in cards
    )
    scenes_html = "".join(
        f"""<div class="scene">
            <div class="scene-head">
                <strong>#{s['index'] + 1} {esc(s['title'])}</strong>
                <span class="meta">{esc(s['scene_type'])} · {s['duration_sec']}s</span>
            </div>
            <p><b>讲解词：</b>{esc(s['narration'])}</p>
            <p class="muted"><b>画面设计：</b>{esc(s['visual_description'])}</p>
        </div>"""
        for s in scenes
    )
    quizzes_json = json.dumps(quizzes, ensure_ascii=False)

    doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{esc(project_data['topic'])} - AI 交互教学课件</title>
<style>
  :root {{ --bg:#0f172a; --card:#1e293b; --border:#334155; --text:#e2e8f0; --muted:#94a3b8; --accent:#38bdf8; --ok:#10b981; --err:#f43f5e; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; font-family:system-ui,-apple-system,"Microsoft YaHei",sans-serif; background:var(--bg); color:var(--text); line-height:1.65; }}
  .wrap {{ max-width:980px; margin:0 auto; padding:36px 20px 80px; }}
  header {{ border-bottom:1px solid var(--border); padding-bottom:20px; margin-bottom:28px; }}
  h1 {{ margin:0 0 8px; font-size:28px; color:#fff; }}
  h2 {{ margin:32px 0 14px; font-size:20px; color:var(--accent); border-left:4px solid var(--accent); padding-left:10px; }}
  .chips span {{ display:inline-block; background:#1e293b; border:1px solid var(--border); padding:3px 10px; border-radius:999px; font-size:13px; margin-right:8px; color:var(--muted); }}
  table {{ width:100%; border-collapse:collapse; background:var(--card); border-radius:10px; overflow:hidden; }}
  th, td {{ padding:10px 14px; border-bottom:1px solid var(--border); text-align:left; font-size:14px; }}
  th {{ background:#0b1220; color:var(--accent); }}
  .swatch {{ display:inline-block; width:10px; height:10px; border-radius:50%; margin-right:8px; vertical-align:middle; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(270px,1fr)); gap:16px; }}
  .card, .scene, .quiz {{ background:var(--card); border:1px solid var(--border); border-radius:12px; padding:16px; }}
  .badge {{ display:inline-block; font-size:12px; padding:2px 8px; border-radius:6px; background:rgba(56,189,248,.16); color:var(--accent); }}
  .formula {{ background:#0b1220; padding:8px 12px; border-radius:8px; margin:8px 0; font-family:monospace; color:#fbbf24; }}
  .takeaway {{ font-size:13px; color:#a7f3d0; margin-top:8px; }}
  .scene {{ margin-bottom:12px; }}
  .scene-head {{ display:flex; justify-content:space-between; margin-bottom:6px; }}
  .meta, .muted {{ color:var(--muted); font-size:13px; }}
  .quiz {{ margin-bottom:14px; }}
  .opt {{ display:block; width:100%; text-align:left; margin:6px 0; padding:9px 12px; border-radius:8px; border:1px solid var(--border); background:#0f172a; color:var(--text); cursor:pointer; }}
  .opt:hover {{ border-color:var(--accent); }}
  .opt.correct {{ border-color:var(--ok); background:rgba(16,185,129,.15); }}
  .opt.wrong {{ border-color:var(--err); background:rgba(244,63,94,.15); }}
  .exp {{ display:none; margin-top:8px; padding:10px; border-radius:8px; background:#0b1220; font-size:14px; }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>{esc(project_data['topic'])}</h1>
    <div class="chips">
      <span>学科：{esc(project_data.get('subject', ''))}</span>
      <span>受众：{esc(project_data.get('target_audience', ''))}</span>
      <span>场景：{esc(project_data.get('teaching_scenario', ''))}</span>
      <span>由 EduAnim Studio 生成</span>
    </div>
    <p>{esc(ka.get('summary', ''))}</p>
    <ul>{objectives_html}</ul>
  </header>

  <h2>一、全局符号账本（Symbol Ledger）</h2>
  <table>
    <thead><tr><th>符号</th><th>名称</th><th>含义</th><th>视觉规范</th></tr></thead>
    <tbody>{symbols_html}</tbody>
  </table>

  <h2>二、核心知识点卡片</h2>
  <div class="grid">{cards_html}</div>

  <h2>三、随堂交互习题（点击选项即时判分）</h2>
  <div id="quiz-box"></div>

  <h2>四、教学分镜脚本总览</h2>
  {scenes_html}
</div>
<script>
const quizzes = {quizzes_json};
const box = document.getElementById('quiz-box');
quizzes.forEach((q, idx) => {{
  const el = document.createElement('div');
  el.className = 'quiz';
  el.innerHTML = `<div><span class="badge">${{q.difficulty}}</span> <b>Q${{idx+1}}.</b> ${{q.question}}</div>`;
  const exp = document.createElement('div');
  exp.className = 'exp';
  exp.innerHTML = `<b>正确答案：${{q.answer}}</b><br/>解析：${{q.explanation}}`;
  (q.options || []).forEach(opt => {{
    const btn = document.createElement('button');
    btn.className = 'opt';
    btn.textContent = opt;
    btn.onclick = () => {{
      const chosen = opt.trim().startsWith(q.answer) || opt.trim() === q.answer;
      btn.classList.add(chosen ? 'correct' : 'wrong');
      exp.style.display = 'block';
    }};
    el.appendChild(btn);
  }});
  el.appendChild(exp);
  box.appendChild(el);
}});
</script>
</body>
</html>
"""
    out = Path(output_html_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc, encoding="utf-8")
    return str(out)
