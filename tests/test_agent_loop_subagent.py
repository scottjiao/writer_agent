import asyncio
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "agent_loop"))

from agent_loop import LLMClient, LLMResponse, Message, Role
from agent_loop.tools.subagent import SubagentSpec, SubagentToolProvider


class FakeLLM(LLMClient):
    def __init__(self, content: str = "subagent result") -> None:
        self.content = content
        self.calls: list[list[Message]] = []

    async def chat(self, messages, tools=None):
        self.calls.append(messages)
        return LLMResponse(message=Message(role=Role.ASSISTANT, content=self.content))


def test_subagent_provider_exposes_llm_backed_tool_schema() -> None:
    provider = SubagentToolProvider(
        [
            SubagentSpec(
                name="write_prose",
                description="Draft prose from a focused writing request.",
                llm=FakeLLM(),
                system_prompt="You are a prose writer.",
            )
        ]
    )

    tools = asyncio.run(provider.list_tools())

    assert len(tools) == 1
    assert tools[0].name == "write_prose"
    assert tools[0].provider_id == "subagents"
    assert tools[0].parameters["required"] == ["task"]
    assert set(tools[0].parameters["properties"]) == {
        "task",
        "context",
        "constraints",
        "expected_output",
    }


def test_subagent_provider_calls_llm_with_task_context_and_constraints() -> None:
    llm = FakeLLM("chapter draft")
    provider = SubagentToolProvider(
        [
            SubagentSpec(
                name="write_prose",
                description="Draft prose from a focused writing request.",
                llm=llm,
                system_prompt="You are a prose writer.",
            )
        ]
    )

    result = asyncio.run(
        provider.call_tool(
            "write_prose",
            {
                "task": "Draft chapter 1.",
                "context": "The protagonist returns home.",
                "constraints": "Use close third person.",
                "expected_output": "Markdown prose.",
            },
        )
    )

    assert result == "chapter draft"
    assert llm.calls[0][0] == Message(role=Role.SYSTEM, content="You are a prose writer.")
    assert "Task:\nDraft chapter 1." in llm.calls[0][1].content
    assert "Context:\nThe protagonist returns home." in llm.calls[0][1].content
    assert "Constraints:\nUse close third person." in llm.calls[0][1].content
    assert "Expected output:\nMarkdown prose." in llm.calls[0][1].content
