"""Parsing helpers for Markdown files.

Deliberately small: mdcheck only needs inline links, images and ATX headings.
It does not try to be a CommonMark implementation, and it never touches the
network.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterator

# [text](target) and ![alt](target), optionally followed by a "title".
_INLINE_LINK_RE = re.compile(r"(!?)\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")

# An ATX heading: one to six #, whitespace, the title, then an optional
# closing run of # that must be preceded by whitespace ("# C#" keeps its "#").
_HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)(?:\s+#+)?\s*$")

# A fenced code block delimiter; we skip everything between a pair of these.
_FENCE_RE = re.compile(r"^\s*(```|~~~)")

# Inline code spans, which may legitimately contain link-like text.
_INLINE_CODE_RE = re.compile(r"`[^`]*`")

# Characters GitHub drops from an anchor slug (everything but word chars,
# whitespace and hyphens).
_SLUG_STRIP_RE = re.compile(r"[^\w\s-]", re.UNICODE)

# Targets that are not relative paths and can never be resolved locally.
_EXTERNAL_PREFIXES = ("http://", "https://", "mailto:", "tel:", "ftp://", "//")


@dataclass(frozen=True)
class Link:
    """An inline link or image found in a Markdown document."""

    target: str
    text: str
    line: int
    is_image: bool


@dataclass(frozen=True)
class Heading:
    """An ATX heading found in a Markdown document."""

    level: int
    title: str
    line: int


def is_external(target: str) -> bool:
    """Return True when a link target points outside the repository."""
    return target.startswith(_EXTERNAL_PREFIXES)


def slugify(title: str) -> str:
    """Turn a heading title into the anchor GitHub would generate for it.

    GitHub lowercases the title, drops punctuation and turns each space into a
    hyphen, so "Tools & Tips" becomes "tools--tips".
    """
    text = title.strip().lower()
    text = _SLUG_STRIP_RE.sub("", text)
    return re.sub(r"\s", "-", text)


def _content_lines(text: str) -> Iterator[tuple[int, str]]:
    """Yield (line number, line) pairs, skipping fenced code blocks."""
    in_fence = False
    for lineno, line in enumerate(text.splitlines(), start=1):
        if _FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        yield lineno, line


def _blank_inline_code(line: str) -> str:
    """Replace inline code spans with spaces so their contents are ignored."""
    return _INLINE_CODE_RE.sub(lambda match: " " * len(match.group(0)), line)


def parse_links(text: str) -> list[Link]:
    """Collect every inline link and image in ``text``."""
    links: list[Link] = []
    for lineno, line in _content_lines(text):
        for match in _INLINE_LINK_RE.finditer(_blank_inline_code(line)):
            bang, label, target = match.group(1), match.group(2), match.group(3)
            links.append(
                Link(target=target, text=label, line=lineno, is_image=bang == "!")
            )
    return links


def parse_headings(text: str) -> list[Heading]:
    """Collect every ATX heading in ``text``."""
    headings: list[Heading] = []
    for lineno, line in _content_lines(text):
        match = _HEADING_RE.match(line)
        if match:
            headings.append(
                Heading(level=len(match.group(1)), title=match.group(2), line=lineno)
            )
    return headings
