#!/usr/bin/env python3
"""Collect the declared license metadata of every direct dependency.

Reads ``gradle/libs.versions.toml``, resolves each library to a Maven
coordinates triple, downloads the artifact's POM from Maven Central and keeps
the ``<licenses>`` block.  The result is written to ``compliance/dependencies.json``
and is the source of truth consumed by ``check_dependencies.py`` in CI.

Network access is required to refresh the inventory; the committed JSON is what
CI reads, so a flaky network can never fail a build.

Usage:
    python3 scripts/privacy/collect_dependencies.py [--offline] [--out PATH]
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import re
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
CATALOG = REPO_ROOT / "gradle" / "libs.versions.toml"
DEFAULT_OUT = REPO_ROOT / "compliance" / "dependencies.json"
MAVEN_CENTRAL = "https://repo1.maven.org/maven2"
POM_NS = "{http://maven.apache.org/POM/4.0.0}"

# Licenses that are not machine-readable from the published POM: either the
# `<licenses>` block lives only in an inherited parent POM that Central does not
# serve for the artifact, or the artifact bundles third-party assets whose terms
# come from a separate file. Each entry cites where the claim comes from so a
# reviewer can re-check it instead of trusting this file.
OVERRIDES: dict[str, dict[str, object]] = {
    "com.composables:icons-font-awesome-brands-cmp": {
        "licenses": [{"name": "CC-BY-4.0", "url": "https://fontawesome.com/license/free"}],
        "note": "Bundles Font Awesome Free brand icons; icons are CC BY 4.0, generator code is MIT.",
    },
    "com.twelvemonkeys.imageio:imageio-core": {
        "licenses": [{"name": "BSD-3-Clause", "url": "https://github.com/haraldk/TwelveMonkeys/blob/master/LICENSE"}],
        "note": "License lives in the TwelveMonkeys parent POM, not the module POM.",
    },
    "com.twelvemonkeys.imageio:imageio-jpeg": {
        "licenses": [{"name": "BSD-3-Clause", "url": "https://github.com/haraldk/TwelveMonkeys/blob/master/LICENSE"}],
        "note": "License lives in the TwelveMonkeys parent POM, not the module POM.",
    },
    "com.github.hypfvieh:dbus-java-core": {
        "licenses": [{"name": "MIT", "url": "https://github.com/hypfvieh/dbus-java/blob/master/LICENSE"}],
        "note": "Module POM declares no <licenses>; upstream LICENSE is MIT.",
    },
    "com.github.hypfvieh:dbus-java-transport-native-unixsocket": {
        "licenses": [{"name": "MIT", "url": "https://github.com/hypfvieh/dbus-java/blob/master/LICENSE"}],
        "note": "Module POM declares no <licenses>; upstream LICENSE is MIT.",
    },
    "ch.qos.logback:logback-classic": {
        "licenses": [
            {"name": "EPL-1.0", "url": "https://www.eclipse.org/legal/epl-v10.html"},
            {"name": "LGPL-2.1-only", "url": "https://www.gnu.org/licenses/old-licenses/lgpl-2.1.html"},
        ],
        "note": "Dual-licensed under the Eclipse Public License 1.0 or the LGPL 2.1.",
    },
    "org.bytedeco:tesseract-platform": {
        "licenses": [{"name": "Apache-2.0", "url": "https://github.com/bytedeco/javacpp-presets"}],
        "note": "JavaCPP preset; additionally bundles Tesseract (Apache-2.0) and Leptonica (BSD-2-Clause) natives.",
    },
    "com.google.zxing:core": {
        "licenses": [{"name": "Apache-2.0", "url": "https://github.com/zxing/zxing/blob/master/LICENSE"}],
        "note": "Module POM declares no <licenses>; upstream LICENSE is Apache-2.0.",
    },
}


def parse_catalog(path: Path) -> tuple[dict[str, str], list[dict[str, str]]]:
    """Return (versions, libraries) from the Gradle version catalog."""
    versions: dict[str, str] = {}
    libraries: list[dict[str, str]] = []
    section = ""
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        if line.startswith("[") and line.endswith("]"):
            section = line[1:-1]
            continue
        m = re.match(r'^([A-Za-z0-9_.\-]+)\s*=\s*(.+)$', line)
        if not m:
            continue
        key, value = m.group(1), m.group(2)
        if section == "versions":
            versions[key] = value.strip().strip('"')
        elif section == "libraries":
            module = re.search(r'module\s*=\s*"([^"]+)"', value)
            if not module:
                continue  # file/bundle entries carry no Maven coordinates
            entry = {"alias": key, "module": module.group(1)}
            ref = re.search(r'version\.ref\s*=\s*"([^"]+)"', value)
            inline = re.search(r'version\s*=\s*"([^"]+)"', value)
            if ref:
                entry["version"] = versions.get(ref.group(1), "")
                entry["versionRef"] = ref.group(1)
            elif inline:
                entry["version"] = inline.group(1)
            else:
                entry["version"] = ""
                entry["versionRef"] = ""
            libraries.append(entry)
    return versions, libraries


def pom_url(module: str, version: str) -> str:
    group, artifact = module.split(":", 1)
    return f"{MAVEN_CENTRAL}/{group.replace('.', '/')}/{artifact}/{version}/{artifact}-{version}.pom"


def fetch_licenses(module: str, version: str, timeout: float = 20.0) -> list[dict[str, str]]:
    if not version:
        return []
    request = urllib.request.Request(
        pom_url(module, version),
        headers={"User-Agent": "crosspaste-compliance/1.0"},
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            body = response.read()
    except (urllib.error.URLError, TimeoutError, OSError):
        return []
    try:
        root = ET.fromstring(body)
    except ET.ParseError:
        return []
    # <project><licenses><license><name/>...
    licenses = []
    for licenses_node in root.iter(f"{POM_NS}licenses"):
        for license_node in licenses_node.iter(f"{POM_NS}license"):
            name = (license_node.findtext(f"{POM_NS}name") or "").strip()
            url = (license_node.findtext(f"{POM_NS}url") or "").strip()
            if name:
                licenses.append({"name": name, "url": url})
    # Parent POM inherited licenses are intentionally not followed: an
    # unresolved block means "not declared here", which the report surfaces.
    return licenses


def normalize_spdx(name: str) -> str:
    """Map the free-text ``<name>`` of a POM license to an SPDX identifier.

    Publishers spell the same license a dozen ways ("The Apache Software
    License, Version 2.0", "Apache 2", "Apache-2.0"); the report and the policy
    check need one spelling per license, so keep the raw name untouched in
    ``name`` and put the canonical id in ``spdx``.
    """
    lowered = name.lower()
    if "apache" in lowered:
        return "Apache-2.0"
    if "mit" in lowered:
        return "MIT"
    if "bsd" in lowered and "3" in lowered:
        return "BSD-3-Clause"
    if "bsd" in lowered and "2" in lowered:
        return "BSD-2-Clause"
    if "unicode" in lowered:
        return "Unicode-3.0"
    if "affero" in lowered or "agpl" in lowered:
        return "AGPL-3.0-only"
    if "lgpl" in lowered or "lesser general public" in lowered:
        if "3" in lowered:
            return "LGPL-3.0-or-later"
        return "LGPL-2.1-or-later"
    if "epl" in lowered or "eclipse public" in lowered:
        return "EPL-1.0"
    if "gpl" in lowered or "general public" in lowered:
        return "GPL-3.0-only"
    if "cc by" in lowered or "cc-by" in lowered or "creative commons attribution" in lowered:
        return "CC-BY-4.0"
    if "cddl" in lowered:
        return "CDDL-1.0"
    return "NOASSERTION"


def resolve(entry: dict[str, str]) -> dict[str, object]:
    module, version = entry["module"], entry.get("version", "")
    record: dict[str, object] = {
        "alias": entry["alias"],
        "module": module,
        "version": version,
    }
    if entry.get("versionRef"):
        record["versionRef"] = entry["versionRef"]
    override = OVERRIDES.get(module)
    if override:
        licenses = [dict(item, spdx=normalize_spdx(str(item["name"]))) for item in override["licenses"]]
        record["licenses"] = licenses
        record["note"] = override["note"]
        record["source"] = "curated"
        return record
    licenses = [dict(item, spdx=normalize_spdx(item["name"])) for item in fetch_licenses(module, version)]
    record["licenses"] = licenses
    record["source"] = "pom" if licenses else "unresolved"
    return record


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--offline", action="store_true", help="only re-emit the catalog, no network")
    parser.add_argument("--jobs", type=int, default=12)
    args = parser.parse_args()

    versions, libraries = parse_catalog(CATALOG)
    records: list[dict[str, object]] = []

    if args.offline:
        for entry in libraries:
            record: dict[str, object] = {
                "alias": entry["alias"],
                "module": entry["module"],
                "version": entry.get("version", ""),
                "licenses": [],
                "source": "unresolved",
            }
            records.append(record)
    else:
        proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
        if proxy:
            urllib.request.install_opener(
                urllib.request.build_opener(urllib.request.ProxyHandler({"https": proxy, "http": proxy}))
            )
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as pool:
            records = list(pool.map(resolve, libraries))

    unresolved = [r["module"] for r in records if r.get("source") == "unresolved"]
    payload = {
        "schema": 1,
        "generatedBy": "scripts/privacy/collect_dependencies.py",
        "catalog": "gradle/libs.versions.toml",
        "counts": {
            "total": len(records),
            "resolved": len(records) - len(unresolved),
            "unresolved": len(unresolved),
        },
        "dependencies": sorted(records, key=lambda r: str(r["module"])),
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {args.out} ({payload['counts']})")
    if unresolved:
        print("unresolved (license not declared in POM):")
        for module in unresolved:
            print(f"  - {module}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
