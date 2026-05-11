"""Data objects for the longform writer agent."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


def _bullet_list(items: list[str]) -> list[str]:
    return [f"- {item}" for item in items if item]


@dataclass
class NovelProjectSpec:
    """User-facing contract for a longform literary writing project."""

    title: str
    premise: str
    language: str = "zh-CN"
    audience: str = "literary fiction readers"
    chapter_count: int = 20
    target_words_per_chapter: int = 3000
    genre: str = "literary fiction"
    point_of_view: str = "to be decided by the project plan"
    style_targets: list[str] = field(default_factory=list)
    protagonists: list[str] = field(default_factory=list)
    themes: list[str] = field(default_factory=list)
    must_include: list[str] = field(default_factory=list)
    avoid: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

    def to_prompt_block(self) -> str:
        lines = [
            f"Title: {self.title}",
            f"Premise: {self.premise}",
            f"Language: {self.language}",
            f"Audience: {self.audience}",
            f"Genre: {self.genre}",
            f"Point of view: {self.point_of_view}",
            f"Chapter count: {self.chapter_count}",
            f"Target words per chapter: {self.target_words_per_chapter}",
        ]
        if self.protagonists:
            lines.append("Protagonists or major characters:")
            lines.extend(_bullet_list(self.protagonists))
        if self.themes:
            lines.append("Themes:")
            lines.extend(_bullet_list(self.themes))
        if self.style_targets:
            lines.append("Style targets:")
            lines.extend(_bullet_list(self.style_targets))
        if self.must_include:
            lines.append("Must include:")
            lines.extend(_bullet_list(self.must_include))
        if self.avoid:
            lines.append("Avoid:")
            lines.extend(_bullet_list(self.avoid))
        if self.notes:
            lines.append("Additional notes:")
            lines.extend(_bullet_list(self.notes))
        return "\n".join(lines)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> NovelProjectSpec:
        return cls(
            title=str(data["title"]),
            premise=str(data["premise"]),
            language=str(data.get("language", cls.language)),
            audience=str(data.get("audience", cls.audience)),
            chapter_count=int(data.get("chapter_count", cls.chapter_count)),
            target_words_per_chapter=int(
                data.get("target_words_per_chapter", cls.target_words_per_chapter)
            ),
            genre=str(data.get("genre", cls.genre)),
            point_of_view=str(data.get("point_of_view", cls.point_of_view)),
            style_targets=[str(item) for item in data.get("style_targets", [])],
            protagonists=[str(item) for item in data.get("protagonists", [])],
            themes=[str(item) for item in data.get("themes", [])],
            must_include=[str(item) for item in data.get("must_include", [])],
            avoid=[str(item) for item in data.get("avoid", [])],
            notes=[str(item) for item in data.get("notes", [])],
        )
