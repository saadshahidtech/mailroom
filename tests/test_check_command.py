import pytest

from mailroom.commands import main


def test_check_on_a_missing_file_is_one_sentence_and_exit_2(capsys: pytest.CaptureFixture[str]):
    with pytest.raises(SystemExit) as stop:
        main(["check", "issues/does-not-exist.md"])
    assert stop.value.code == 2
    assert "does not exist" in capsys.readouterr().out
