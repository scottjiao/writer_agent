import asyncio
import json

from agent_loop import LLMClient, LLMResponse, Message, Role
import writer_agent.main as writer_main


class FakeLLM(LLMClient):
    async def chat(self, messages, tools=None):
        return LLMResponse(message=Message(role=Role.ASSISTANT, content="ok"))


def test_create_writer_agent_registers_writer_subagent_tool(monkeypatch, tmp_path) -> None:
    config_path = tmp_path / "agent.json"
    config_path.write_text(
        json.dumps(
            {
                "model": {"model": "director-test"},
                "writer_subagent": {
                    "model": "writer-test",
                    "tool_name": "write_prose",
                    "description": "Draft literary prose.",
                },
                "compaction": {
                    "trigger_message_count": 12,
                    "keep_recent_messages": 4,
                    "summary_prompt": "Summarize history.",
                },
            }
        ),
        encoding="utf-8",
    )
    created_sections: list[str] = []

    def fake_create_llm(raw_config, *, dry_run=False, config_section="model"):
        created_sections.append(config_section)
        return FakeLLM()

    monkeypatch.setattr(writer_main, "create_llm", fake_create_llm)

    agent = asyncio.run(writer_main.create_writer_agent(config_path=config_path))

    asyncio.run(agent.router.startup())
    try:
        specs = {tool.name: tool for tool in agent.router.tool_specs}
    finally:
        asyncio.run(agent.router.shutdown())

    assert created_sections == ["model", "writer_subagent"]
    assert "write_prose" in specs
    assert specs["write_prose"].description == "Draft literary prose."
    assert agent.config.compaction is not None
    assert agent.config.compaction.trigger_message_count == 12
    assert agent.config.compaction.keep_recent_messages == 4
