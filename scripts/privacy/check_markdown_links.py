#!/usr/bin/env python3
"""Markdown link and anchor checker for documentation.

Verifies that every relative link and image reference in a Markdown file
resolves on disk, and that in-document anchors match a real heading. External
``http(s)`` links are skipped on purpose: a CI gate that depends on third-party
uptime fails for reasons the contributor cannot fix. Use the scheduled link
workflow for those.

Usage:
    python3 scripts/privacy/check_markdown_links.py [--root PATH]
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlparse

SKIP_DIRS = {".git", "node_modules", "build", ".gradle", "dist", "__pycache__", ".idea", "jbr"}

LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
IMAGE_RE = re.compile(r"!\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
HTML_RE = re.compile(r"<(?:img|a)\s[^>]*(?:src|href)=\"([^\"]+)\"", re.IGNORECASE)
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")


def slugify(text: str) -> str:
    text = re.sub(r"`", "", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = text.strip().lower()
    text = re.sub(r"[^\w\u4e00-\u9fff\- ]", "", text)
    return re.sub(r"\s+", "-", text)


def headings(path: Path) -> set[str]:
    slugs: set[str] = set()
    in_code = False
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        match = HEADING_RE.match(line)
        if match:
            slugs.add(slugify(match.group(2)))
    return slugs


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args()
    root: Path = args.root

    problems: list[str] = []
    checked = 0
    cache: dict[Path, set[str]] = {}

    for path in root.rglob("*.md"):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        checked += 1
        text = path.read_text(encoding="utf-8", errors="ignore")
        targets = LINK_RE.findall(text) + IMAGE_RE.findall(text) + HTML_RE.findall(text)
        for target in targets:
            target = target.strip()
            if not target or target.startswith(("http://", "https://", "mailto:", "tel:", "data:")):
                continue
            parsed = urlparse(target)
            file_part = unquote(parsed.path)
            anchor = parsed.fragment
            if file_part:
                resolved = (path.parent / file_part).resolve()
                try:
                    resolved.relative_to(root.resolve())
                except ValueError:
                    problems.append(f"{path.relative_to(root).as_posix()}: link escapes the repository: {target}")
                    continue
                if not resolved.exists():
                    problems.append(f"{path.relative_to(root).as_posix()}: missing link target: {target}")
                    continue
                if anchor:
                    if resolved.suffix.lower() != ".md":
                        continue
                    if resolved not in cache:
                        cache[resolved] = headings(resolved)
                    if anchor.lower() not in {slug.lower() for slug in cache[resolved]}:
                        problems.append(
                            f"{path.relative_to(root).as_posix()}: unknown anchor '#{anchor}' in {target}"
                        )
            elif anchor:
                if path not in cache:
                    cache[path] = headings(path)
                if anchor.lower() not in {slug.lower() for slug in cache[path]}:
                    problems.append(f"{path.relative_to(root).as_posix()}: unknown anchor '#{anchor}'")

    for problem in problems:
        print(f"::error file={problem.split(':')[0]}::{problem}")
    print(f"checked {checked} Markdown files, {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
