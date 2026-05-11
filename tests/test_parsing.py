from writer_agent.parsing import extract_json_object


def test_extract_json_object_from_fence() -> None:
    text = '```json\n{"title": "A", "sections": []}\n```'

    assert extract_json_object(text) == {"title": "A", "sections": []}


def test_extract_json_object_returns_none_for_plain_text() -> None:
    assert extract_json_object("not json") is None
