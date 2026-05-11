"""Prompt template loading and rendering."""

from __future__ import annotations

from importlib.resources import files
from typing import Any


def load_prompt(name: str) -> str:
    """Load a prompt template from writer_agent.prompts."""
    return files("writer_agent.prompts").joinpath(name).read_text(encoding="utf-8")


def render_prompt(name: str, **values: Any) -> str:
    """Render a prompt using simple {{name}} placeholder replacement."""
    text = load_prompt(name)
    for key, value in values.items():
        text = text.replace("{{" + key + "}}", str(value))
    return text
