# Security Policy

## Supported versions

| Version | Supported |
|---|---|
| Latest release (2.x) | ✅ Security fixes |
| `main` branch | ✅ Development, fixes land here first |
| Older 1.x releases | ❌ Please upgrade |

Only the most recent minor release receives security fixes. CrossPaste ships no server component, so there
is no hosted service to patch separately.

## Reporting a vulnerability

**Please do not open a public issue for a security problem.**

1. **Preferred:** [GitHub private vulnerability reporting](https://github.com/CrossPaste/crosspaste-desktop/security/advisories/new)
   — a private advisory visible only to maintainers.
2. **Alternative:** email [support@crosspaste.com](mailto:support@crosspaste.com) with `SECURITY` in the subject.

Please include:

- Affected version and platform (Windows / macOS / Linux, and the build: installer, portable zip, AppImage, deb, rpm).
- A description of the impact: what an attacker gains, and what they need first (LAN access, a paired
  device, local shell, a malicious clipboard payload, …).
- Reproduction steps or a proof of concept. A packet capture or a short screen recording is worth more
  than a long description.
- Whether the issue is already public anywhere.

**What to expect**

| Stage | Target |
|---|---|
| Acknowledgement | 3 business days |
| Initial assessment and severity | 10 business days |
| Fix or mitigation plan | 30 days for high/critical, next release for lower severity |
| Public disclosure | Coordinated; we credit reporters who want credit, and we publish a GitHub advisory |

We will tell you if we cannot reproduce the issue or consider it out of scope, with the reasoning, rather
than silently closing it.

## Scope

**In scope**

- The desktop application, CLI, MCP server and bundled Chrome extension in this repository.
- The pairing and end-to-end encryption protocol (`app/src/commonMain/kotlin/com/crosspaste/pairing`).
- The local HTTP API and its authentication, including exposure beyond loopback.
- Update verification: signature/hash checks on downloaded packages.
- Privilege boundaries: anything that lets a local unprivileged process read another user's clipboard
  history through CrossPaste.
- Supply chain: build scripts, GitHub Actions workflows, dependency pinning.

**Out of scope**

- Attacks that require an already-compromised machine with the user's privileges (the clipboard is
  readable by any process the user runs; that is an OS property, not a CrossPaste defect).
- Physical access, evil-maid attacks, and full-disk-encryption bypass.
- Denial of service against your own device by flooding your own clipboard.
- Social engineering, and vulnerabilities in third-party services you deliberately share to.
- Reports produced solely by a scanner without a demonstrated impact.

## Threat model

CrossPaste protects clipboard content **in transit between devices you paired**, and keeps it **out of
third-party hands**. It does not protect against a compromised endpoint.

| Asset | Protected against | Not protected against |
|---|---|---|
| Clipboard content in transit | Passive LAN sniffing, unpaired devices, relay/tampering (AEAD + authenticated pairing) | A paired device that is itself malicious or compromised |
| Pairing | Man-in-the-middle during pairing (PIN-authenticated key exchange, v3 protocol) | A user who reads the PIN aloud to an attacker |
| History at rest | — (see below) | Anyone with read access to your user profile |
| Update channel | Tampered downloads (hash pinning, signature verification where the platform provides it) | A compromised release account |

**Deliberate design decisions you should know about**

- **The local database is not encrypted at rest.** Use OS full-disk encryption. Shipping a second
  encryption layer that unlocks automatically at login adds complexity without adding a boundary.
- **The local API is reachable from loopback** so the CLI, the Chrome extension and MCP clients can use it.
  Any process running as your user can talk to it; see the CLI/extension token handling in
  [`doc/en/CLI.md`](doc/en/CLI.md). Do not expose the port to a network interface.
- **Clipboard is a shared namespace.** Any program you run can read the clipboard. CrossPaste cannot change
  that; it can only avoid making it worse (no uploads, source exclusion, pause capture).

## Hardening checklist

- Enable full-disk encryption (BitLocker / FileVault / LUKS).
- Keep **URL preview** off on untrusted networks if link hosts are sensitive (see [`PRIVACY.md`](PRIVACY.md) §4).
- Exclude password managers and terminals from capture (Settings → Pasteboard → source exclusion).
- Pair only devices you physically control, and unpair the ones you retire.
- Prefer the signed installer or a package from a repository you trust over an ad-hoc zip.
- Verify a download against the published checksums before running it.

## Security-relevant engineering rules

These are enforced in review and, where possible, by CI:

- New network egress requires an entry in [`compliance/egress-allowlist.json`](compliance/egress-allowlist.json);
  CI fails otherwise (`.github/workflows/privacy.yml`).
- No clipboard content in logs. `scripts/privacy/privacy_audit.py` fails when a logger can reach a
  content-carrying object.
- No secrets in the tree; gitleaks runs on every push and pull request.
- Dependency licenses are inventoried and gated (`scripts/privacy/check_dependencies.py`).
- Workflows must use least-privilege `permissions:` and must not run untrusted PR code with repository
  secrets.

## Acknowledgements

We thank the reporters who disclose issues responsibly. Credit is given in the release notes and the
GitHub advisory unless you ask to stay anonymous.
