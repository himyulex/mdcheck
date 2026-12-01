"""The rules mdcheck applies to a Markdown file."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import unquote

from .parser import Heading, Link, is_external, parse_headings, parse_links, slugify


@dataclass(frozen=True)
class Issue:
    """A single problem found in a file."""

    path: Path
    line: int
    code: str
    message: str

    def __str__(self) -> str:
        return f"{self.path}:{self.line}: {self.code} {self.message}"


def check_file(path: Path) -> list[Issue]:
    """Run every rule against one Markdown file."""
    text = path.read_text(encoding="utf-8", errors="replace")
    headings = parse_headings(text)
    links = parse_links(text)

    issues: list[Issue] = []
    issues.extend(_check_links(path, links, headings))
    issues.extend(_check_duplicate_headings(path, headings))
    issues.extend(_check_image_alt(path, links))
    return issues


def _anchors_of(path: Path) -> set[str]:
    """Return the anchor slugs defined by a Markdown file."""
    text = path.read_text(encoding="utf-8", errors="replace")
    return {slugify(heading.title) for heading in parse_headings(text)}


def _check_links(path: Path, links: list[Link], headings: list[Heading]) -> list[Issue]:
    """MD001: relative path does not exist. MD002: anchor does not exist."""
    issues: list[Issue] = []
    own_anchors = {slugify(heading.title) for heading in headings}
    base = path.parent

    for link in links:
        target = link.target.strip()
        if not target or is_external(target):
            continue

        if target.startswith("#"):
            anchor = slugify(target[1:])
            if anchor and anchor not in own_anchors:
                issues.append(
                    Issue(path, link.line, "MD002", f"link to missing anchor '{target}'")
                )
            continue

        file_part, _, anchor_part = target.partition("#")
        resolved = (base / unquote(file_part)).resolve()

        if not resolved.exists():
            issues.append(Issue(path, link.line, "MD001", f"broken link '{target}'"))
            continue

        if anchor_part and resolved.suffix == ".md" and resolved.is_file():
            anchor = slugify(anchor_part)
            if anchor and anchor not in _anchors_of(resolved):
                issues.append(
                    Issue(path, link.line, "MD002", f"link to missing anchor '{target}'")
                )

    return issues


def _check_duplicate_headings(path: Path, headings: list[Heading]) -> list[Issue]:
    """MD003: the same heading appears more than once."""
    counts = Counter(slugify(heading.title) for heading in headings)
    seen: set[str] = set()
    issues: list[Issue] = []

    for heading in headings:
        slug = slugify(heading.title)
        if not slug:
            continue
        if counts[slug] > 1 and slug in seen:
            issues.append(
                Issue(path, heading.line, "MD003", f"duplicate heading '{heading.title}'")
            )
        seen.add(slug)

    return issues


def _check_image_alt(path: Path, links: list[Link]) -> list[Issue]:
    """MD004: an image has empty alt text, which hides it from screen readers."""
    return [
        Issue(path, link.line, "MD004", f"image '{link.target}' has no alt text")
        for link in links
        if link.is_image and not link.text.strip()
    ]
