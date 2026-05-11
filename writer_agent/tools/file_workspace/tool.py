"""Local file tools for reading source material and saving Markdown."""

from __future__ import annotations

import json
import os
import pathlib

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
