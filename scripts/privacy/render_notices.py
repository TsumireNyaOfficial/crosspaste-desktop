#!/usr/bin/env python3
"""Render THIRD_PARTY_NOTICES.md from compliance/dependencies.json.

The notice file is a build product of the inventory, not a hand-maintained
document: every dependency's declared license, with the attribution obligations
called out separately. ``--check`` re-renders in memory and compares against the
committed file so CI fails when a dependency is added without refreshing it.

Usage:
    python3 scripts/privacy/render_notices.py            # write the file
    python3 scripts/privacy/render_notices.py --check    # verify it is current
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
INVENTORY = REPO_ROOT / "compliance" / "dependencies.json"
OUTPUT = REPO_ROOT / "THIRD_PARTY_NOTICES.md"

# Licenses with an obligation that a license identifier alone does not satisfy.
ATTRIBUTION_REQUIRED = {
    "CC-BY-4.0": "Attribution required. The Font Awesome Free brand icons bundled with the "
    "icon pack remain under CC BY 4.0 and are attributed to Fonticons, Inc.",
    "GPL-3.0-only": "Copyleft. Used here only as one option of a dual-licensed dependency; "
    "the permissive option is the one distributed.",
    "LGPL-3.0-or-later": "Weak copyleft. Distributed as an unmodified library; relinking must remain possible.",
    "LGPL-2.1-or-later": "Weak copyleft. Distributed as an unmodified library; relinking must remain possible.",
    "EPL-1.0": "Weak copyleft with a patent grant. Distributed unmodified.",
}


def render(payload: dict) -> str:
    deps = payload["dependencies"]
    by_license: dict[str, list[dict]] = {}
    for dep in deps:
        for license_entry in dep["licenses"]:
            by_license.setdefault(license_entry["spdx"], []).append(dep)

    lines: list[str] = []
    lines.append("# Third-party notices")
    lines.append("")
    lines.append(
        "CrossPaste is distributed under the GNU Affero General Public License v3.0 "
        "(see [LICENSE](LICENSE)). It links the third-party components below."
    )
    lines.append("")
    lines.append(
        "This file is generated from `compliance/dependencies.json` by "
        "`scripts/privacy/render_notices.py`; do not edit it by hand. "
        "Refresh it with `python3 scripts/privacy/collect_dependencies.py && "
        "python3 scripts/privacy/render_notices.py`."
    )
    lines.append("")
    lines.append(f"Direct dependencies inventoried: **{payload['counts']['total']}**.")
    lines.append("")

    lines.append("## License summary")
    lines.append("")
    lines.append("| SPDX license | Dependencies |")
    lines.append("|---|---|")
    for spdx in sorted(by_license, key=lambda key: (-len(by_license[key]), key)):
        lines.append(f"| `{spdx}` | {len(by_license[spdx])} |")
    lines.append("")

    obligations = {spdx: text for spdx, text in ATTRIBUTION_REQUIRED.items() if spdx in by_license}
    if obligations:
        lines.append("## Obligations beyond the license text")
        lines.append("")
        for spdx, text in obligations.items():
            lines.append(f"- **{spdx}** — {text}")
        lines.append("")

    lines.append("## Components")
    lines.append("")
    for spdx in sorted(by_license, key=lambda key: (-len(by_license[key]), key)):
        lines.append(f"### {spdx}")
        lines.append("")
        lines.append("| Module | Version | Declared as |")
        lines.append("|---|---|---|")
        for dep in sorted(by_license[spdx], key=lambda item: item["module"]):
            declared = ", ".join(
                entry["name"] for entry in dep["licenses"] if entry["spdx"] == spdx
            )
            lines.append(f"| `{dep['module']}` | {dep.get('version') or 'managed'} | {declared} |")
        lines.append("")

    lines.append("## Full license texts")
    lines.append("")
    lines.append(
        "Each dependency's license text is shipped with its artifact and is available from the "
        "upstream project or from Maven Central. Obligations that require reproduction of the "
        "text in binary distributions are covered by the packaged `LICENSES.chromium.html`-style "
        "bundle assembled by the release workflow."
    )
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify the committed file is current")
    args = parser.parse_args()

    if not INVENTORY.is_file():
        print(f"::error::missing {INVENTORY}", file=sys.stderr)
        return 1
    rendered = render(json.loads(INVENTORY.read_text(encoding="utf-8")))

    if args.check:
        if not OUTPUT.is_file():
            print(f"::error::{OUTPUT.name} is missing; run scripts/privacy/render_notices.py")
            return 1
        # Compare with normalised newlines: a Windows checkout (core.autocrlf) has
        # CRLF in the working copy while the blob is LF, and that is not drift.
        current = OUTPUT.read_text(encoding="utf-8").replace("\r\n", "\n")
        if current != rendered:
            print(
                "::error::THIRD_PARTY_NOTICES.md is stale; "
                "run scripts/privacy/render_notices.py and commit the result"
            )
            return 1
        print("third-party notices are current")
        return 0

    OUTPUT.write_text(rendered, encoding="utf-8")
    print(f"wrote {OUTPUT.relative_to(REPO_ROOT)} ({len(rendered.splitlines())} lines)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
