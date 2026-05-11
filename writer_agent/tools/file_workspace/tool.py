"""Local file tools for a file-system-first writing workspace."""

from __future__ import annotations

import json
import os
import pathlib
from typing import Any

from agent_loop.tools.local import LocalToolProvider

provider = LocalToolProvider(provider_id="file_workspace")


def _workspace_root() -> pathlib.Path:
    return pathlib.Path(os.environ.get("WRITER_AGENT_WORKSPACE", pathlib.Path.cwd())).resolve()


def _safe_path(path: str) -> pathlib.Path:
    root = _workspace_root()
    candidate = (root / path).resolve()
    try:
        candidate.relative_to(root)
    except ValueError as exc:
        raise ValueError(f"Path escapes writer workspace: {path}") from exc
    return candidate


def _project_path(project_dir: str, *parts: str) -> pathlib.Path:
    return _safe_path(str(pathlib.PurePosixPath(project_dir, *parts)))


def _chapter_name(chapter_number: int) -> str:
    return f"chapter_{chapter_number:02d}.md"


def _summary_name(chapter_number: int) -> str:
    return f"chapter_{chapter_number:02d}_summary.md"


def _read_if_exists(path: pathlib.Path, max_chars: int = 12000) -> str:
    if not path.exists() or not path.is_file():
        return ""
    content = path.read_text(encoding="utf-8", errors="replace")
    if max_chars <= 0 or len(content) <= max_chars:
        return content
    head = content[: max_chars // 2]
    tail = content[-max_chars // 2 :]
    return f"{head}\n\n...[truncated]...\n\n{tail}"


def _write_once(path: pathlib.Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text(content, encoding="utf-8")


def _json(data: dict[str, Any]) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2)


@provider.tool()
async def initialize_longform_workspace(project_dir: str = "writing_workspace") -> str:
    """Create the standard folders and placeholder memory files for a longform project."""
    root = _project_path(project_dir)
    for relative_dir in (
        "project",
        "chapters",
        "memory",
        "style/examples",
        "logs",
    ):
        _project_path(project_dir, relative_dir).mkdir(parents=True, exist_ok=True)

    _write_once(
        root / "project" / "brief.md",
        "# Project Brief\n\nTODO: user premise, target reader, language, constraints.\n",
    )
    _write_once(
        root / "project" / "bible.md",
        "# Story Bible\n\nTODO: world rules, characters, relationships, timeline.\n",
    )
    _write_once(
        root / "project" / "outline.md",
        "# Longform Outline\n\nTODO: chapter-by-chapter plan.\n",
    )
    _write_once(
        root / "memory" / "continuity.md",
        "# Continuity Memory\n\nTODO: durable facts, character states, timeline, promises.\n",
    )
    _write_once(
        root / "memory" / "open_threads.md",
        "# Open Threads\n\nTODO: unresolved questions, foreshadowing, debts to repay.\n",
    )
    _write_once(
        root / "style" / "style_profile.md",
        "# Style Profile\n\nTODO: distilled traits from user-provided examples.\n",
    )

    return _json(
        {
            "project_dir": str(root.relative_to(_workspace_root())),
            "status": "initialized",
            "required_next_steps": [
                "Fill project/brief.md and project/bible.md with project facts.",
                "Place admired writing samples under style/examples/.",
                "Ask the director model to draft project/outline.md before chapter drafting.",
            ],
        }
    )


@provider.tool()
async def get_project_state(project_dir: str = "writing_workspace", max_chars: int = 6000) -> str:
    """Read the durable project files and return a compact project-state bundle."""
    root = _project_path(project_dir)
    chapter_files = []
    chapter_dir = root / "chapters"
    if chapter_dir.exists():
        chapter_files = [
            str(path.relative_to(_workspace_root()))
            for path in sorted(chapter_dir.glob("chapter_*.md"))
            if path.is_file()
        ]
    return _json(
        {
            "project_dir": str(root.relative_to(_workspace_root())) if root.exists() else project_dir,
            "brief": _read_if_exists(root / "project" / "brief.md", max_chars),
            "bible": _read_if_exists(root / "project" / "bible.md", max_chars),
            "outline": _read_if_exists(root / "project" / "outline.md", max_chars),
            "continuity": _read_if_exists(root / "memory" / "continuity.md", max_chars),
            "open_threads": _read_if_exists(root / "memory" / "open_threads.md", max_chars),
            "style_profile": _read_if_exists(root / "style" / "style_profile.md", max_chars),
            "chapter_files": chapter_files,
        }
    )


@provider.tool()
async def get_chapter_context(
    chapter_number: int,
    project_dir: str = "writing_workspace",
    max_chars: int = 20000,
) -> str:
    """Return the context pack needed to draft one chapter without loading the whole novel."""
    root = _project_path(project_dir)
    previous_chapter = chapter_number - 1
    previous_summary = ""
    previous_text = ""
    if previous_chapter > 0:
        previous_summary = _read_if_exists(
            root / "memory" / _summary_name(previous_chapter),
            max_chars // 4,
        )
        previous_text = _read_if_exists(
            root / "chapters" / _chapter_name(previous_chapter),
            max_chars // 4,
        )

    return _json(
        {
            "chapter_number": chapter_number,
            "brief": _read_if_exists(root / "project" / "brief.md", max_chars // 5),
            "bible": _read_if_exists(root / "project" / "bible.md", max_chars // 5),
            "outline": _read_if_exists(root / "project" / "outline.md", max_chars // 5),
            "continuity": _read_if_exists(root / "memory" / "continuity.md", max_chars // 5),
            "open_threads": _read_if_exists(root / "memory" / "open_threads.md", max_chars // 5),
            "style_profile": _read_if_exists(root / "style" / "style_profile.md", max_chars // 5),
            "previous_chapter_summary": previous_summary,
            "previous_chapter_tail": previous_text,
            "implementation_note": (
                "This is the stable context boundary. More advanced retrieval, ranking, "
                "or vector search can be added behind this tool without changing prompts."
            ),
        }
    )


@provider.tool()
async def save_chapter(
    chapter_number: int,
    content: str,
    project_dir: str = "writing_workspace",
) -> str:
    """Save one drafted chapter to the standard chapter path."""
    target = _project_path(project_dir, "chapters", _chapter_name(chapter_number))
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content.strip() + "\n", encoding="utf-8")
    return _json(
        {
            "status": "saved",
            "chapter_number": chapter_number,
            "path": str(target.relative_to(_workspace_root())),
        }
    )


@provider.tool()
async def save_chapter_summary(
    chapter_number: int,
    summary: str,
    project_dir: str = "writing_workspace",
) -> str:
    """Save the compressor model's chapter summary for future context packing."""
    target = _project_path(project_dir, "memory", _summary_name(chapter_number))
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(summary.strip() + "\n", encoding="utf-8")
    return _json(
        {
            "status": "saved",
            "chapter_number": chapter_number,
            "path": str(target.relative_to(_workspace_root())),
        }
    )


@provider.tool()
async def save_memory_snapshot(
    memory_name: str,
    content: str,
    project_dir: str = "writing_workspace",
) -> str:
    """Save a named durable memory file such as continuity, open_threads, or style_profile."""
    allowed = {
        "continuity": pathlib.PurePosixPath("memory", "continuity.md"),
        "open_threads": pathlib.PurePosixPath("memory", "open_threads.md"),
        "style_profile": pathlib.PurePosixPath("style", "style_profile.md"),
        "outline": pathlib.PurePosixPath("project", "outline.md"),
        "bible": pathlib.PurePosixPath("project", "bible.md"),
        "brief": pathlib.PurePosixPath("project", "brief.md"),
    }
    relative_path = allowed.get(memory_name)
    if relative_path is None:
        return _json(
            {
                "status": "error",
                "error": f"Unknown memory_name: {memory_name}",
                "allowed": sorted(allowed),
            }
        )
    target = _project_path(project_dir, str(relative_path))
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content.strip() + "\n", encoding="utf-8")
    return _json({"status": "saved", "path": str(target.relative_to(_workspace_root()))})


@provider.tool()
async def read_style_examples(project_dir: str = "writing_workspace", max_chars: int = 24000) -> str:
    """Read admired example texts that the user placed in style/examples/."""
    examples_dir = _project_path(project_dir, "style", "examples")
    examples = []
    if examples_dir.exists():
        remaining = max_chars
        for path in sorted(examples_dir.glob("**/*")):
            if not path.is_file():
                continue
            if remaining <= 0:
                break
            content = _read_if_exists(path, remaining)
            remaining -= len(content)
            examples.append(
                {
                    "path": str(path.relative_to(_workspace_root())),
                    "content": content,
                }
            )
    return _json(
        {
            "examples": examples,
            "implementation_note": (
                "The model should learn named qualities from examples, not copy phrases, "
                "characters, scenes, or protected expression."
            ),
        }
    )


@provider.tool()
async def list_workspace_files(relative_dir: str = ".", pattern: str = "*.md") -> str:
    """List files in the writing workspace that match a glob pattern."""
    base = _safe_path(relative_dir)
    if not base.exists():
        return json.dumps({"files": [], "error": f"Directory not found: {relative_dir}"})
    files = []
    for item in sorted(base.rglob(pattern)):
        if item.is_file():
            files.append(str(item.relative_to(_workspace_root())))
    return json.dumps({"files": files}, ensure_ascii=False)


@provider.tool()
async def read_source_file(path: str, max_chars: int = 12000) -> str:
    """Read a local source file from the writing workspace."""
    target = _safe_path(path)
    if not target.exists() or not target.is_file():
        return f"Error: file not found: {path}"
    content = target.read_text(encoding="utf-8", errors="replace")
    if max_chars > 0 and len(content) > max_chars:
        head = content[: max_chars // 2]
        tail = content[-max_chars // 2 :]
        return f"{head}\n\n...[truncated]...\n\n{tail}"
    return content


@provider.tool()
async def save_markdown(path: str, content: str) -> str:
    """Save Markdown content inside the writing workspace."""
    target = _safe_path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    return f"Saved Markdown to {target.relative_to(_workspace_root())}"
