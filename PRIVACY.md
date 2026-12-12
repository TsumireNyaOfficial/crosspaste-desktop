# Privacy Policy

**Applies to:** CrossPaste Desktop (Windows, macOS, Linux) and the bundled Chrome extension
**Policy version:** 1.0 · **Last updated:** 2026-12-12
**Contact:** [support@crosspaste.com](mailto:support@crosspaste.com) · [Open an issue](https://github.com/CrossPaste/crosspaste-desktop/issues)

CrossPaste is a local-first clipboard. The default configuration stores your clipboard history on your
own machine and syncs it only to devices you have explicitly paired, over your local network, with
end-to-end encryption. There is no CrossPaste account, no cloud service, and no telemetry.

This document states exactly what the software does, so you can check it against the code. Every claim
here maps to a file in this repository, and the network egress list is enforced by CI
([`.github/workflows/privacy.yml`](.github/workflows/privacy.yml)).

---

## 1. What this policy covers

| In scope | Out of scope |
|---|---|
| The desktop application and its CLI/MCP server | The marketing website `crosspaste.com` (separate policy) |
| The bundled Chrome extension in [`web/`](web/README.md) | Third-party services you deliberately share to |
| The bundled translate plugin and share actions | Mobile applications distributed from separate repositories |

---

## 2. Short version

| Question | Answer |
|---|---|
| Do you have an account system or cloud sync? | **No.** Pairing is local; there is no server to sign in to. |
| Do you collect analytics, telemetry, or crash reports? | **No.** No analytics SDK is linked. |
| Can you read my clipboard? | **No.** Clipboard content never reaches CrossPaste-operated infrastructure; LAN traffic is end-to-end encrypted. |
| Does anything leave my device? | Only update metadata reads, plus the opt-in URL-preview and explicit share/translate actions described in §4. |
| Is my history encrypted on disk? | Transport is encrypted; the local database is **not** encrypted at rest — see §3.3. |

---

## 3. Data stored on your device

### 3.1 What is stored

| Data | Purpose | Location |
|---|---|---|
| Clipboard items: text, HTML, RTF, images, files, colors, URLs | The product itself — history, search, paste | SQLite database in the application data directory |
| Extracted text (OCR) and thumbnails | Local search and preview | Same data directory |
| Pairing state: peer identities, public keys, sync cursors | Knowing which devices may sync | SQLite (`SecureDatabase`) |
| Long-term keys and the encryption secret | End-to-end encryption and device identity | OS credential store: Windows Credential Manager, macOS Keychain, libsecret/KWallet on Linux |
| Configuration: settings, source-app exclusion rules | Behaviour | JSON config in the data directory |
| Logs (`crosspaste.log`, rotated daily, 7 days, 10 MB cap) | Diagnosing failures | Data directory |

Data directories by platform:

- **Windows:** `%APPDATA%\CrossPaste`
- **macOS:** `~/Library/Application Support/CrossPaste`
- **Linux:** `${XDG_DATA_HOME:-~/.local/share}/CrossPaste`

### 3.2 What is *not* stored

- No account identifiers, advertising IDs, or device fingerprints.
- No keystroke logs. The global shortcut listener only reports the shortcut you registered.
- No clipboard history from applications you exclude (Settings → Pasteboard → source exclusion).

### 3.3 Encryption at rest

Sync traffic between paired devices is encrypted end-to-end (see [`SECURITY.md`](SECURITY.md)). The local
SQLite database and the on-disk image/file cache are **not** encrypted by CrossPaste itself. Anyone who can
read your user profile can read your clipboard history. Use the operating system's full-disk encryption
(BitLocker, FileVault, LUKS) if that matters for your threat model — CrossPaste deliberately leaves
at-rest encryption to the OS rather than shipping a second, weaker scheme.

### 3.4 Logs

Logs never contain clipboard content by design, and CI enforces it: `scripts/privacy/privacy_audit.py`
fails the build when a logger can reach a clipboard-carrying object. Logs contain timestamps, module
names, paste ids, paste types and sizes, and error messages. Debug logging (Settings → Advanced) raises
verbosity but still redacts content.

---

## 4. Data that leaves your device

This is the complete list. It is generated from [`compliance/egress-allowlist.json`](compliance/egress-allowlist.json),
which CI checks against the source tree; a new endpoint cannot ship without an entry here.

| Destination | When | What is sent | Can I turn it off? |
|---|---|---|---|
| `oss.crosspaste.com` | Update check, every 2 hours | A plain `GET` for `metadata.properties`. No identifiers, no clipboard data. | Not individually; block the host at the firewall and only the update banner is lost. |
| `crosspaste.com` | Fallback, only if the primary check fails | A plain `GET` for `/api/desktop.json`. No identifiers. | Same as above. |
| The site of a **copied link** | URL preview enabled (default **on**) | A request to that URL (Open Graph card) and to its `/favicon.ico`. Reveals to that site that a device holds the link. | Settings → Pasteboard → **URL preview** off. |
| `t1.gstatic.com` (Google) | Favicon fallback when the site has no icon | The **host name** of the copied URL. | Same switch as URL preview. |
| `translate.googleapis.com` (Google) | You explicitly pick **Translate** on an item | The **full text** of that item. | Do not invoke Translate, or remove the bundled plugin. |
| Share targets (Weibo, Telegram, Facebook, LinkedIn, Reddit, X) | You explicitly pick **Share** | The shared text/URL, embedded in a link opened in your browser. CrossPaste itself posts nothing. | Do not use Share. |
| Your paired devices | A sync event | Clipboard content, end-to-end encrypted, over the LAN. | Unpair the device, or disable sync. |

Notes:

- **No telemetry endpoint exists.** The word "telemetry" appears in the codebase only for an internal,
  local, in-process observer of pairing outcomes (`PairingV3TelemetryObserver`), which is a no-op by default
  and never performs I/O.
- **URL preview is the one default-on egress that reveals user content** (a host name). It exists because a
  bare link in a clipboard manager is much harder to recognise. If you consider even a host name sensitive,
  turn it off; nothing else in the product degrades.
- **The Chrome extension** talks only to the local CrossPaste app over a native-messaging bridge. It performs
  no network requests of its own.

---

## 5. What CrossPaste never does

- It never uploads clipboard history to a server operated by the project or a third party.
- It never reads the clipboard of applications on your exclusion list.
- It never phones home with usage statistics, feature flags, or A/B assignments.
- It never sells, rents, or shares personal data — there is no data to sell.
- It never requires an email address, phone number, or social login.

---

## 6. Your controls

| Control | Where | Effect |
|---|---|---|
| Pause capture | Tray menu | Stops recording new clipboard items |
| Source exclusion | Settings → Pasteboard | Ignores clipboard content from chosen applications (password managers, etc.) |
| URL preview | Settings → Pasteboard | Stops the only egress that reveals link hosts |
| Auto-cleanup / history limit | Settings → Storage | Bounds retention by age or item count |
| Clear history | Settings → Storage | Deletes stored items and their cached files |
| Unpair device | Devices screen | Revokes sync; the peer can no longer read new items |
| Debug logging | Settings → Advanced | Off by default; content is redacted even when on |
| Portable / no-install build | Download page | Keeps all state inside a directory you choose |

---

## 7. Retention and deletion

- History is retained until you delete it or a cleanup rule removes it; there is no server-side copy.
- Deleting an item removes its database row and, for file/image items, the cached file.
- Uninstalling the application leaves the data directory behind on purpose (so a reinstall keeps history).
  Delete the directory listed in §3.1 to remove everything.
- Logs rotate daily and are capped at 7 days / 10 MB.

Because nothing is transmitted to the project, there is no remote copy to request deletion of. For data
held by a third party you shared to (e.g. a chat app), that party's policy applies.

---

## 8. Your rights

CrossPaste processes clipboard data **locally, on your device**, under your control. In GDPR terms the
project is not a controller or processor of your clipboard content: it never receives it. The rights of
access, rectification, erasure, portability and objection are therefore exercised directly in the
application (export, edit, delete, clear history) rather than through a request to the project.

If you are deploying CrossPaste in an organisation, the organisation is the controller for any data its
users process, and standard endpoint-security controls apply. See [`COMPLIANCE.md`](COMPLIANCE.md) §4 for a
mapping to GDPR and China's PIPL.

---

## 9. Children

CrossPaste is a general-purpose developer and productivity tool. It is not directed at children and does
not knowingly collect personal information from anyone.

---

## 10. Changes to this policy

Material changes are made in a pull request that updates this file, with the reasoning in the commit
message, and are listed in [`CHANGELOG.md`](CHANGELOG.md). Because the policy describes observable
behaviour, any change to network egress also requires updating
[`compliance/egress-allowlist.json`](compliance/egress-allowlist.json) — CI enforces the pairing.

---

## 11. Verify it yourself

```bash
# Every host the shipped code may contact, with purpose and switch:
jq -r '.hosts | to_entries[] | "\(.key)\t\(.value.purpose)"' compliance/egress-allowlist.json

# Re-run the same gate CI runs:
python3 scripts/privacy/privacy_audit.py
python3 scripts/privacy/check_dependencies.py

# Watch the process at runtime (any OS with lsof / Resource Monitor):
lsof -i -P -n | grep -i crosspaste     # macOS / Linux
```

If you find behaviour that contradicts this document, that is a privacy bug — report it through
[`SECURITY.md`](SECURITY.md).
