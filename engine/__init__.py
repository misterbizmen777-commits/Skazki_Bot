"""«Движок» сказок: текст, картинки и озвучка. Не зависит от Telegram."""

from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass

from .images import draw_story
from .story import ChildProfile, Story, StoryRefused, write_story
from .voice import narrate

log = logging.getLogger(__name__)

__all__ = ["ChildProfile", "Story", "StoryRefused", "Tale", "make_tale"]


@dataclass
class Tale:
    story: Story
    images: list[bytes | None]
    audio: bytes | None


async def make_tale(profile: ChildProfile, pages: int = 6) -> Tale:
    story = await write_story(profile, pages=pages)

    async def safe_audio() -> bytes | None:
        try:
            return await narrate(story.full_text, profile.lang)
        except Exception:
            log.exception("Озвучка не получилась")
            return None

    images, audio = await asyncio.gather(draw_story(story), safe_audio())
    return Tale(story=story, images=images, audio=audio)
