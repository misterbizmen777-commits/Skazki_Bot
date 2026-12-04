"""Telegram-бот «Сказки, где твой ребёнок — герой»."""

from __future__ import annotations

import asyncio
import html
import logging
import os
import time
from datetime import datetime

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    BufferedInputFile,
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    LabeledPrice,
    Message,
    PreCheckoutQuery,
)

from engine import ChildProfile, StoryRefused, make_tale

from . import db
from .texts import t

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("skazki")

BOT_TOKEN = os.environ["BOT_TOKEN"]
ADMIN_IDS = {int(x) for x in os.getenv("ADMIN_IDS", "").replace(" ", "").split(",") if x}
PRICE_1 = int(os.getenv("PRICE_1", "100"))
PRICE_5 = int(os.getenv("PRICE_5", "400"))
PRICE_SUB = int(os.getenv("PRICE_SUB", "450"))
SUPPORT_CONTACT = os.getenv("SUPPORT_CONTACT", "@your_support")
PAGES = int(os.getenv("PAGES", "6"))

dp = Dispatcher()
last_profile: dict[int, ChildProfile] = {}
busy: set[int] = set()


class Form(StatesGroup):
    name = State()
    age = State()
    gender = State()
    favorite = State()
    theme = State()
    theme_own = State()
    looks = State()


# ---------- helpers ----------

def lang_of(uid: int) -> str:
    return db.get_user(uid)["lang"]


def kb(rows: list[list[tuple[str, str]]]) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text=txt, callback_data=data) for txt, data in row] for row in rows]
    )


def main_kb(lang: str, with_again: bool = False) -> InlineKeyboardMarkup:
    rows = []
    if with_again:
        rows.append([(t(lang, "btn_again"), "again")])
        rows.append([(t(lang, "btn_new"), "make")])
    else:
        rows.append([(t(lang, "btn_make"), "make")])
    rows.append([(t(lang, "btn_shop"), "shop")])
    return kb(rows)


def shop_kb(lang: str) -> InlineKeyboardMarkup:
    return kb(
        [
            [(t(lang, "buy_1", p=PRICE_1), "buy:1")],
            [(t(lang, "buy_5", p=PRICE_5), "buy:5")],
            [(t(lang, "buy_sub", n=db.SUB_TALES, p=PRICE_SUB), "buy:sub")],
        ]
    )


def is_admin(uid: int) -> bool:
    return uid in ADMIN_IDS


# ---------- start & language ----------

@dp.message(CommandStart())
async def start(msg: Message, state: FSMContext) -> None:
    await state.clear()
    db.get_user(msg.from_user.id)
    await msg.answer(
        "Выберите язык / Choose language",
        reply_markup=kb([[("🇷🇺 Русский", "lang:ru"), ("🇬🇧 English", "lang:en")]]),
    )


@dp.callback_query(F.data.startswith("lang:"))
async def set_lang(cb: CallbackQuery) -> None:
    lang = cb.data.split(":")[1]
    db.set_lang(cb.from_user.id, lang)
    await cb.message.answer(t(lang, "welcome"), reply_markup=main_kb(lang))
    await cb.answer()


# ---------- questionnaire ----------

@dp.callback_query(F.data == "make")
@dp.message(Command("tale"))
async def make(event: Message | CallbackQuery, state: FSMContext) -> None:
    uid = event.from_user.id
    msg = event.message if isinstance(event, CallbackQuery) else event
    lang = lang_of(uid)
    if isinstance(event, CallbackQuery):
        await event.answer()
    if not is_admin(uid) and not db.can_make_tale(uid):
        await msg.answer(t(lang, "no_tales"), reply_markup=shop_kb(lang))
        return
    await state.clear()
    await state.set_state(Form.name)
    await msg.answer(t(lang, "ask_name"))


@dp.message(Form.name, F.text)
async def got_name(msg: Message, state: FSMContext) -> None:
    lang = lang_of(msg.from_user.id)
    name = msg.text.strip()[:40]
    await state.update_data(name=name)
    await state.set_state(Form.age)
    ages = [(str(a), f"age:{a}") for a in range(2, 11)]
    await msg.answer(t(lang, "ask_age", name=name), reply_markup=kb([ages[:5], ages[5:]]))


@dp.message(Form.age)
async def age_text(msg: Message) -> None:
    await msg.answer(t(lang_of(msg.from_user.id), "bad_age"))


@dp.callback_query(Form.age, F.data.startswith("age:"))
async def got_age(cb: CallbackQuery, state: FSMContext) -> None:
    lang = lang_of(cb.from_user.id)
    await state.update_data(age=int(cb.data.split(":")[1]))
    data = await state.get_data()
    await state.set_state(Form.gender)
    await cb.message.answer(
        t(lang, "ask_gender", name=data["name"]),
        reply_markup=kb([[(t(lang, "boy"), "g:boy"), (t(lang, "girl"), "g:girl")]]),
    )
    await cb.answer()


@dp.callback_query(Form.gender, F.data.startswith("g:"))
async def got_gender(cb: CallbackQuery, state: FSMContext) -> None:
    lang = lang_of(cb.from_user.id)
    await state.update_data(gender=cb.data.split(":")[1])
    data = await state.get_data()
    await state.set_state(Form.favorite)
    await cb.message.answer(t(lang, "ask_favorite", name=data["name"]))
    await cb.answer()


@dp.message(Form.favorite, F.text)
async def got_favorite(msg: Message, state: FSMContext) -> None:
    lang = lang_of(msg.from_user.id)
    await state.update_data(favorite=msg.text.strip()[:100])
    await state.set_state(Form.theme)
    themes = t(lang, "themes")
    rows = [[(th, f"th:{i}")] for i, th in enumerate(themes)]
    rows.append([(t(lang, "theme_own"), "th:own")])
    await msg.answer(t(lang, "ask_theme"), reply_markup=kb(rows))


@dp.callback_query(Form.theme, F.data.startswith("th:"))
async def got_theme(cb: CallbackQuery, state: FSMContext) -> None:
    lang = lang_of(cb.from_user.id)
    await cb.answer()
    choice = cb.data.split(":")[1]
    if choice == "own":
        await state.set_state(Form.theme_own)
        await cb.message.answer(t(lang, "ask_theme_own"))
        return
    theme = t(lang, "themes")[int(choice)].split(" ", 1)[1]
    await state.update_data(theme=theme)
    await ask_looks(cb.message, state, lang)


@dp.message(Form.theme, F.text)
@dp.message(Form.theme_own, F.text)
async def got_theme_text(msg: Message, state: FSMContext) -> None:
    await state.update_data(theme=msg.text.strip()[:300])
    await ask_looks(msg, state, lang_of(msg.from_user.id))


async def ask_looks(msg: Message, state: FSMContext, lang: str) -> None:
    data = await state.get_data()
    await state.set_state(Form.looks)
    await msg.answer(t(lang, "ask_looks", name=data["name"]), reply_markup=kb([[(t(lang, "skip"), "looks:skip")]]))


@dp.callback_query(Form.looks, F.data == "looks:skip")
async def looks_skip(cb: CallbackQuery, state: FSMContext) -> None:
    await cb.answer()
    await finish_form(cb.message, cb.from_user.id, state, looks="")


@dp.message(Form.looks, F.text)
async def got_looks(msg: Message, state: FSMContext) -> None:
    await finish_form(msg, msg.from_user.id, state, looks=msg.text.strip()[:300])


async def finish_form(msg: Message, uid: int, state: FSMContext, looks: str) -> None:
    data = await state.get_data()
    await state.clear()
    profile = ChildProfile(
        name=data["name"],
        age=data["age"],
        gender=data["gender"],
        favorite=data["favorite"],
        theme=data["theme"],
        looks=looks,
        lang=lang_of(uid),
    )
    last_profile[uid] = profile
    await generate(msg, uid, profile)


@dp.callback_query(F.data == "again")
async def again(cb: CallbackQuery, state: FSMContext) -> None:
    await cb.answer()
    uid = cb.from_user.id
    profile = last_profile.get(uid)
    if not profile:
        await make(cb, state)
        return
    lang = lang_of(uid)
    if not is_admin(uid) and not db.can_make_tale(uid):
        await cb.message.answer(t(lang, "no_tales"), reply_markup=shop_kb(lang))
        return
    # та же анкета, но новая история: тему выбираем заново
    await state.clear()
    await state.update_data(
        name=profile.name, age=profile.age, gender=profile.gender, favorite=profile.favorite
    )
    await state.set_state(Form.theme)
    themes = t(lang, "themes")
    rows = [[(th, f"th:{i}")] for i, th in enumerate(themes)]
    rows.append([(t(lang, "theme_own"), "th:own")])
    await cb.message.answer(t(lang, "ask_theme"), reply_markup=kb(rows))


# ---------- generation ----------

async def generate(msg: Message, uid: int, profile: ChildProfile) -> None:
    lang = profile.lang
    if uid in busy:
        await msg.answer(t(lang, "busy"))
        return
    if not is_admin(uid):
        if not db.can_make_tale(uid):
            await msg.answer(t(lang, "no_tales"), reply_markup=shop_kb(lang))
            return
        db.spend_tale(uid)

    busy.add(uid)
    status = await msg.answer(t(lang, "working", name=profile.name))
    try:
        tale = await make_tale(profile, pages=PAGES)
    except StoryRefused:
        if not is_admin(uid):
            db.refund_tale(uid)
        await status.edit_text(t(lang, "refused"))
        busy.discard(uid)
        return
    except Exception:
        log.exception("Tale failed")
        if not is_admin(uid):
            db.refund_tale(uid)
        await status.edit_text(t(lang, "error"))
        busy.discard(uid)
        return

    try:
        story = tale.story
        await status.edit_text(f"📖 <b>{html.escape(story.title)}</b>", parse_mode="HTML")
        for i, page in enumerate(story.pages):
            img = tale.images[i] if i < len(tale.images) else None
            if img and len(page.text) <= 1024:
                await msg.answer_photo(BufferedInputFile(img, f"page{i + 1}.png"), caption=page.text)
            else:
                if img:
                    await msg.answer_photo(BufferedInputFile(img, f"page{i + 1}.png"))
                await msg.answer(page.text)
            await asyncio.sleep(0.4)
        if tale.audio:
            await msg.answer_audio(
                BufferedInputFile(tale.audio, f"{story.title[:40]}.mp3"),
                title=story.title,
                performer="Skazki",
                caption=t(lang, "audio_caption", title=story.title),
            )
        db.log_tale(uid, profile.name, profile.theme, story.title)
        await msg.answer(t(lang, "done"), reply_markup=main_kb(lang, with_again=True))
    finally:
        busy.discard(uid)


# ---------- payments (Telegram Stars) ----------

@dp.callback_query(F.data == "shop")
@dp.message(Command("buy"))
async def shop(event: Message | CallbackQuery) -> None:
    msg = event.message if isinstance(event, CallbackQuery) else event
    lang = lang_of(event.from_user.id)
    if isinstance(event, CallbackQuery):
        await event.answer()
    await msg.answer(t(lang, "shop"), reply_markup=shop_kb(lang))


@dp.callback_query(F.data.startswith("buy:"))
async def buy(cb: CallbackQuery, bot: Bot) -> None:
    lang = lang_of(cb.from_user.id)
    kind = cb.data.split(":")[1]
    await cb.answer()
    if kind == "sub":
        link = await bot.create_invoice_link(
            title=t(lang, "inv_sub_title"),
            description=t(lang, "inv_sub_desc", n=db.SUB_TALES),
            payload="sub",
            currency="XTR",
            prices=[LabeledPrice(label=t(lang, "inv_sub_title"), amount=PRICE_SUB)],
            subscription_period=2592000,  # 30 дней, другое значение Telegram не принимает
        )
        await cb.message.answer(
            t(lang, "inv_sub_desc", n=db.SUB_TALES),
            reply_markup=InlineKeyboardMarkup(
                inline_keyboard=[[InlineKeyboardButton(text=f"⭐ {PRICE_SUB}", url=link)]]
            ),
        )
        return
    n, price = (1, PRICE_1) if kind == "1" else (5, PRICE_5)
    await cb.message.answer_invoice(
        title=t(lang, f"inv_{n}_title"),
        description=t(lang, f"inv_{n}_desc"),
        payload=f"pack:{n}",
        currency="XTR",
        prices=[LabeledPrice(label=t(lang, f"inv_{n}_title"), amount=price)],
    )


@dp.pre_checkout_query()
async def pre_checkout(q: PreCheckoutQuery) -> None:
    await q.answer(ok=True)


@dp.message(F.successful_payment)
async def paid(msg: Message) -> None:
    sp = msg.successful_payment
    uid = msg.from_user.id
    db.add_payment(
        uid,
        sp.telegram_payment_charge_id,
        sp.invoice_payload,
        sp.total_amount,
        sp.subscription_expiration_date,
    )
    lang = lang_of(uid)
    await msg.answer(t(lang, "paid"), reply_markup=main_kb(lang))


@dp.message(Command("balance"))
async def balance(msg: Message) -> None:
    u = db.get_user(msg.from_user.id)
    lang = u["lang"]
    sub = ""
    if db.has_sub(u):
        until = datetime.fromtimestamp(u["sub_until"]).strftime("%d.%m.%Y")
        sub = t(lang, "balance_sub", left=u["sub_left"], until=until)
    await msg.answer(t(lang, "balance", credits=u["credits"], sub=sub))


@dp.message(Command("paysupport"))
async def paysupport(msg: Message) -> None:
    await msg.answer(t(lang_of(msg.from_user.id), "paysupport", contact=SUPPORT_CONTACT))


@dp.message(Command("stats"))
async def stats(msg: Message) -> None:
    if not is_admin(msg.from_user.id):
        return
    s = db.stats()
    await msg.answer(
        f"Пользователей: {s['users']}\nСказок: {s['tales']}\nОплат: {s['payments']}\nЗвёзд: {s['stars']}"
    )


async def main() -> None:
    db.init()
    bot = Bot(BOT_TOKEN)
    log.info("Bot started at %s", time.strftime("%Y-%m-%d %H:%M"))
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
