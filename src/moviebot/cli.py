from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

import typer
from dotenv import load_dotenv

from moviebot.bot import run as run_bot
from moviebot.config import Settings

app = typer.Typer(add_completion=False)


@app.command()
def run() -> None:
    """Запустить Telegram-бота."""
    load_dotenv()
    run_bot()


@app.command()
def doctor() -> None:
    """Проверить наличие обязательных переменных окружения."""
    load_dotenv()
    try:
        Settings()
    except Exception as exc:  # noqa: BLE001
        typer.echo(f"❌ Ошибка настроек: {exc}")
        raise typer.Exit(code=1)
    typer.echo("✅ Настройки в порядке")


@app.command()
def init(project_name: str, path: Optional[Path] = typer.Argument(None)) -> None:
    """Создать каркас проекта."""
    base = path or Path.cwd()
    target = base / project_name
    if target.exists():
        typer.echo(f"Папка уже существует: {target}")
        raise typer.Exit(code=1)

    (target / "src" / project_name).mkdir(parents=True)
    (target / "src" / project_name / "__init__.py").write_text(
        "__all__ = ['__version__']\n__version__ = '0.1.0'\n",
        encoding="utf-8",
    )

    (target / ".gitignore").write_text(
        ".venv/\n.env\n__pycache__/\n*.pyc\n*.sqlite3\n",
        encoding="utf-8",
    )
    (target / ".env.example").write_text(
        "TELEGRAM_TOKEN=\nOPENROUTER_API_KEY=\nOPENROUTER_MODEL=\n"
        "OPENROUTER_BASE_URL=https://openrouter.ai/api/v1\n"
        "APP_NAME=moviebot\nAPP_URL=\n",
        encoding="utf-8",
    )
    (target / "README.md").write_text(
        f"# {project_name}\n\nСгенерированный проект Moviebot.\n",
        encoding="utf-8",
    )
    (target / "pyproject.toml").write_text(
        "[build-system]\n"
        "requires = ['hatchling']\n"
        "build-backend = 'hatchling.build'\n\n"
        "[project]\n"
        f"name = '{project_name}'\n"
        "version = '0.1.0'\n"
        "requires-python = '>=3.11'\n"
        "dependencies = [\n"
        "  'python-telegram-bot>=20.6',\n"
        "  'httpx>=0.24',\n"
        "  'python-dotenv>=1.0',\n"
        "  'typer>=0.9',\n"
        "  'pydantic>=2.0',\n"
        "  'pydantic-settings>=2.0',\n"
        "]\n\n"
        "[project.scripts]\n"
        f"{project_name} = '{project_name}.cli:app'\n",
        encoding="utf-8",
    )

    (target / "src" / project_name / "cli.py").write_text(
        "from __future__ import annotations\n\n"
        "import typer\n\n"
        "app = typer.Typer(add_completion=False)\n\n"
        "@app.command()\n"
        "def run() -> None:\n"
        "    raise NotImplementedError('Сгенерируйте бота по ТЗ')\n",
        encoding="utf-8",
    )

    typer.echo(f"✅ Проект создан: {target}")
