"""FFmpeg composition with local assets, card fallback and timed captions."""
import os
import subprocess
import textwrap
from pathlib import Path
from urllib.parse import urlparse, unquote

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

from .workdir import scratch


def _asset(root, url):
    if not url:
        return None
    path = unquote(urlparse(url).path) if url.startswith("/static/") else url
    if path.startswith("/static/"):
        path = "/".join(path.split("/")[-2:])
    file = (root / path).resolve()
    return file if file.is_relative_to(root) and file.is_file() else None


def _card(file, scene, cfg, total):
    bg, fg = {"light_clean": ("#F2F7FC", "#112442"), "tech_blue": ("#072453", "#F8FCFF")}.get(
        cfg["theme"], ("#0B172C", "#F8FCFF"))
    img = Image.new("RGB", (1600, 900), bg)
    draw = ImageDraw.Draw(img)
    font = os.getenv("ENGINE_FONT", "msyh.ttc" if os.name == "nt" else
                     "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
    color = cfg.get("primary_color", "#38BDF8")
    index = scene["index"] + 1
    draw.rounded_rectangle((110, 82, 124, 132), 6, color)
    draw.text((150, 87), f"EDUANIM    /    {index:02}    OF    {total:02}", fg, ImageFont.truetype(font, 30))
    title = scene["title"]
    size = min(66, 1360 // max(len(title), 1))
    draw.text((110, 188), title, fg, ImageFont.truetype(font, max(20, size)))
    props = scene["visual"].get("template_props", {})
    lines = props.get("bullet_points") or textwrap.wrap(props.get("subtitle") or scene["narration"], 30)
    for i, line in enumerate(lines[:4]):
        y = 345 + i * 92
        draw.ellipse((118, y + 18, 135, y + 35), cfg.get("accent_color", "#F59E0B"))
        draw.text((170, y), line, fg, ImageFont.truetype(font, max(16, min(38, 1300 // max(1, len(line))))))
    draw.rectangle((110, 745, 1490, 750), "#344666")
    draw.rectangle((110, 745, 110 + 1380 * index / total, 750), color)
    img.save(file)


def _stamp(seconds):
    m, ms = divmod(round(seconds * 1000), 1000)
    minutes, s = divmod(m, 60)
    h, minutes = divmod(minutes, 60)
    return f"{h:02}:{minutes:02}:{s:02},{ms:03}"


def _captions(cues):
    result = []
    for cue in cues:
        start, end = cue["start_sec"], cue["end_sec"]
        lines = textwrap.wrap(cue["text"].replace("<", "＜").replace("{", "｛"), 24, break_on_hyphens=False)
        for i, line in enumerate(lines):
            step = (end - start) / len(lines)
            result.append(f"{len(result)+1}\n{_stamp(start+i*step)} --> {_stamp(start+(i+1)*step)}\n{line}\n")
    return "\n".join(result)


def export_full_mp4(project_data: dict, project_dir: str, output_mp4_path: str) -> str:
    root = Path(project_dir).resolve()
    out = Path(output_mp4_path).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    cfg = project_data["global_config"]
    w, h, fps = cfg["width"], cfg["height"], cfg["fps"]
    scenes = project_data["scenes"]
    with scratch(out.parent) as work:
        def run(*args):
            subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-nostdin", "-loglevel", "error", "-y", *args],
                           cwd=work, check=True, timeout=600)

        parts = []
        for i, scene in enumerate(scenes):
            audio, visual = scene["audio"], scene["visual"]
            video = _asset(root, visual.get("video_url")) if visual["render_status"] == "ready" else None
            mp3 = _asset(root, audio.get("audio_url")) if audio["status"] == "ready" else None
            seconds = str(max(scene["duration_sec"], audio["duration_sec"]))
            if video:
                inputs = ["-i", str(video)]
            else:
                _card(work / "card.png", scene, cfg, len(scenes))
                inputs = ["-loop", "1", "-framerate", str(fps), "-i", "card.png"]
            inputs += ["-i", str(mp3)] if mp3 else ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
            vf = (f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,"
                  f"setsar=1,fps={fps},tpad=stop_mode=clone:stop_duration={seconds}")
            captions = _captions(audio["subtitles"])
            if cfg.get("show_subtitles", True) and captions:
                (work / "subs.srt").write_text(captions, "utf8")
                font = "Microsoft YaHei" if os.name == "nt" else "Noto Sans CJK SC"
                vf += f",subtitles=subs.srt:force_style='FontName={font},FontSize=17,Outline=1,MarginV=10'"
            run(*inputs, "-map", "0:v", "-map", "1:a", "-vf", vf, "-af", "apad", "-t", seconds,
                "-c:v", "libx264", "-threads", "4", "-preset", "veryfast", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-ar", "48000", "-ac", "2", f"{i}.mp4")
            parts.append(f"file '{i}.mp4'")
        (work / "list.txt").write_text("\n".join(parts), "ascii")
        run("-f", "concat", "-i", "list.txt", "-c", "copy", "-movflags", "+faststart", "final.mp4")
        (work / "final.mp4").replace(out)
    return output_mp4_path
