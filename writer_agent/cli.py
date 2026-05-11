"""Command-line entry point for writer-agent."""

from __future__ import annotations

import argparse
import asyncio
import os

from writer_agent.main import create_writer_agent


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run the longform writer agent.")
    parser.add_argument("request", help="Instruction for the supervising writing agent.")
    parser.add_argument("--workspace", default=None, help="Root directory exposed to file tools.")
    parser.add_argument("--dry-run", action="store_true")
    return parser


async def _run(args: argparse.Namespace) -> None:
    if args.workspace:
        os.environ["WRITER_AGENT_WORKSPACE"] = args.workspace
    agent = await create_writer_agent(dry_run=args.dry_run)
    print(await agent.run(args.request))


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    asyncio.run(_run(args))


if __name__ == "__main__":
    main()
