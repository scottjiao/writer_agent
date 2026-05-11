from writer_agent.prompting import render_prompt


def test_render_prompt_replaces_placeholders() -> None:
    rendered = render_prompt(
        "draft_chapter.md",
        project="Title: Test",
        chapter_number=1,
        target_words=1000,
        workspace_layout="Workspace root: writing_workspace",
    )

    assert "Title: Test" in rendered
    assert "{{project}}" not in rendered
