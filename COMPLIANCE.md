# Compliance

**Scope:** CrossPaste Desktop (Windows, macOS, Linux), the bundled Chrome extension, and the build/release
pipeline in this repository.
**Review date:** 2026-12-12 · **Next review:** on every dependency bump, and at least every 12 months.

This document records how the project meets its licensing and data-protection obligations, and what is
still open. It is written to be checkable: every claim names a file or a command that produces the
evidence. The machine-readable register is [`compliance/findings.json`](compliance/findings.json).

---

## 1. How compliance is enforced

| Gate | Command | Runs in CI |
|---|---|---|
| Network egress allowlist | `python3 scripts/privacy/privacy_audit.py` | ✅ `privacy.yml` |
| Clipboard-in-log check | same script | ✅ |
| Credential material | `gitleaks detect --source . --config .gitleaks.toml` | ✅ |
| Dependency license inventory | `python3 scripts/privacy/check_dependencies.py` | ✅ |
| Third-party notices freshness | `python3 scripts/privacy/render_notices.py --check` | ✅ |
| Markdown link integrity | `python3 scripts/privacy/check_markdown_links.py` | ✅ |

Run all of them locally before opening a pull request:

```bash
python3 scripts/privacy/privacy_audit.py
python3 scripts/privacy/check_dependencies.py
python3 scripts/privacy/render_notices.py --check
python3 scripts/privacy/check_markdown_links.py
```

Refreshing the inventory after a dependency bump:

```bash
python3 scripts/privacy/collect_dependencies.py   # reads Maven Central, rewrites compliance/dependencies.json
python3 scripts/privacy/render_notices.py         # regenerates THIRD_PARTY_NOTICES.md
```

---

## 2. License compliance

### 2.1 Outbound license

CrossPaste is licensed under the **GNU Affero General Public License v3.0** ([`LICENSE`](LICENSE)). For a
desktop application distributed as a binary, AGPL-3.0 §4–§6 require:

| Obligation | How it is met |
|---|---|
| Deliver the license text with the program | `LICENSE` is bundled by the packaging config (`conveyor.conf`) and linked from the README |
| Provide Corresponding Source | The exact source for each release is the tagged commit in this repository; release notes link to the tag |
| State modifications and dates | Commit history plus [`CHANGELOG.md`](CHANGELOG.md) |
| Offer source to network users (§13) | The CLI/MCP surface is local; no hosted network service is offered, so §13 has no remote user to serve. If a hosted deployment is ever offered, it must publish its source. |
| No additional restrictions | Contributions are accepted under the same license (inbound = outbound); no CLA adds restrictions |

### 2.2 Inbound dependency policy

Policy: a direct dependency may ship only if at least one of its declared licenses is in the allow-list in
[`compliance/license-policy.json`](compliance/license-policy.json). Dual-licensed dependencies are used
under the permissive option.

Inventory at review time: **90 direct dependencies**, all resolved to an SPDX identifier.

| SPDX | Count | Notable components | Position |
|---|---|---|---|
| `Apache-2.0` | 75 | Kotlin, Compose Multiplatform, Ktor, Koin, SQLDelight, Okio | Fine; patent grant included |
| `MIT` | 9 | MCP Kotlin SDK, dbus-java, Coil parts | Fine |
| `LGPL-2.1-or-later` | 3 | JNA, JNA Platform, Logback (dual with Apache-2.0 / EPL-1.0) | Fine: used under the Apache-2.0 or EPL-1.0 option where offered; otherwise unmodified, dynamically linked |
| `LGPL-3.0-or-later` | 1 | JNativeHook (dual with GPL-3.0-only) | Fine: LGPL option, unmodified library |
| `GPL-3.0-only` | 1 | JNativeHook (dual) | Not used: the LGPL option is the one distributed. GPL-3.0 is in any case combinable with AGPL-3.0 |
| `BSD-3-Clause` | 2 | TwelveMonkeys ImageIO | Fine |
| `EPL-1.0` | 1 | Logback (dual) | Fine |
| `Unicode-3.0` | 1 | ICU4J | Fine |
| `CC-BY-4.0` | 1 | Font Awesome Free brand icons | Attribution recorded in [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) |

Full per-module table: [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).

### 2.3 Distribution checklist (per release)

- [ ] `THIRD_PARTY_NOTICES.md` is current (`render_notices.py --check` is green).
- [ ] `LICENSE` is present in every artifact (installer, portable zip, AppImage, deb, rpm, MSIX).
- [ ] The release notes name the source tag that corresponds to the binaries.
- [ ] No dependency was added without an inventory entry (the license gate would have failed CI).
- [ ] Bundled native libraries (Tesseract, Leptonica, OpenSSL, libcrypto) keep their own license files in
      the packaged resource directory; the release workflow stages them.

### 2.4 Third-party marks

"Windows", "macOS", "Linux", "Chrome", "GitHub", "JetBrains" and other names are trademarks of their
owners and are used descriptively only. The project claims no endorsement by them.

---

## 3. Security programme

- Vulnerability disclosure channel and service targets: [`SECURITY.md`](SECURITY.md).
- Secret scanning on every push and pull request (gitleaks, MIT-licensed binary).
- Least-privilege `GITHUB_TOKEN` in the build CI; release workflows retain the write scopes they need to
  publish artifacts (see finding `SEC-002`).
- Dependency updates via Dependabot ([`.github/dependabot.yml`](.github/dependabot.yml)).
- No repository secrets are exposed to pull-request code: no workflow uses `pull_request_target`.

---

## 4. Data protection

### 4.1 Roles

| Party | Role |
|---|---|
| The project (maintainers) | Not a controller or processor of clipboard content — it never receives any |
| The user | Controller of their own clipboard data |
| An organisation deploying CrossPaste | Controller; the project supplies software only |
| A third party the user shares to | Independent controller from the moment the user shares |

### 4.2 Processing map

| Processing | Lawful basis (GDPR Art. 6) | Notes |
|---|---|---|
| Local storage of clipboard history | Not a transfer; processing on the user's device under their control | User can delete at any time |
| LAN sync between paired devices | Performance of the user's instruction | End-to-end encrypted |
| Update metadata read | Legitimate interest (Art. 6(1)(f)): keeping the software patched | No personal data transmitted; see PRIVACY.md §4 |
| URL preview | Consent by enabling the setting, or legitimate interest when enabled by default | Disclosed; one switch disables all of it |
| Translate / Share | Explicit user action | Data goes to the chosen third party |

Under China's PIPL the same structure holds: no personal information is transferred to a processor by the
project; the user is the handler (处理者) and exercises the rights in-app. Cross-border transfer
provisions (PIPL Art. 38) are not triggered because the project does not transfer data across borders.

### 4.3 Data subject rights

Access, rectification, erasure, restriction, portability and objection are exercised in the application
(history view, export, delete, clear all) — not by a request to the project, which holds no copy. The
product ships an export/import path (`PasteExportService`, `PasteImportService`).

### 4.4 Retention

Bounded by user settings (age / item count) and by deletion; logs rotate daily with a 7-day / 10 MB cap.
See PRIVACY.md §7.

### 4.5 DPIA

A DPIA is not required for the project itself: no systematic monitoring, no large-scale special-category
processing, no automated decision-making, no cross-border transfer. Deploying organisations that capture
clipboard content from regulated workflows should perform their own DPIA; the processing map above is the
input for it.

---

## 5. Export control and sanctions

CrossPaste contains publicly available cryptographic software (TLS, Ed25519/X25519-class primitives via
`dev.whyoleg.cryptography`, OpenSSL/libcrypto for native TLS). It is published as open source, which most
jurisdictions treat as "publicly available" and therefore outside the scope of export authorisation
(EU dual-use Regulation 2021/821 Art. 5(8); US EAR 734.7). No cryptography is provided to restricted
parties knowingly. Users are responsible for complying with their own jurisdiction's rules.

---

## 6. Audit findings

Status legend: **fixed** (remediated in this change), **mitigated** (documented plus a control),
**accepted** (residual risk, documented), **open** (work remaining).

| ID | Severity | Status | Finding |
|---|---|---|---|
| PRIV-001 | High | fixed | Debug log interpolated the whole `PasteData`, writing clipboard content to `crosspaste.log` |
| PRIV-002 | Medium | mitigated | URL preview on by default performs third-party egress (site + Google favicon) |
| PRIV-003 | Medium | fixed | No privacy, security or compliance documentation |
| PRIV-004 | Medium | fixed | No automated gate against new egress or log leakage |
| COMP-001 | Medium | fixed | Third-party license obligations unrecorded (GPL/LGPL/EPL/CC-BY components) |
| COMP-002 | Low | fixed | AGPL-3.0 distribution obligations not stated |
| SEC-001 | Low | fixed | Main CI workflow ran with default token permissions |
| SEC-002 | Low | open | Three workflows still lack explicit least-privilege permissions |
| SEC-003 | Info | accepted | Clipboard history is not encrypted at rest (OS full-disk encryption relied upon) |
| SEC-004 | Info | accepted | Local API reachable from loopback |

Details, evidence paths and remediation for each: [`compliance/findings.json`](compliance/findings.json).

### Recommended next steps

1. **First-run consent for URL preview**, or default it off for new installs. This is the only remaining
   default-on egress that reveals user content (a copied host name).
2. **Declare permissions in the remaining workflows** (`SEC-002`).
3. **Publish checksums and, where the platform allows, signatures** for every artifact, and verify them in
   the updater (partially present: the Windows zip updater pins hashes).
4. **Re-run the inventory** on every Dependabot merge; the gate catches omissions but not a license change
   within the same version range.

---

## 7. Review cadence

- Every pull request: the CI gates in §1.
- Every dependency bump: `collect_dependencies.py` + `render_notices.py`.
- Every release: the distribution checklist in §2.3.
- Annually, or on any material change to data flow: full re-review and an updated `compliance/findings.json`.
