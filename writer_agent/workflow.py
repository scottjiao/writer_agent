"""High-level writing workflow built on top of agent-loop."""

from __future__ import annotations

import pathlib

from agent_loop import Agent

from writer_agent.models import DraftDocument, OutlineSection, WritingBrief, WritingOutline
from writer_agent.parsing import extract_json_object
from writer_agent.prompting import render_prompt


class WriterWorkflow:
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
