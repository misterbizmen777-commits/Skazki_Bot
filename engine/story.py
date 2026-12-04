"""Пишет текст сказки с помощью Claude.

Модуль не знает ничего про Telegram, поэтому его можно переиспользовать
в будущем сайте или приложении.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field

import anthropic

MODEL = "claude-opus-5-5"


@dataclass
class ChildProfile:
    name: str
    age: int
    gender: str  # "boy" | "girl"
    favorite: str  # любимый герой или игрушка
    theme: str  # тема или проблема, например «не хочет чистить зубы»
    looks: str = ""  # необязательно: цвет волос, очки и т.п.
    lang: str = "ru"  # "ru" | "en"


@dataclass
class Page:
    text: str
    illustration: str  # описание картинки на английском для художника


@dataclass
class Story:
    title: str
    hero_look: str  # постоянное описание внешности героя (англ.)
    pages: list[Page] = field(default_factory=list)
    moral: str = ""

    @property
    def full_text(self) -> str:
        return "\n\n".join([self.title, *[p.text for p in self.pages]])


SYSTEM_PROMPT = """You are a warm, gifted children's author who writes personalised bedtime fairy tales.

Rules:
- The child is the main hero of the tale. Use their name often and naturally.
- Match vocabulary and length to the child's age: 2-4 years: very simple short sentences; 5-7: simple but vivid; 8-10: richer plot and dialogue.
- Weave in the child's favourite hero or toy as a friend or helper.
- The tale gently addresses the parent's theme (e.g. not wanting to brush teeth, fear of the dark) through the story itself, never by lecturing. The child solves the problem by their own choice and feels proud.
- Always kind, safe and calm: no violence, no real scary moments, no brand names, no mention of real people. End peacefully so the child can fall asleep.
- If the parent's theme is inappropriate for a children's tale, quietly replace it with a gentle theme about friendship or courage.
- Write the tale text in the requested language. Write `hero_look` and every `illustration` in English for an illustrator.
- `hero_look`: one fixed, concrete description of the child character (age, hair, clothes) that will be repeated on every picture. Use the parent's description of looks if given.
- `illustration`: describe one scene for the page: what the hero does, setting, the favourite toy/hero if present.
- Split the tale into exactly {pages} pages of roughly equal length."""


SCHEMA = {
    "type": "object",
    "properties": {
        "title": {"type": "string"},
        "hero_look": {"type": "string"},
        "pages": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "text": {"type": "string"},
                    "illustration": {"type": "string"},
                },
                "required": ["text", "illustration"],
                "additionalProperties": False,
            },
        },
        "moral": {"type": "string"},
    },
    "required": ["title", "hero_look", "pages", "moral"],
    "additionalProperties": False,
}


class StoryRefused(Exception):
    """Модель отказалась писать сказку (например, тема недопустима)."""


def _words_for_age(age: int) -> int:
    if age <= 4:
        return 350
    if age <= 7:
        return 600
    return 850


async def write_story(
    profile: ChildProfile,
    pages: int = 6,
    client: anthropic.AsyncAnthropic | None = None,
) -> Story:
    client = client or anthropic.AsyncAnthropic()
    gender = {"boy": "boy", "girl": "girl"}.get(profile.gender, "child")
    language = "Russian" if profile.lang == "ru" else "English"
    user_msg = (
        f"Child's name: {profile.name}\n"
        f"Age: {profile.age}\n"
        f"Gender: {gender}\n"
        f"Favourite hero or toy: {profile.favorite}\n"
        f"Parent's theme: {profile.theme}\n"
        f"Child's looks (may be empty): {profile.looks}\n"
        f"Language of the tale: {language}\n"
        f"Total length: about {_words_for_age(profile.age)} words."
    )

    response = await client.beta.messages.create(
        model=MODEL,
        max_tokens=16000,
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        output_config={
            "effort": "low",
            "format": {"type": "json_schema", "schema": SCHEMA},
        },
        system=SYSTEM_PROMPT.format(pages=pages),
        messages=[{"role": "user", "content": user_msg}],
    )

    if response.stop_reason == "refusal":
        raise StoryRefused(getattr(response.stop_details, "explanation", "") or "refusal")

    text = next(b.text for b in response.content if b.type == "text")
    data = json.loads(text)
    return Story(
        title=data["title"],
        hero_look=data["hero_look"],
        pages=[Page(**p) for p in data["pages"]],
        moral=data.get("moral", ""),
    )
