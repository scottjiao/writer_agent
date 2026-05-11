"""Factory functions for assembling the writer agent application."""

from __future__ import annotations

import json
import logging
import pathlib
from typing import Any

from agent_loop import (
    Agent,
    AgentConfig,
    CompactionConfig,
    LLMClient,
    SubagentSpec,
    SubagentToolProvider,
    load_skills_from_directory,
    load_tools_from_directory,
)
from agent_loop.llm.openai import OpenAIClient

from writer_agent.prompting import load_prompt

logger = logging.getLogger(__name__)

_PKG_DIR = pathlib.Path(__file__).resolve().parent
_PROJECT_ROOT = _PKG_DIR.parent
_CONFIGS_DIR = _PROJECT_ROOT / "configs"

AGENT_CONFIG_PATH = _CONFIGS_DIR / "agent.json"
TOOLS_DIR = _PKG_DIR / "tools"
SKILLS_DIR = _PKG_DIR / "skills"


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
        compaction=_load_compaction_config(raw.get("compaction")),
    )
    return config, raw


def _load_compaction_config(raw_compaction: Any) -> CompactionConfig | None:
    if not isinstance(raw_compaction, dict) or raw_compaction.get("enabled", True) is False:
        return None
    return CompactionConfig(
        trigger_message_count=int(raw_compaction.get("trigger_message_count", 80)),
        keep_recent_messages=int(raw_compaction.get("keep_recent_messages", 30)),
        summary_prompt=str(
            raw_compaction.get(
                "summary_prompt",
                CompactionConfig.summary_prompt,
            )
        ),
    )


def resolve_model_config(raw_config: dict[str, Any], config_section: str = "model") -> dict[str, Any]:
    """Return OpenAI-compatible LLM settings for one config section."""
    shared: dict[str, Any] = dict(raw_config.get("llm_defaults", {}))
    for key in ("api_key", "base_url", "organization", "timeout"):
        if key in raw_config:
            shared[key] = raw_config[key]

    section_config = raw_config.get(config_section, {})
    if not isinstance(section_config, dict):
        raise ValueError(f"Config section '{config_section}' must be an object")
    return {**shared, **section_config}


def create_llm(
    raw_config: dict[str, Any],
    *,
    dry_run: bool = False,
    config_section: str = "model",
) -> LLMClient:
    """Create the configured OpenAI-compatible LLM client for one config section."""
    model_config = resolve_model_config(raw_config, config_section=config_section)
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


def create_writer_subagent_provider(raw_config: dict[str, Any], writer_llm: LLMClient) -> SubagentToolProvider:
    """Create the writing LLM tool used by the supervising agent."""
    writer_config = raw_config.get("writer_subagent", {})
    if not isinstance(writer_config, dict):
        raise ValueError("Config section 'writer_subagent' must be an object")
    return SubagentToolProvider(
        [
            SubagentSpec(
                name=str(writer_config.get("tool_name", "write_prose")),
                description=str(
                    writer_config.get(
                        "description",
                        "Call the dedicated writing subagent for prose drafting and style-focused rewriting.",
                    )
                ),
                llm=writer_llm,
                system_prompt=str(
                    writer_config.get("system_prompt") or load_prompt("writer_subagent.md")
                ),
            )
        ]
    )


async def create_writer_agent(
    *,
    dry_run: bool = False,
    config_path: pathlib.Path = AGENT_CONFIG_PATH,
    tools_dir: pathlib.Path = TOOLS_DIR,
    skills_dir: pathlib.Path = SKILLS_DIR,
) -> Agent:
    """Build one supervising writing agent with a writer subagent tool."""
    agent_config, raw_config = load_agent_config(config_path, dry_run=dry_run)
    llm = create_llm(raw_config, dry_run=dry_run, config_section="model")
    writer_llm = create_llm(raw_config, dry_run=dry_run, config_section="writer_subagent")

    tool_providers = load_tools_from_directory(tools_dir)
    tool_providers.append(create_writer_subagent_provider(raw_config, writer_llm))
    skills = load_skills_from_directory(skills_dir)

    logger.info(
        "Writer agent assembled: %d tool providers, %d skills",
        len(tool_providers),
        len(skills),
    )

    return Agent(
        llm=llm,
        tools=tool_providers,
        skills=skills,
        config=agent_config,
    )
