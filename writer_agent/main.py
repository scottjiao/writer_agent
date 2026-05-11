"""Factory functions for assembling the writer agent application."""

from __future__ import annotations

import json
import logging
import pathlib
from typing import Any

from agent_loop import Agent, AgentConfig, LLMClient, load_skills_from_directory, load_tools_from_directory
from agent_loop.llm.openai import OpenAIClient

from writer_agent.prompting import load_prompt

logger = logging.getLogger(__name__)

_PKG_DIR = pathlib.Path(__file__).resolve().parent
_PROJECT_ROOT = _PKG_DIR.parent
_CONFIGS_DIR = _PROJECT_ROOT / "configs"

AGENT_CONFIG_PATH = _CONFIGS_DIR / "agent.json"
TOOLS_DIR = _PKG_DIR / "tools"
SKILLS_DIR = _PKG_DIR / "skills"
MODEL_ROLES = ("director", "drafter", "compressor")


def load_agent_config(
    path: pathlib.Path = AGENT_CONFIG_PATH,
    *,
    dry_run: bool = False,
) -> tuple[AgentConfig, dict[str, Any]]:
    """Load app config and split loop settings from LLM settings."""
    raw: dict[str, Any] = {}
    if path.exists():
        raw = json.loads(path.read_text(encoding="utf-8"))

    config = AgentConfig(
        max_iterations=int(raw.get("max_iterations", 12)),
        max_context_messages=int(raw.get("max_context_messages", 80)),
        system_prompt=raw.get("system_prompt") or load_prompt("system.md"),
        dry_run=dry_run,
        max_tool_response_length=raw.get("max_tool_response_length", 8000),
        tool_response_truncate_side=raw.get("tool_response_truncate_side", "middle"),
        max_parallel_tool_calls=raw.get("max_parallel_tool_calls", 3),
    )
    return config, raw


def resolve_model_config(raw_config: dict[str, Any], model_role: str = "director") -> dict[str, Any]:
    """Return the LLM settings for one role, with legacy config fallback."""
    models = raw_config.get("models")
    if not isinstance(models, dict):
        return dict(raw_config)

    shared: dict[str, Any] = dict(raw_config.get("llm_defaults", {}))
    for key in ("api_key", "base_url", "organization", "timeout"):
        if key in raw_config:
            shared[key] = raw_config[key]

    role_config = models.get(model_role) or models.get("director") or {}
    if not isinstance(role_config, dict):
        role_config = {}
    return {**shared, **role_config}


def create_llm(
    raw_config: dict[str, Any],
    *,
    dry_run: bool = False,
    model_role: str = "director",
) -> LLMClient:
    """Create the configured OpenAI-compatible LLM client for one model role."""
    model_config = resolve_model_config(raw_config, model_role=model_role)
    default_kwargs: dict[str, Any] = dict(model_config.get("llm_kwargs", {}))
    for key in ("temperature", "max_tokens", "top_p"):
        if key in model_config:
            default_kwargs[key] = model_config[key]

    api_key = model_config.get("api_key")
    if dry_run and not api_key:
        api_key = "dry-run-placeholder"

    return OpenAIClient(
        model=model_config.get("model", "gpt-4o"),
        api_key=api_key,
        base_url=model_config.get("base_url"),
        **default_kwargs,
    )


async def create_writer_agent(
    *,
    dry_run: bool = False,
    model_role: str = "director",
    config_path: pathlib.Path = AGENT_CONFIG_PATH,
    tools_dir: pathlib.Path = TOOLS_DIR,
    skills_dir: pathlib.Path = SKILLS_DIR,
) -> Agent:
    """Build the writing-specialized Agent from app-local tools and skills."""
    agent_config, raw_config = load_agent_config(config_path, dry_run=dry_run)
    llm = create_llm(raw_config, dry_run=dry_run, model_role=model_role)

    tool_providers = load_tools_from_directory(tools_dir)
    skills = load_skills_from_directory(skills_dir)

    logger.info(
        "Writer agent assembled: role=%s, %d tool providers, %d skills",
        model_role,
        len(tool_providers),
        len(skills),
    )

    return Agent(
        llm=llm,
        tools=tool_providers,
        skills=skills,
        config=agent_config,
    )


async def create_writer_agent_bundle(
    *,
    dry_run: bool = False,
    config_path: pathlib.Path = AGENT_CONFIG_PATH,
    tools_dir: pathlib.Path = TOOLS_DIR,
    skills_dir: pathlib.Path = SKILLS_DIR,
) -> dict[str, Agent]:
    """Build director, drafter, and compressor agents from the configured model slots."""
    return {
        role: await create_writer_agent(
            dry_run=dry_run,
            model_role=role,
            config_path=config_path,
            tools_dir=tools_dir,
            skills_dir=skills_dir,
        )
        for role in MODEL_ROLES
    }
