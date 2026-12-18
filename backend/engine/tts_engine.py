"""【队友 1 模块 2】Edge-TTS 语音合成、真实时长读取与句级字幕时间戳提取。

TODO (队友 1):
1. 调用 edge_tts.Communicate(text, voice=voice, rate=rate) 生成 output_mp3_path；
2. 利用 edge-tts 的 WordBoundary/SentenceBoundary 事件或 mutagen.mp3 读取精确音频时长；
3. 按标点切分句子并生成对齐的 subtitles 列表，返回给 pipeline_service 驱动动画时长。
"""

from __future__ import annotations

import re
from typing import Any


async def synthesize_scene_audio(
    text: str,
    output_mp3_path: str,
    voice: str = "zh-CN-YunxiNeural",
    rate: str = "+0%",
) -> dict[str, Any]:
    """当前为联调占位实现：按中文语速（约 4.2 字/秒）自动估算时长并切分同步字幕。"""
    _ = (output_mp3_path, voice, rate)
    sentences = [s.strip() for s in re.split(r"(?<=[。！？；?!])", text) if s.strip()]
    if not sentences:
        sentences = [text.strip() or "（空讲解词）"]

    subtitles: list[dict[str, Any]] = []
    cursor = 0.0
    for seg in sentences:
        seg_dur = max(1.8, round(len(seg) / 4.2, 2))
        subtitles.append(
            {
                "start_sec": round(cursor, 2),
                "end_sec": round(cursor + seg_dur, 2),
                "text": seg,
            }
        )
        cursor += seg_dur

    return {
        "status": "ready",
        "audio_url": None,
        "duration_sec": round(cursor, 2),
        "subtitles": subtitles,
    }
