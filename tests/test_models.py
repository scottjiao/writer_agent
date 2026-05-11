from writer_agent.models import (
    DraftDocument,
    NovelProjectSpec,
    OutlineSection,
    WritingBrief,
    WritingOutline,
)


def test_brief_prompt_block_includes_constraints() -> None:
    brief = WritingBrief(
        topic="AI writing",
        must_include=["briefs"],
        avoid=["hype"],
        references=["notes.md"],
    )

    block = brief.to_prompt_block()

    assert "Topic: AI writing" in block
    assert "- briefs" in block
    assert "- hype" in block
    assert "- notes.md" in block


def test_outline_from_dict_accepts_sections() -> None:
    outline = WritingOutline.from_dict(
        {
            "title": "Working title",
            "thesis": "Central point",
            "sections": [
                {
                    "title": "Why it matters",
                    "purpose": "Motivate the reader",
                    "key_points": ["Point A"],
                    "target_words": 250,
                }
            ],
        }
    )

    assert outline.title == "Working title"
    assert outline.sections[0].target_words == 250


def test_draft_document_uses_outline_order() -> None:
    brief = WritingBrief(topic="Test")
    outline = WritingOutline(
        title="Title",
        sections=[OutlineSection("A"), OutlineSection("B")],
    )
    document = DraftDocument(brief=brief, outline=outline, sections={"B": "Second", "A": "First"})

    markdown = document.draft_markdown()

    assert markdown.index("## A") < markdown.index("## B")


def test_novel_project_prompt_block_includes_longform_defaults() -> None:
    project = NovelProjectSpec(title="Novel", premise="A person changes.")

    block = project.to_prompt_block()

    assert "Chapter count: 20" in block
    assert "Target words per chapter: 3000" in block
