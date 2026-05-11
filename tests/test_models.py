from writer_agent.models import NovelProjectSpec


def test_novel_project_prompt_block_includes_longform_defaults() -> None:
    project = NovelProjectSpec(title="Novel", premise="A person changes.")

    block = project.to_prompt_block()

    assert "Chapter count: 20" in block
    assert "Target words per chapter: 3000" in block


def test_novel_project_from_dict_normalizes_list_fields() -> None:
    project = NovelProjectSpec.from_dict(
        {
            "title": "Novel",
            "premise": "A person changes.",
            "chapter_count": "12",
            "target_words_per_chapter": "1800",
            "style_targets": ["close interiority"],
            "protagonists": ["A"],
            "themes": ["memory"],
            "must_include": ["a letter"],
            "avoid": ["infodumps"],
            "notes": ["chapter by chapter"],
        }
    )

    assert project.chapter_count == 12
    assert project.target_words_per_chapter == 1800
    assert project.style_targets == ["close interiority"]
    assert project.must_include == ["a letter"]
