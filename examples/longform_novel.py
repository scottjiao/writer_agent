"""Example: run the skeletal longform novel harness."""

from __future__ import annotations

import asyncio

from writer_agent import (
    LongformAgents,
    NovelProjectSpec,
    NovelWritingHarness,
    create_writer_agent_bundle,
)


async def main() -> None:
    agents = LongformAgents.from_mapping(await create_writer_agent_bundle())
    harness = NovelWritingHarness(agents, workspace_root="writing_workspace")
    project = NovelProjectSpec(
        title="Working Title",
        premise="A concise premise for the longform project.",
        chapter_count=20,
        target_words_per_chapter=3000,
        style_targets=[
            "learn prose rhythm and narrative distance from style/examples",
            "keep character logic explicit across chapters",
        ],
    )

    await harness.plan_project(project)
    await harness.learn_style(project)
    await harness.write_chapters(project, start=1, end=1, learn_style_first=False)


if __name__ == "__main__":
    asyncio.run(main())