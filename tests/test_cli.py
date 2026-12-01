import json

import pytest

from mdcheck.cli import find_markdown, main


@pytest.fixture
def clean_file(tmp_path):
    path = tmp_path / "clean.md"
    path.write_text("# Title\n\nNothing wrong here.\n", encoding="utf-8")
    return path


@pytest.fixture
def broken_file(tmp_path):
    path = tmp_path / "broken.md"
    path.write_text("# Title\n\n[gone](missing.md)\n", encoding="utf-8")
    return path


def test_exit_code_zero_when_clean(clean_file, capsys):
    assert main([str(clean_file)]) == 0
    assert "0 issue(s) in 1 file(s)" in capsys.readouterr().out


def test_exit_code_one_when_issues_found(broken_file, capsys):
    assert main([str(broken_file)]) == 1

    out = capsys.readouterr().out
    assert "MD001" in out
    assert "1 issue(s) in 1 file(s)" in out


def test_exit_code_two_for_missing_path(tmp_path, capsys):
    assert main([str(tmp_path / "nope.md")]) == 2
    assert "no such file or directory" in capsys.readouterr().err


def test_ignore_flag_suppresses_a_rule(broken_file, capsys):
    assert main([str(broken_file), "--ignore", "md001"]) == 0
    assert "0 issue(s)" in capsys.readouterr().out


def test_json_output(broken_file, capsys):
    assert main([str(broken_file), "--format", "json"]) == 1

    payload = json.loads(capsys.readouterr().out)
    assert payload["files_checked"] == 1
    assert payload["issue_count"] == 1
    assert payload["issues"][0]["code"] == "MD001"
    assert payload["issues"][0]["line"] == 3


def test_directories_are_searched_recursively(tmp_path, capsys):
    nested = tmp_path / "docs" / "deep"
    nested.mkdir(parents=True)
    (nested / "page.md").write_text("[gone](missing.md)\n", encoding="utf-8")
    (tmp_path / "top.md").write_text("# Top\n", encoding="utf-8")

    assert main([str(tmp_path)]) == 1
    assert "2 file(s)" in capsys.readouterr().out


def test_find_markdown_deduplicates(clean_file, tmp_path):
    files = find_markdown([str(clean_file), str(tmp_path)])

    assert len(files) == 1
