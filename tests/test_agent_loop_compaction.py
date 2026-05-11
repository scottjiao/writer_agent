import asyncio
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "agent_loop"))

from agent_loop import AgentConfig, LLMClient, LLMResponse, Message, Role
from agent_loop.core.compaction import ContextCompactor
from agent_loop.core.context import Context
from agent_loop.core.types import CompactionConfig


class SummaryLLM(LLMClient):
    def __init__(self, summary: str = "Older conversation summary.") -> None:
        self.summary = summary
        self.calls: list[list[Message]] = []

    async def chat(self, messages, tools=None):
        self.calls.append(messages)
        return LLMResponse(message=Message(role=Role.ASSISTANT, content=self.summary))


def test_context_compactor_replaces_older_messages_with_summary() -> None:
    llm = SummaryLLM()
    context = Context(AgentConfig())
    for index in range(6):
        context.add_user(f"user {index}")
        context.add_assistant(Message(role=Role.ASSISTANT, content=f"assistant {index}"))

    compactor = ContextCompactor(
        llm,
        CompactionConfig(
            trigger_message_count=10,
            keep_recent_messages=4,
            summary_prompt="Summarize old history.",
        ),
    )

    asyncio.run(compactor.compact_if_needed(context))

    messages = context.messages
    assert len(messages) == 5
    assert messages[0].role == Role.USER
    assert messages[0].content == "[Compacted conversation memory]\nOlder conversation summary."
    assert [message.content for message in messages[1:]] == [
        "user 4",
        "assistant 4",
        "user 5",
        "assistant 5",
    ]
    assert "user 0" in llm.calls[0][1].content
    assert "assistant 3" in llm.calls[0][1].content
    assert "user 4" not in llm.calls[0][1].content


def test_context_compactor_skips_when_below_threshold() -> None:
    llm = SummaryLLM()
    context = Context(AgentConfig())
    context.add_user("short conversation")

    compactor = ContextCompactor(
        llm,
        CompactionConfig(trigger_message_count=10, keep_recent_messages=4),
    )

    asyncio.run(compactor.compact_if_needed(context))

    assert context.messages == [Message(role=Role.USER, content="short conversation")]
    assert llm.calls == []
