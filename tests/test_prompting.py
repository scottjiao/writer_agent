from writer_agent.prompting import render_prompt


def test_render_prompt_replaces_placeholders() -> None:
    rendered = render_prompt("outline.md", brief="Topic: Test")

    assert "Topic: Test" in rendered
    assert "{{brief}}" not in rendered
