"""Example: run the longform agent with a writer subagent tool."""

from __future__ import annotations

import asyncio

from writer_agent import NovelProjectSpec, create_writer_agent


async def main() -> None:
    agent = await create_writer_agent()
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

    result = await agent.run(
        "\n\n".join(
            [
                "Initialize the longform workspace, build the project plan, "
                "learn the style profile if examples exist, then draft chapter 1.",
                "Use the write_prose subagent tool for the actual chapter prose.",
                project.to_prompt_block(),
            ]
        )
    )
    print(result)


if __name__ == "__main__":
    asyncio.run(main())
