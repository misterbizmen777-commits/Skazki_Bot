"""Рисует иллюстрации к сказке через Gemini (Nano Banana 2).

Чтобы ребёнок выглядел одинаково на всех картинках, сначала рисуем первую
страницу, а потом передаём её как образец для остальных.
"""

from __future__ import annotations

import asyncio
import os

from google import genai
from google.genai import types

from .story import Story

IMAGE_MODEL = os.getenv("IMAGE_MODEL", "gemini-3.1-flash-image")

HOUSE_STYLE = (
    "Warm, soft children's book illustration, gentle watercolor and gouache textures, "
    "rounded friendly shapes, cozy pastel colors, soft evening light, expressive cute faces, "
    "no text, no letters, no watermark."
)


def _prompt(story: Story, scene: str, with_reference: bool) -> str:
    keep = (
        "Use the attached picture as the character reference: draw exactly the same child "
        "(same face, hair, clothes, proportions) and the same art style. "
        if with_reference
        else ""
    )
    return (
        f"{keep}Illustration for a children's fairy tale.\n"
        f"Main character: {story.hero_look}\n"
        f"Scene: {scene}\n"
        f"Style: {HOUSE_STYLE}"
    )


async def _draw(client: genai.Client, prompt: str, reference: bytes | None) -> bytes:
    contents: list = [prompt]
    if reference:
        contents.append(types.Part.from_bytes(data=reference, mime_type="image/png"))
    response = await client.aio.models.generate_content(
        model=IMAGE_MODEL,
        contents=contents,
        config=types.GenerateContentConfig(
            response_modalities=["IMAGE"],
            image_config=types.ImageConfig(aspect_ratio="4:3"),
        ),
    )
    for cand in response.candidates or []:
        for part in (cand.content.parts if cand.content else None) or []:
            if part.inline_data and part.inline_data.data:
                return part.inline_data.data
    raise RuntimeError("Модель не вернула картинку")


async def draw_story(story: Story, client: genai.Client | None = None, parallel: int = 3) -> list[bytes | None]:
    """Возвращает по картинке на каждую страницу. None, если картинка не получилась."""
    client = client or genai.Client()
    results: list[bytes | None] = [None] * len(story.pages)

    # Первая картинка задаёт внешность героя.
    try:
        results[0] = await _draw(client, _prompt(story, story.pages[0].illustration, False), None)
    except Exception:
        results[0] = None
    reference = results[0]

    sem = asyncio.Semaphore(parallel)

    async def one(i: int) -> None:
        async with sem:
            for attempt in range(2):
                try:
                    results[i] = await _draw(
                        client, _prompt(story, story.pages[i].illustration, reference is not None), reference
                    )
                    return
                except Exception:
                    if attempt == 1:
                        results[i] = None

    await asyncio.gather(*(one(i) for i in range(1, len(story.pages))))
    return results
