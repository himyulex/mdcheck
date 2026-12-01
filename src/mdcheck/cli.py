"""Command line interface for mdcheck."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Sequence

from . import __version__
from .rules import Issue, check_file


def find_markdown(paths: Sequence[str]) -> list[Path]:
    """Expand files and directories into a de-duplicated list of Markdown files."""
    files: list[Path] = []
    seen: set[Path] = set()

    for raw in paths:
        candidate = Path(raw)
        if candidate.is_dir():
            found = sorted(candidate.rglob("*.md"))
        elif candidate.is_file():
            found = [candidate]
        else:
            raise FileNotFoundError(raw)

        for path in found:
            key = path.resolve()
            if key not in seen:
                seen.add(key)
                files.append(path)

    return files


def format_text(issues: list[Issue], file_count: int) -> str:
    """Render issues as one line each, followed by a summary."""
    lines = [str(issue) for issue in issues]
    if lines:
        lines.append("")
    lines.append(f"{len(issues)} issue(s) in {file_count} file(s)")
    return "\n".join(lines)


def format_json(issues: list[Issue], file_count: int) -> str:
    """Render issues as a JSON document."""
    payload = {
        "files_checked": file_count,
        "issue_count": len(issues),
        "issues": [
            {
                "path": str(issue.path),
                "line": issue.line,
                "code": issue.code,
                "message": issue.message,
            }
            for issue in issues
        ],
    }
    return json.dumps(payload, indent=2)


def main(argv: Sequence[str] | None = None) -> int:
    """Entry point. Returns 0 when clean, 1 when issues are found, 2 on error."""
    parser = argparse.ArgumentParser(
        prog="mdcheck",
        description=(
            "Check Markdown files for broken relative links, missing anchors, "
            "duplicate headings and images without alt text."
        ),
    )
    parser.add_argument("paths", nargs="+", metavar="PATH", help="files or directories to check")
    parser.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        help="output format (default: text)",
    )
    parser.add_argument(
        "--ignore",
        action="append",
        default=[],
        metavar="CODE",
        help="ignore a rule code such as MD003; may be repeated",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    args = parser.parse_args(argv)

    try:
        files = find_markdown(args.paths)
    except FileNotFoundError as exc:
        print(f"mdcheck: no such file or directory: {exc}", file=sys.stderr)
        return 2

    ignored = {code.upper() for code in args.ignore}
    issues: list[Issue] = []
    for path in files:
        issues.extend(issue for issue in check_file(path) if issue.code not in ignored)

    output = (
        format_json(issues, len(files))
        if args.format == "json"
        else format_text(issues, len(files))
    )
    print(output)
    return 1 if issues else 0
