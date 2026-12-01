from pathlib import Path

from mdcheck.rules import check_file


def write(directory: Path, name: str, content: str) -> Path:
    path = directory / name
    path.write_text(content, encoding="utf-8")
    return path


def codes(issues):
    return [issue.code for issue in issues]


def test_clean_file_has_no_issues(tmp_path):
    write(tmp_path, "other.md", "# Other\n")
    page = write(tmp_path, "page.md", "# Page\n\nSee [other](other.md).\n")

    assert check_file(page) == []


def test_broken_relative_link(tmp_path):
    page = write(tmp_path, "page.md", "[gone](missing.md)\n")

    issues = check_file(page)

    assert codes(issues) == ["MD001"]
    assert issues[0].line == 1
    assert "missing.md" in issues[0].message


def test_external_links_are_not_checked(tmp_path):
    page = write(
        tmp_path,
        "page.md",
        "[a](https://example.com) [b](mailto:me@example.com) [c](//cdn.example.com/x)\n",
    )

    assert check_file(page) == []


def test_percent_encoded_path_is_resolved(tmp_path):
    write(tmp_path, "my notes.md", "# Notes\n")
    page = write(tmp_path, "page.md", "[notes](my%20notes.md)\n")

    assert check_file(page) == []


def test_missing_anchor_in_same_file(tmp_path):
    page = write(tmp_path, "page.md", "# Intro\n\n[jump](#nope)\n")

    issues = check_file(page)

    assert codes(issues) == ["MD002"]
    assert issues[0].line == 3


def test_valid_anchor_in_same_file(tmp_path):
    page = write(tmp_path, "page.md", "# Hello World\n\n[jump](#hello-world)\n")

    assert check_file(page) == []


def test_anchor_in_other_file(tmp_path):
    write(tmp_path, "other.md", "# Setup Guide\n")
    good = write(tmp_path, "good.md", "[ok](other.md#setup-guide)\n")
    bad = write(tmp_path, "bad.md", "[no](other.md#nonexistent)\n")

    assert check_file(good) == []
    assert codes(check_file(bad)) == ["MD002"]


def test_duplicate_headings_reported_on_later_occurrence(tmp_path):
    page = write(tmp_path, "page.md", "# A\n\n## A\n\n## B\n")

    issues = check_file(page)

    assert codes(issues) == ["MD003"]
    assert issues[0].line == 3


def test_image_without_alt_text(tmp_path):
    (tmp_path / "pic.png").write_bytes(b"")
    page = write(tmp_path, "page.md", "![](pic.png)\n![logo](pic.png)\n")

    issues = check_file(page)

    assert codes(issues) == ["MD004"]
    assert issues[0].line == 1


def test_issue_string_format(tmp_path):
    page = write(tmp_path, "page.md", "[gone](missing.md)\n")

    text = str(check_file(page)[0])

    assert text.endswith(":1: MD001 broken link 'missing.md'")
