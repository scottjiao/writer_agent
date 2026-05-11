"""Writing harnesses built on top of agent-loop.

The longform harness is intentionally thin: durable state lives in the file
workspace, while tools, skills, and prompts define the writing workflow.
"""

from __future__ import annotations

import pathlib
from dataclasses import dataclass
from typing import Mapping

from agent_loop import Agent

from writer_agent.models import (
    DraftDocument,
    NovelProjectSpec,
    OutlineSection,
    WritingBrief,
    WritingOutline,
)
from writer_agent.parsing import extract_json_object
from writer_agent.prompting import render_prompt


class ArticleWorkflow:
    """Orchestrates outline, section drafting, critique, and revision."""

    def __init__(self, agent: Agent) -> None:
        self.agent = agent

    async def build_outline(self, brief: WritingBrief) -> WritingOutline:
        response = await self.agent.run(
            render_prompt("outline.md", brief=brief.to_prompt_block())
        )
        data = extract_json_object(response)
        if data is None:
            return WritingOutline(
                title=brief.topic,
                thesis="",
                sections=[
                    OutlineSection(
                        title="Draft",
                        purpose="Fallback section because outline JSON could not be parsed.",
                        key_points=[response.strip()],
                    )
                ],
            )
        outline = WritingOutline.from_dict(data)
        if not outline.sections:
            outline.sections.append(
                OutlineSection(title="Draft", purpose="Write the core article.")
            )
        return outline

    async def draft_section(
        self,
        brief: WritingBrief,
        outline: WritingOutline,
        section: OutlineSection,
        previous_sections: dict[str, str] | None = None,
    ) -> str:
        previous_text = "\n\n".join(
            f"## {title}\n{body}"
            for title, body in (previous_sections or {}).items()
        )
        return (
            await self.agent.run(
                render_prompt(
                    "draft_section.md",
                    brief=brief.to_prompt_block(),
                    outline=outline.to_markdown(),
                    section=section.to_prompt_block(),
                    previous_sections=previous_text or "None yet.",
                )
            )
        ).strip()

    async def draft_document(
        self,
        brief: WritingBrief,
        outline: WritingOutline,
    ) -> DraftDocument:
        document = DraftDocument(brief=brief, outline=outline)
        for section in outline.sections:
            document.sections[section.title] = await self.draft_section(
                brief=brief,
                outline=outline,
                section=section,
                previous_sections=document.sections,
            )
        return document

    async def critique_document(self, document: DraftDocument) -> str:
        return (
            await self.agent.run(
                render_prompt(
                    "critique.md",
                    brief=document.brief.to_prompt_block(),
                    outline=document.outline.to_markdown(),
                    draft=document.draft_markdown(),
                )
            )
        ).strip()

    async def revise_document(self, document: DraftDocument) -> str:
        return (
            await self.agent.run(
                render_prompt(
                    "revise.md",
                    brief=document.brief.to_prompt_block(),
                    outline=document.outline.to_markdown(),
                    draft=document.draft_markdown(),
                    critique=document.critique or "No critique provided.",
                )
            )
        ).strip()

    async def write(
        self,
        brief: WritingBrief,
        output_path: str | pathlib.Path | None = None,
    ) -> DraftDocument:
        outline = await self.build_outline(brief)
        document = await self.draft_document(brief, outline)
        document.critique = await self.critique_document(document)
        document.final_text = await self.revise_document(document)

        if output_path is not None:
            path = pathlib.Path(output_path)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(document.final_markdown(), encoding="utf-8")

        return document


WriterWorkflow = ArticleWorkflow


@dataclass
class LongformAgents:
    """Optional model-role split for longform writing."""

    director: Agent
    drafter: Agent | None = None
    compressor: Agent | None = None

    @classmethod
    def from_mapping(cls, agents: Mapping[str, Agent]) -> LongformAgents:
        return cls(
            director=agents["director"],
            drafter=agents.get("drafter"),
            compressor=agents.get("compressor"),
        )

    @property
    def drafting_agent(self) -> Agent:
        return self.drafter or self.director

    @property
    def compression_agent(self) -> Agent:
        return self.compressor or self.director


@dataclass(frozen=True)
class NovelWorkspaceLayout:
    """Conventional file-system layout for one longform project."""

    root: pathlib.Path

    def as_prompt_block(self) -> str:
        root = self.root.as_posix()
        return "\n".join(
            [
                f"Workspace root: {root}",
                f"Project brief: {root}/project/brief.md",
                f"Story bible: {root}/project/bible.md",
                f"Full outline: {root}/project/outline.md",
                f"Chapters: {root}/chapters/chapter_XX.md",
                f"Continuity memory: {root}/memory/continuity.md",
                f"Chapter summaries: {root}/memory/chapter_XX_summary.md",
                f"Open threads: {root}/memory/open_threads.md",
                f"Style examples: {root}/style/examples/",
                f"Style profile: {root}/style/style_profile.md",
            ]
        )


class NovelWritingHarness:
    """Thin longform workflow harness for a file-system-first literary agent.

    This class deliberately avoids implementing literary judgment in Python.
    It routes each stage to the appropriate model role and relies on prompts,
    skills, and workspace tools to read context, save artifacts, and update
    durable memory.
    """

    def __init__(
        self,
        agents: LongformAgents,
        *,
        workspace_root: str | pathlib.Path = "writing_workspace",
    ) -> None:
        self.agents = agents
        self.layout = NovelWorkspaceLayout(pathlib.Path(workspace_root))

    async def plan_project(self, project: NovelProjectSpec) -> str:
        """Ask the director model to create the project scaffold and 20-chapter plan."""
        return (
            await self.agents.director.run(
                render_prompt(
                    "novel_project_plan.md",
                    project=project.to_prompt_block(),
                    workspace_layout=self.layout.as_prompt_block(),
                )
            )
        ).strip()

    async def learn_style(self, project: NovelProjectSpec) -> str:
        """Ask the compressor model to distill user-provided examples into a style profile."""
        return (
            await self.agents.compression_agent.run(
                render_prompt(
                    "style_profile.md",
                    project=project.to_prompt_block(),
                    workspace_layout=self.layout.as_prompt_block(),
                )
            )
        ).strip()

    async def draft_chapter(self, project: NovelProjectSpec, chapter_number: int) -> str:
        """Ask the drafter model to write exactly one chapter using the workspace context."""
        return (
            await self.agents.drafting_agent.run(
                render_prompt(
                    "draft_chapter.md",
                    project=project.to_prompt_block(),
                    chapter_number=chapter_number,
                    target_words=project.target_words_per_chapter,
                    workspace_layout=self.layout.as_prompt_block(),
                )
            )
        ).strip()

    async def compact_chapter_memory(
        self,
        project: NovelProjectSpec,
        chapter_number: int,
    ) -> str:
        """Ask the compressor model to update durable memory after one chapter."""
        return (
            await self.agents.compression_agent.run(
                render_prompt(
                    "compress_chapter_memory.md",
                    project=project.to_prompt_block(),
                    chapter_number=chapter_number,
                    workspace_layout=self.layout.as_prompt_block(),
                )
            )
        ).strip()

    async def write_chapters(
        self,
        project: NovelProjectSpec,
        *,
        start: int = 1,
        end: int | None = None,
        learn_style_first: bool = True,
    ) -> list[str]:
        """Run the chapter loop; each turn persists text and memory through tools."""
        final_chapter = end or project.chapter_count
        reports: list[str] = []
        if learn_style_first:
            reports.append(await self.learn_style(project))
        for chapter_number in range(start, final_chapter + 1):
            reports.append(await self.draft_chapter(project, chapter_number))
            reports.append(await self.compact_chapter_memory(project, chapter_number))
        return reports
