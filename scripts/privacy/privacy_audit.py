#!/usr/bin/env python3
"""Privacy audit gate: network egress, log leakage, and credential material.

Three independent checks run over the shipped sources; each one answers a
question a reviewer cannot answer reliably by hand on every pull request:

1. **Egress** — every literal host mentioned in shipped code must be declared in
   ``compliance/egress-allowlist.json``. Adding a new endpoint therefore needs a
   reviewer to write down what it receives, when it fires, and how a user turns
   it off. Hosts that only appear in documentation comments live under
   ``documentationOnly`` and are reported separately, never silently ignored.
2. **Log leakage** — a logger that interpolates a clipboard-carrying object
   (``PasteData``, ``PasteCollection``, ``...content``) writes the user's
   clipboard into ``crosspaste.log``. Debug mode exists precisely so users can
   attach that file to an issue, which makes the leak reachable in practice.
3. **Credentials** — provider token shapes and private-key blocks must never be
   committed; GitHub's own secret scanning is not a substitute for a gate that
   runs on every fork.

Stdlib only, no network. Exits non-zero on any violation.

Usage:
    python3 scripts/privacy/privacy_audit.py [--summary PATH] [--root PATH]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
ALLOWLIST = REPO_ROOT / "compliance" / "egress-allowlist.json"

HOST_RE = re.compile(r"https?://([A-Za-z0-9][A-Za-z0-9.\-]*\.[A-Za-z]{2,})")

# Interpolating a whole clipboard-carrying object into a log line writes the
# user's clipboard to disk. Field access (``${pasteData.id}``) is fine: the id,
# type and size are metadata, so the pattern stops before a following dot.
LOG_LEAK_RE = re.compile(
    r"logger\.(?:trace|debug|info|warn|error)\s*(?:\([^)]*\))?\s*\{[^}]*"
    r"\$\{?\s*(?:pasteData|pasteCollection|pasteAppearItem)\b\}?(?!\s*\.)"
    r"|\$\{?\s*(?:rawContent|pasteSearchContent|paste\.content)\s*\}?",
    re.IGNORECASE,
)

SECRET_PATTERNS = [
    (re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"), "GitHub token"),
    (re.compile(r"github_pat_[A-Za-z0-9_]{20,}"), "GitHub fine-grained token"),
    (re.compile(r"AKIA[0-9A-Z]{16}"), "AWS access key id"),
    (re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}"), "Slack token"),
    (re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY-----"), "private key block"),
    (re.compile(r"sk-[A-Za-z0-9]{32,}"), "generic API secret key"),
]

SKIP_DIRS = {".git", "node_modules", "build", ".gradle", "dist", "__pycache__", ".idea"}


def iter_source_files(allowlist: dict) -> list[Path]:
    roots = allowlist.get("scan", {}).get("roots", [])
    extensions = set(allowlist.get("scan", {}).get("extensions", [".kt"]))
    files: list[Path] = []
    for root in roots:
        base = REPO_ROOT / root
        if not base.exists():
            continue
        for path in base.rglob("*"):
            if not path.is_file() or path.suffix not in extensions:
                continue
            if any(part in SKIP_DIRS for part in path.parts):
                continue
            lowered = path.name.lower()
            if "test" in lowered or "\\test\\" in str(path).lower() or "/test/" in str(path).lower():
                continue
            files.append(path)
    return files


def check_egress(allowlist: dict) -> tuple[list[str], list[str], list[str]]:
    hosts = allowlist.get("hosts", {})
    documented = allowlist.get("documentationOnly", {})
    unknown: list[str] = []
    seen: dict[str, list[str]] = {}
    documented_hits: dict[str, list[str]] = {}

    for path in iter_source_files(allowlist):
        rel = path.relative_to(REPO_ROOT).as_posix()
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for line_no, line in enumerate(text.splitlines(), start=1):
            for match in HOST_RE.finditer(line):
                host = match.group(1).lower()
                if host in ("localhost", "127.0.0.1") or host.startswith("127."):
                    continue
                location = f"{rel}:{line_no}"
                if host in hosts:
                    seen.setdefault(host, []).append(location)
                elif host in documented:
                    documented_hits.setdefault(host, []).append(location)
                else:
                    unknown.append(f"{host} at {location}")

    declared_but_unused = [host for host in hosts if host not in seen]
    unused_documented = [host for host in documented_hits if host not in documented]
    return sorted(set(unknown)), declared_but_unused, sorted(set(unused_documented))


def check_log_leaks() -> list[str]:
    violations: list[str] = []
    for path in REPO_ROOT.glob("**/*.kt"):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if "test" in path.name.lower():
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for line_no, line in enumerate(text.splitlines(), start=1):
            if LOG_LEAK_RE.search(line):
                rel = path.relative_to(REPO_ROOT).as_posix()
                violations.append(f"{rel}:{line_no}: {line.strip()}")
    return violations


def check_secrets() -> list[str]:
    violations: list[str] = []
    for path in REPO_ROOT.glob("**/*"):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.stat().st_size > 2_000_000:
            continue
        if path.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp", ".gif", ".ico", ".jar", ".zip", ".dll", ".exe"}:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for pattern, label in SECRET_PATTERNS:
            for match in pattern.finditer(text):
                rel = path.relative_to(REPO_ROOT).as_posix()
                line_no = text[: match.start()].count("\n") + 1
                violations.append(f"{rel}:{line_no}: possible {label}")
    return violations


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--summary", type=Path, help="write a Markdown summary here")
    parser.add_argument("--root", type=Path, default=REPO_ROOT, help=argparse.SUPPRESS)
    args = parser.parse_args()

    if not ALLOWLIST.is_file():
        print(f"::error::missing {ALLOWLIST}", file=sys.stderr)
        return 1
    allowlist = json.loads(ALLOWLIST.read_text(encoding="utf-8"))

    unknown_hosts, unused_declared, unused_documented = check_egress(allowlist)
    log_leaks = check_log_leaks()
    secrets = check_secrets()

    lines = ["# Privacy audit", ""]
    lines.append(f"- declared egress hosts: **{len(allowlist.get('hosts', {}))}**")
    lines.append(f"- undocumented egress hosts: **{len(unknown_hosts)}**")
    lines.append(f"- clipboard-in-log violations: **{len(log_leaks)}**")
    lines.append(f"- credential material findings: **{len(secrets)}**")
    lines.append("")

    problems: list[str] = []
    for item in unknown_hosts:
        problems.append(f"undeclared egress host: {item}")
    for item in log_leaks:
        problems.append(f"clipboard content reachable from a log line: {item}")
    for item in secrets:
        problems.append(f"credential material: {item}")

    for item in problems:
        print(f"::error::{item}")
        lines.append(f"- ❌ {item}")
    for host in unused_declared:
        warning = f"allowlist entry never matched in source: {host}"
        print(f"::warning::{warning}")
        lines.append(f"- ⚠️ {warning}")
    for host in unused_documented:
        warning = f"documentationOnly entry not used: {host}"
        print(f"::warning::{warning}")
        lines.append(f"- ⚠️ {warning}")

    if args.summary:
        args.summary.write_text("\n".join(lines) + "\n", encoding="utf-8")

    if problems:
        print(f"\nprivacy audit FAILED ({len(problems)} problem(s))")
        return 1
    print("privacy audit passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
