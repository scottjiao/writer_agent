"""Command-line entry point for writer-agent."""

from __future__ import annotations

import argparse
import asyncio

from writer_agent.main import create_writer_agent
from writer_agent.models import WritingBrief
from writer_agent.workflow import WriterWorkflow


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run the writer-agent workflow.")
    parser.add_argument("topic", help="Writing topic or working title.")
    parser.add_argument("--audience", default="general readers")
    parser.add_argument("--goal", default="explain the topic clearly and usefully")
    parser.add_argument("--style", default="clear, concrete, thoughtful")
    parser.add_argument("--language", default="zh-CN")
    parser.add_argument("--length", default=None)
    parser.add_argument("--include", dest="must_include", action="append", default=[])
    parser.add_argument("--avoid", action="append", default=[])
    parser.add_argument("--reference", dest="references", action="append", default=[])
    parser.add_argument("--note", dest="notes", action="append", default=[])
    parser.add_argument("--output", default="outputs/draft.md")
    parser.add_argument("--dry-run", action="store_true")
    return parser


async def _run(args: argparse.Namespace) -> None:
    agent = await create_writer_agent(dry_run=args.dry_run)
    workflow = WriterWorkflow(agent)
    brief = WritingBrief(
        topic=args.topic,
        audience=args.audience,
        goal=args.goal,
        style=args.style,
        language=args.language,
        length=args.length,
        must_include=args.must_include,
        avoid=args.avoid,
        references=args.references,
        notes=args.notes,
    )
    document = await workflow.write(brief, output_path=args.output)
    print(document.final_markdown())
    print(f"\nSaved final draft to {args.output}")


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    asyncio.run(_run(args))


if __name__ == "__main__":
    main()
