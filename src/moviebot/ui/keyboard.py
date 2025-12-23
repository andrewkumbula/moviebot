from __future__ import annotations

from typing import List

from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from moviebot.utils.wizard import WizardStep


def main_menu_keyboard() -> InlineKeyboardMarkup:
    rows = [
        [
            InlineKeyboardButton("🎬 Подобрать фильм", callback_data="pick_start"),
            InlineKeyboardButton("🎲 Случайно", callback_data="pick_random"),
        ],
        [
            InlineKeyboardButton("🧩 Фильтры", callback_data="pick_filters"),
            InlineKeyboardButton("🔥 Тренды", callback_data="trends_open"),
        ],
        [
            InlineKeyboardButton("⭐ Избранное", callback_data="favorites_open"),
            InlineKeyboardButton("🕒 История", callback_data="history_open"),
        ],
        [
            InlineKeyboardButton("⚙️ Настройки", callback_data="settings_open"),
            InlineKeyboardButton("ℹ️ Помощь", callback_data="help_open"),
        ],
    ]
    return InlineKeyboardMarkup(rows)


def wizard_step_keyboard(step: WizardStep) -> InlineKeyboardMarkup:
    rows: List[List[InlineKeyboardButton]] = []
    for option in step.options:
        rows.append(
            [InlineKeyboardButton(option, callback_data=f"pick_{step.key}:{option}")]
        )
    rows.append(
        [
            InlineKeyboardButton("⏭ Пропустить", callback_data="pick_skip"),
            InlineKeyboardButton("🏠 Главная", callback_data="home"),
        ]
    )
    return InlineKeyboardMarkup(rows)


def results_keyboard() -> InlineKeyboardMarkup:
    rows = [
        [
            InlineKeyboardButton("➕ Ещё", callback_data="results_more"),
            InlineKeyboardButton("🔁 Уточнить", callback_data="results_refine"),
        ],
        [InlineKeyboardButton("⭐ В избранное", callback_data="favorites_add")],
        [InlineKeyboardButton("🏠 Главная", callback_data="home")],
    ]
    return InlineKeyboardMarkup(rows)
