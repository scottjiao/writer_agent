"""Data objects for the writer agent workflow."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


def _bullet_list(items: list[str]) -> list[str]:
    return [f"- {item}" for item in items if item]


@dataclass
class WritingBrief:
    """The user-facing contract for a writing task."""

    topic: str
    audience: str = "general readers"
    goal: str = "explain the topic clearly and usefully"
    style: str = "clear, concrete, thoughtful"
    language: str = "zh-CN"
    length: str | None = None
    must_include: list[str] = field(default_factory=list)
    avoid: list[str] = field(default_factory=list)
    references: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

    def to_prompt_block(self) -> str:
        lines = [
            f"Topic: {self.topic}",
            f"Audience: {self.audience}",
            f"Goal: {self.goal}",
            f"Style: {self.style}",
            f"Language: {self.language}",
        ]
        if self.length:
            lines.append(f"Target length: {self.length}")
        if self.must_include:
            lines.append("Must include:")
            lines.extend(_bullet_list(self.must_include))
        if self.avoid:
            lines.append("Avoid:")
            lines.extend(_bullet_list(self.avoid))
        if self.references:
            lines.append("References or source material:")
            lines.extend(_bullet_list(self.references))
        if self.notes:
            lines.append("Additional notes:")
            lines.extend(_bullet_list(self.notes))
        return "\n".join(lines)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> WritingBrief:
        return cls(
            topic=str(data["topic"]),
            audience=str(data.get("audience", cls.audience)),
            goal=str(data.get("goal", cls.goal)),
            style=str(data.get("style", cls.style)),
            language=str(data.get("language", cls.language)),
            length=data.get("length"),
            must_include=list(data.get("must_include", [])),
            avoid=list(data.get("avoid", [])),
            references=list(data.get("references", [])),
            notes=list(data.get("notes", [])),
        )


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


@dataclass
class OutlineSection:
    """One section in a generated writing outline."""

    title: str
    purpose: str = ""
    key_points: list[str] = field(default_factory=list)
    target_words: int | None = None

    def to_prompt_block(self) -> str:
        lines = [f"Section title: {self.title}"]
        if self.purpose:
            lines.append(f"Purpose: {self.purpose}")
        if self.target_words:
            lines.append(f"Target words: {self.target_words}")
        if self.key_points:
            lines.append("Key points:")
            lines.extend(_bullet_list(self.key_points))
        return "\n".join(lines)

    @classmethod
    def from_dict(cls, data: dict[str, Any] | str) -> OutlineSection:
        if isinstance(data, str):
            return cls(title=data)
        points = data.get("key_points", data.get("points", []))
        if isinstance(points, str):
            points = [points]
        target_words = data.get("target_words")
        return cls(
            title=str(data.get("title", "Untitled section")),
            purpose=str(data.get("purpose", "")),
            key_points=[str(point) for point in points],
            target_words=int(target_words) if target_words else None,
        )


@dataclass
class WritingOutline:
    """Structured outline returned by the planning step."""

    title: str
    thesis: str = ""
    sections: list[OutlineSection] = field(default_factory=list)

    def to_markdown(self) -> str:
        lines = [f"# {self.title}"]
        if self.thesis:
            lines.extend(["", f"Thesis: {self.thesis}"])
        for index, section in enumerate(self.sections, start=1):
            lines.extend(["", f"## {index}. {section.title}"])
            if section.purpose:
                lines.append(f"Purpose: {section.purpose}")
            if section.key_points:
                lines.append("Key points:")
                lines.extend(_bullet_list(section.key_points))
        return "\n".join(lines).strip()

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> WritingOutline:
        sections = [
            OutlineSection.from_dict(item)
            for item in data.get("sections", [])
        ]
        return cls(
            title=str(data.get("title", "Untitled draft")),
            thesis=str(data.get("thesis", "")),
            sections=sections,
        )


@dataclass
class RevisionNote:
    """A single editorial note."""

    area: str
    note: str
    suggestion: str = ""
    severity: str = "medium"

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> RevisionNote:
        return cls(
            area=str(data.get("area", "general")),
            note=str(data.get("note", "")),
            suggestion=str(data.get("suggestion", "")),
            severity=str(data.get("severity", "medium")),
        )


@dataclass
class DraftDocument:
    """All intermediate and final artifacts for one writing run."""

    brief: WritingBrief
    outline: WritingOutline
    sections: dict[str, str] = field(default_factory=dict)
    critique: str = ""
    final_text: str | None = None

    def draft_markdown(self) -> str:
        lines = [f"# {self.outline.title}"]
        for section in self.outline.sections:
            body = self.sections.get(section.title, "").strip()
            if not body:
                continue
            if body.startswith("#"):
                lines.extend(["", body])
            else:
                lines.extend(["", f"## {section.title}", "", body])
        return "\n".join(lines).strip()

    def final_markdown(self) -> str:
        return (self.final_text or self.draft_markdown()).strip()
