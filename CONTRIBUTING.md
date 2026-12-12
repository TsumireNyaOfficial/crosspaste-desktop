# Contributing

Thanks for taking the time to contribute. This file is the short version; the detailed guides live in
[`doc/en/Contributing.md`](doc/en/Contributing.md) (English) and [`doc/zh/Contributing.md`](doc/zh/Contributing.md) (中文).

By participating you agree to the [Code of Conduct](CODE_OF_CONDUCT.md). Contributions are accepted under
the project's licence, AGPL-3.0 ([inbound = outbound](COMPLIANCE.md#2-license-compliance)) — no separate CLA.

## Before you start

- **Bug?** Open an issue with the template. Reproductions beat descriptions.
- **Feature?** Open an issue first for anything larger than a fix; the roadmap is opinionated.
- **Security problem?** Do **not** open an issue — follow [`SECURITY.md`](SECURITY.md).

## Set up

```bash
git clone https://github.com/CrossPaste/crosspaste-desktop.git
cd crosspaste-desktop
./gradlew app:run          # first run downloads JBR and the Gradle dependencies
```

JDK 21 is required. Behind a restrictive network, configure the Gradle proxy in `gradle.properties`
(see the README).

## The loop

```bash
./gradlew ktlintFormat                 # format first: CI enforces it
./gradlew app:desktopTest              # fast tier, must stay green
./gradlew app:desktopTest -PintegrationTests   # if you touched networking, sync or pairing
./gradlew :core:build :shared:build :app:build # full compile
```

Add a test when you fix a bug — a test that cannot fail when the fix is reverted is documentation, not a
test. Tag suites that spawn processes, open real sockets or wait on wall-clock time with
`@IntegrationTest` so they stay out of the PR tier.

Run the same gates CI runs before opening a pull request:

```bash
python3 scripts/privacy/privacy_audit.py        # network egress, log leakage, credentials
python3 scripts/privacy/check_dependencies.py   # dependency licence inventory
python3 scripts/privacy/render_notices.py --check
python3 scripts/privacy/check_markdown_links.py
```

## What reviewers look for

| Area | Rule |
|---|---|
| Scope | One concern per pull request; a drive-by refactor belongs in its own PR |
| Tests | New behaviour is covered; the fast tier stays under a second per class |
| Privacy | New network egress needs an entry in [`compliance/egress-allowlist.json`](compliance/egress-allowlist.json) with purpose, data and switch |
| Logs | Never log clipboard content — metadata only (id, type, size) |
| Dependencies | A new dependency needs a licence entry; run `collect_dependencies.py` |
| Docs | User-visible changes update the README and the relevant `doc/` page; Chinese and English stay in sync |
| Style | ktlint; `commonMain` code must stay mobile-compatible (see `CLAUDE.md`) |

## Commit messages

Format: `<emoji code> <description>`, in English.

| Emoji | Use for |
|---|---|
| `:sparkles:` | New feature |
| `:bug:` | Bug fix |
| `:hammer:` | Refactor |
| `:memo:` | Docs |
| `:art:` | Style |
| `:zap:` | Performance |
| `:white_check_mark:` | Tests |
| `:construction_worker:` | Build / CI |
| `:arrow_up:` / `:arrow_down:` | Dependency bump |

Example: `:bug: keep clipboard content out of the debug log`

## Issue and pull-request language

Titles and bodies are written in **English**, even when the discussion happens in another language. This
keeps the history searchable and lets every maintainer review it.

## Using an AI assistant

Fine — but you are responsible for what you submit. Read every line, run the gates, and do not paste
generated issue/PR text that you have not verified against the code.
