import asyncio
import logging
import os
import re
import subprocess
from pathlib import Path
from uuid import uuid4

import edge_tts
import imageio_ffmpeg
from mutagen.mp3 import MP3

LOG = logging.getLogger(__name__)


def _windows_voice(text, path, rate):
    """Use installed Chinese desktop speech when the network is unavailable."""
    script = """
    $ErrorActionPreference='Stop'
    Add-Type -AssemblyName System.Speech
    $s=New-Object System.Speech.Synthesis.SpeechSynthesizer
    $s.SelectVoiceByHints('NotSet','NotSet',0,[cultureinfo]'zh-CN')
    $s.Rate=[int]$env:SPEECH_RATE
    $s.SetOutputToWaveFile($env:SPEECH_FILE)
    $s.Speak($env:SPEECH_TEXT)
    $s.Dispose()
    """
    wav = path.with_suffix(".wav")
    speed = max(-10, min(10, round(int(rate.rstrip("%")) / 10)))
    try:
        subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", script],
                       env=dict(os.environ, SPEECH_TEXT=text, SPEECH_FILE=str(wav.resolve()),
                                SPEECH_RATE=str(speed)), check=True, timeout=40, capture_output=True)
        subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-loglevel", "error", "-i", str(wav),
                        "-y", str(path)], check=True, timeout=30)
    finally:
        wav.unlink(missing_ok=True)


async def _edge(text, path, voice, rate):
    cues = []
    stream = edge_tts.Communicate(text, voice, rate=rate, boundary="SentenceBoundary")
    with path.open("wb") as file:
        async for part in stream.stream():
            if part["type"] == "audio":
                file.write(part["data"])
            elif part["type"] == "SentenceBoundary":
                cues.append(dict(start_sec=part["offset"] / 1e7,
                                 end_sec=(part["offset"] + part["duration"]) / 1e7,
                                 text=part["text"]))
    return cues


def _split_long_cues(cues: list[dict], max_chars: int = 26) -> list[dict]:
    """将过长的单句字幕按分号/逗号等标点拆为短句并按字数比例分配时间，防止底部字幕堆叠遮挡。"""
    result: list[dict] = []
    for cue in cues:
        text = cue["text"].strip()
        start, end = float(cue["start_sec"]), float(cue["end_sec"])
        if not text or start >= end:
            continue
        if len(text) <= max_chars:
            result.append(dict(start_sec=round(start, 3), end_sec=round(end, 3), text=text))
            continue
        raw = re.findall(r"[^；;。！？!?，,、]+[；;。！？!?，,、]*", text) or [text]
        parts: list[str] = []
        for seg in raw:
            if parts and len(parts[-1]) + len(seg) <= max_chars:
                parts[-1] += seg
            elif len(seg) <= max_chars:
                parts.append(seg)
            else:
                for i in range(0, len(seg), max_chars):
                    parts.append(seg[i : i + max_chars])
        total_len = sum(len(p) for p in parts) or 1
        cur = start
        for p in parts:
            nxt = cur + (end - start) * (len(p) / total_len)
            result.append(dict(start_sec=round(cur, 3), end_sec=round(nxt, 3), text=p.strip()))
            cur = nxt
    return result


async def synthesize_scene_audio(text: str, output_mp3_path: str, voice: str = "zh-CN-YunxiNeural",
                                 rate: str = "+0%") -> dict:
    out = Path(output_mp3_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(uuid4().hex + ".mp3")
    try:
        if not text.strip():
            raise ValueError("空白讲稿")
        if os.getenv("ENGINE_LOCAL_TTS") == "1":
            cues = []
            await asyncio.to_thread(_windows_voice, text, tmp, rate)
        else:
            try:
                cues = await asyncio.wait_for(_edge(text, tmp, voice, rate), 25)
                MP3(tmp)
            except Exception as exc:
                if os.name != "nt":
                    raise
                LOG.warning("Edge-TTS %s，改用本机中文语音", type(exc).__name__)
                await asyncio.to_thread(_windows_voice, text, tmp, rate)
                cues = []
        duration = round(MP3(tmp).info.length, 3)
        if not cues:
            # Offline speech lacks boundary events. Estimate using sentence length.
            for match in re.finditer(r"[^。！？!?，,；;]+[。！？!?，,；;]*", text):
                cues.append(dict(start_sec=duration * match.start() / len(text),
                                 end_sec=duration * match.end() / len(text), text=match.group()))
        for left, right in zip(cues, cues[1:]):
            left["end_sec"] = min(left["end_sec"], right["start_sec"])
        for cue in cues:
            cue["end_sec"] = min(duration, cue["end_sec"])
        tmp.replace(out)
        cues = _split_long_cues([c for c in cues if c["start_sec"] < c["end_sec"]])
        return dict(status="ready", audio_url=out.as_posix(), duration_sec=duration,
                    subtitles=[c for c in cues if c["start_sec"] < c["end_sec"]])
    except Exception:
        LOG.exception("无法合成分镜音频")
        return dict(status="failed", audio_url=None, duration_sec=0., subtitles=[])
    finally:
        tmp.unlink(missing_ok=True)
