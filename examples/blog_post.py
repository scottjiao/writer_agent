"""Example: write a blog post from a compact brief."""

from __future__ import annotations

import asyncio

from writer_agent import WritingBrief, WriterWorkflow, create_writer_agent


async def main() -> None:
    agent = await create_writer_agent()
    workflow = WriterWorkflow(agent)
    brief = WritingBrief(
        topic="How small teams should use AI writing tools",
        audience="startup founders and solo builders",
        goal="give practical guidance without hype",
        style="direct, specific, calm, useful",
        language="en-US",
        length="1200-1600 words",
        must_include=[
            "separate thinking from polishing",
            "keep a human editorial standard",
            "build reusable briefs and style notes",
        ],
        avoid=[
            "claiming AI replaces writers",
            "generic productivity slogans",
        ],
    )
    document = await workflow.write(brief, output_path="outputs/ai-writing-tools.md")
    print(document.final_markdown())


if __name__ == "__main__":
    asyncio.run(main())
