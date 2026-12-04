"""Озвучивает сказку тёплым голосом через Gemini TTS и делает mp3."""

from __future__ import annotations

import asyncio
import base64
import os
import tempfile

from google import genai

TTS_MODEL = os.getenv("TTS_MODEL", "gemini-3.8-flash-tts")
VOICE = os.getenv("TTS_VOICE", "Sulafat")  # мягкий тёплый голос

STYLE = {
    "ru": "тёплый, ласковый, неторопливый голос мамы, которая читает сказку на ночь",
    "en": "warm, gentle, unhurried voice of a parent reading a bedtime story",
}


async def _wav_to_mp3(wav: bytes) -> bytes:
    with tempfile.TemporaryDirectory() as tmp:
        src = os.path.join(tmp, "in.wav")
        dst = os.path.join(tmp, "out.mp3")
        with open(src, "wb") as f:
            f.write(wav)
        proc = await asyncio.create_subprocess_exec(
            "ffmpeg", "-y", "-loglevel", "error", "-i", src, "-codec:a", "libmp3lame", "-b:a", "64k", dst
        )
        if await proc.wait() != 0:
            raise RuntimeError("ffmpeg не смог сделать mp3")
        with open(dst, "rb") as f:
            return f.read()


async def narrate(text: str, lang: str = "ru", client: genai.Client | None = None) -> bytes:
    client = client or genai.Client()
    interaction = await client.aio.interactions.create(
        model=TTS_MODEL,
        input=[
            {
                "type": "user_input",
                "content": [
                    {
                        "type": "text",
                        "text": text,
                        "annotations": [{"type": "speech_metadata", "style": STYLE.get(lang, STYLE["en"])}],
                    }
                ],
            }
        ],
        response_format={"type": "audio"},
        generation_config={"speech_config": [{"voice": VOICE}]},
    )
    wav = base64.b64decode(interaction.output_audio.data)
    return await _wav_to_mp3(wav)
