from __future__ import annotations

from pathlib import Path

from telegram.ext import Application, CallbackQueryHandler, CommandHandler

from moviebot.config import get_settings
from moviebot.handlers import core
from moviebot.llm.openrouter import OpenRouterClient
from moviebot.storage.db import Storage


def build_application() -> Application:
    settings = get_settings()

    application = Application.builder().token(settings.telegram_token).build()
    application.bot_data["llm"] = OpenRouterClient(
        api_key=settings.openrouter_api_key,
        base_url=settings.openrouter_base_url,
        model=settings.openrouter_model,
        app_name=settings.app_name,
        app_url=settings.app_url,
    )
    application.bot_data["storage"] = Storage(Path("moviebot.sqlite3"))

    application.add_handler(CommandHandler("start", core.start))

    application.add_handler(CallbackQueryHandler(core.home, pattern="^home$"))
    application.add_handler(CallbackQueryHandler(core.pick_start, pattern="^pick_start$"))
    application.add_handler(CallbackQueryHandler(core.pick_random, pattern="^pick_random$"))
    application.add_handler(CallbackQueryHandler(core.pick_filters, pattern="^pick_filters$"))
    application.add_handler(CallbackQueryHandler(core.trends_open, pattern="^trends_open$"))
    application.add_handler(CallbackQueryHandler(core.favorites_open, pattern="^favorites_open$"))
    application.add_handler(CallbackQueryHandler(core.favorites_add, pattern="^favorites_add$"))
    application.add_handler(CallbackQueryHandler(core.history_open, pattern="^history_open$"))
    application.add_handler(CallbackQueryHandler(core.settings_open, pattern="^settings_open$"))
    application.add_handler(CallbackQueryHandler(core.help_open, pattern="^help_open$"))
    application.add_handler(CallbackQueryHandler(core.results_more, pattern="^results_more$"))
    application.add_handler(CallbackQueryHandler(core.results_refine, pattern="^results_refine$"))
    application.add_handler(CallbackQueryHandler(core.pick_skip, pattern="^pick_skip$"))
    application.add_handler(CallbackQueryHandler(core.pick_option, pattern="^pick_(mood|genre|duration|era|age|platform|count):"))

    return application


def run() -> None:
    app = build_application()
    app.run_polling()
