from __future__ import annotations

import time
from typing import Dict, List

from telegram import Update
from telegram.ext import ContextTypes

from moviebot.llm.openrouter import OpenRouterClient
from moviebot.storage.db import Storage
from moviebot.ui.keyboard import main_menu_keyboard, results_keyboard, wizard_step_keyboard
from moviebot.utils.wizard import WIZARD_STEPS, WizardStep

WELCOME_TEXT = """👋 Привет! Я помогу подобрать фильм на вечер.
Выбери сценарий или настрой фильтры 👇"""


def _wizard_reset(user_data: Dict) -> None:
    user_data["wizard_index"] = 0
    user_data["wizard_answers"] = {}
    user_data["wizard_started"] = time.time()


def _wizard_expired(user_data: Dict, ttl_s: int = 1800) -> bool:
    started = user_data.get("wizard_started")
    return started is not None and time.time() - started > ttl_s


def _current_step(user_data: Dict) -> WizardStep:
    index = user_data.get("wizard_index", 0)
    return WIZARD_STEPS[index]


def _has_more_steps(user_data: Dict) -> bool:
    return user_data.get("wizard_index", 0) < len(WIZARD_STEPS)


def _advance_step(user_data: Dict) -> None:
    user_data["wizard_index"] = user_data.get("wizard_index", 0) + 1


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(WELCOME_TEXT, reply_markup=main_menu_keyboard())


async def home(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    await query.edit_message_text(WELCOME_TEXT, reply_markup=main_menu_keyboard())


async def pick_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    _wizard_reset(context.user_data)
    step = _current_step(context.user_data)
    await query.edit_message_text(
        f"{step.title}: выберите вариант",
        reply_markup=wizard_step_keyboard(step),
    )


async def pick_option(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()

    if _wizard_expired(context.user_data):
        _wizard_reset(context.user_data)

    data = query.data or ""
    if ":" not in data:
        await query.edit_message_text(
            "Не понял выбор. Попробуйте снова.",
            reply_markup=main_menu_keyboard(),
        )
        return
    _, payload = data.split(":", 1)

    step = _current_step(context.user_data)
    context.user_data.setdefault("wizard_answers", {})[step.key] = payload
    _advance_step(context.user_data)

    if not _has_more_steps(context.user_data):
        await _finalize_recommendations(update, context)
        return

    next_step = _current_step(context.user_data)
    await query.edit_message_text(
        f"{next_step.title}: выберите вариант",
        reply_markup=wizard_step_keyboard(next_step),
    )


async def pick_skip(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()

    if _wizard_expired(context.user_data):
        _wizard_reset(context.user_data)

    _advance_step(context.user_data)
    if not _has_more_steps(context.user_data):
        await _finalize_recommendations(update, context)
        return

    next_step = _current_step(context.user_data)
    await query.edit_message_text(
        f"{next_step.title}: выберите вариант",
        reply_markup=wizard_step_keyboard(next_step),
    )


async def pick_random(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    _wizard_reset(context.user_data)
    context.user_data["wizard_answers"] = {"mode": "random", "count": "3"}
    await _finalize_recommendations(update, context)


async def pick_filters(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await pick_start(update, context)


async def results_refine(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await pick_start(update, context)


async def results_more(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await _finalize_recommendations(update, context)


async def favorites_open(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    storage: Storage = context.bot_data["storage"]
    user_id = query.from_user.id
    favorites = storage.get_favorites(user_id)
    if not favorites:
        await query.edit_message_text("Избранное пусто.", reply_markup=main_menu_keyboard())
        return
    lines = ["⭐ Избранное:"]
    for item in favorites[-10:]:
        lines.append(f"- {item.get('title', 'Без названия')}")
    await query.edit_message_text("\n".join(lines), reply_markup=main_menu_keyboard())


async def favorites_add(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    storage: Storage = context.bot_data["storage"]
    last_results: List[Dict] = context.user_data.get("last_results", [])
    if not last_results:
        await query.edit_message_text("Нет результатов для сохранения.")
        return
    storage.save_favorite(query.from_user.id, last_results[0])
    await query.edit_message_text("Сохранил в избранное ⭐", reply_markup=main_menu_keyboard())


async def history_open(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    storage: Storage = context.bot_data["storage"]
    history = storage.get_history(query.from_user.id)
    if not history:
        await query.edit_message_text("История пуста.", reply_markup=main_menu_keyboard())
        return
    lines = ["🕒 История:"]
    for item in history[-10:]:
        lines.append(f"- {item.get('title', 'Без названия')}")
    await query.edit_message_text("\n".join(lines), reply_markup=main_menu_keyboard())


async def help_open(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    await query.edit_message_text(
        "Я подбираю фильмы по вашему запросу. Используйте кнопки ниже.",
        reply_markup=main_menu_keyboard(),
    )


async def settings_open(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    await query.edit_message_text(
        "Настройки пока не реализованы.",
        reply_markup=main_menu_keyboard(),
    )


async def trends_open(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    _wizard_reset(context.user_data)
    context.user_data["wizard_answers"] = {"mode": "trends", "count": "3"}
    await _finalize_recommendations(update, context)


async def _finalize_recommendations(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    answers: Dict[str, str] = context.user_data.get("wizard_answers", {})
    count = answers.get("count", "3")
    prompt = _build_prompt(answers, count)

    llm: OpenRouterClient = context.bot_data["llm"]
    response_text = await llm.chat(
        [
            {"role": "system", "content": "Ты помощник по подбору фильмов."},
            {"role": "user", "content": prompt},
        ]
    )

    results = _parse_results(response_text)
    context.user_data["last_results"] = results

    storage: Storage = context.bot_data["storage"]
    if results:
        storage.add_history(query.from_user.id, results[0])

    await query.edit_message_text(response_text, reply_markup=results_keyboard())


def _build_prompt(answers: Dict[str, str], count: str) -> str:
    parts = ["Подбери фильмы по параметрам:"]
    for key, value in answers.items():
        parts.append(f"- {key}: {value}")
    parts.append(
        "Выводи без Markdown и без лишних символов, чтобы не было **, ###, списков со звездочками."
    )
    parts.append(
        "Добавляй уместные смайлы в текст (1–2 на фильм)."
    )
    parts.append(
        "Формат каждого фильма в 4–6 строк:\n"
        "1) 🎬 Название (RU / EN), год\n"
        "2) 🎭 Жанры: ...\n"
        "3) ⏱ Длительность: ...\n"
        "4) ✨ Почему подходит: ...\n"
        "5) 📊 Уверенность ИИ: высокая/средняя/низкая\n"
        "Если данные неточны — явно пометь это в строке."
    )
    parts.append(f"Количество рекомендаций: {count}.")
    return "\n".join(parts)


def _parse_results(text: str) -> List[Dict]:
    items = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("-") is False:
            continue
        items.append({"title": line.lstrip("- ")})
    return items
