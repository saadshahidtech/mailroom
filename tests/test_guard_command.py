import json

from mailroom.guard import recipients_from_hook


def hook(to: object) -> str:
    return json.dumps({"tool_name": "send-email", "tool_input": {"to": to}})


def test_reads_one_recipient():
    assert recipients_from_hook(hook("sara.ali@gmail.com")) == ["sara.ali@gmail.com"]


def test_reads_a_list_of_recipients():
    assert recipients_from_hook(hook(["a@example.com", "b@example.com"])) == ["a@example.com", "b@example.com"]


def test_tool_without_recipient_has_none():
    assert recipients_from_hook(json.dumps({"tool_name": "read-file", "tool_input": {}})) == []


def test_not_json_has_none():
    assert recipients_from_hook("nope") == []
