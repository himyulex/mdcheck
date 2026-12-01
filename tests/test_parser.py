from mdcheck.parser import parse_headings, parse_links, slugify


def test_slugify_matches_github_style():
    assert slugify("Hello, World!") == "hello-world"
    assert slugify("Tools & Tips") == "tools--tips"
    assert slugify("  Padded Title  ") == "padded-title"
    assert slugify("already-hyphenated") == "already-hyphenated"


def test_parse_links_finds_links_and_images():
    text = "See [docs](docs/guide.md) and ![logo](img/logo.png).\n"
    links = parse_links(text)

    assert [(l.target, l.text, l.is_image, l.line) for l in links] == [
        ("docs/guide.md", "docs", False, 1),
        ("img/logo.png", "logo", True, 1),
    ]


def test_parse_links_ignores_fenced_code():
    text = "```\n[nope](missing.md)\n```\n[yes](real.md)\n"
    links = parse_links(text)

    assert [l.target for l in links] == ["real.md"]
    assert links[0].line == 4


def test_parse_links_ignores_inline_code():
    text = "Write `[x](missing.md)` like this, or [real](real.md).\n"

    assert [l.target for l in parse_links(text)] == ["real.md"]


def test_parse_links_accepts_optional_title():
    links = parse_links('[a](page.md "A title")\n')

    assert [l.target for l in links] == ["page.md"]


def test_parse_headings_levels_and_lines():
    text = "# One\n\ntext\n\n## Two\n"
    headings = parse_headings(text)

    assert [(h.level, h.title, h.line) for h in headings] == [
        (1, "One", 1),
        (2, "Two", 5),
    ]


def test_parse_headings_strips_closing_hashes_but_keeps_csharp():
    headings = parse_headings("## Closed ##\n# C#\n")

    assert [h.title for h in headings] == ["Closed", "C#"]


def test_parse_headings_ignores_fenced_code():
    text = "```\n# not a heading\n```\n# Real\n"

    assert [h.title for h in parse_headings(text)] == ["Real"]
