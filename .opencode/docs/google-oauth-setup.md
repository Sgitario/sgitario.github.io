# Google Workspace CLI (gws) setup — personal Gmail account

Agents reach Gmail (and optionally Drive/Calendar) through the **Google
Workspace CLI (`gws`)**. Credentials live under `~/.config/gws/` (and the OS
keyring) — **not** in `.envrc`.

## What you end up with

| Piece                          | Location                              | Created by              |
| ------------------------------ | ------------------------------------- | ----------------------- |
| OAuth Desktop client JSON      | `~/.config/gws/client_secret.json`    | Downloaded from GCP     |
| Encrypted user credentials     | `~/.config/gws/credentials.enc` + keyring | `gws auth login`    |

Do **not** put Google client secrets or tokens in `.envrc` / `.env`.

## Prerequisites

- Personal `@gmail.com` Google account
- Ability to create a personal Google Cloud project (free tier is enough)
- Terminal (Homebrew and/or Node.js 18+)

## 1. Install gws

**macOS:**

```bash
brew install googleworkspace-cli
```

**npm (macOS / Linux / Windows):**

```bash
npm install -g @googleworkspace/cli
```

Verify:

```bash
gws --version
```

Pre-built binaries: <https://github.com/googleworkspace/cli/releases>.

## 2. Create a GCP project and OAuth client (personal account)

Open [Google Cloud Console](https://console.cloud.google.com/) with your
`@gmail.com` account.

1. **Create a project** — e.g. `gws-cli-<your-id>`.
2. **OAuth consent screen** → **External** (personal accounts have no
   "Internal" option):
   - App name: `gws-cli`; user support email: yours; developer contact: yours
   - **Add yourself as a test user** — required while the app stays in
     Testing mode
   - Keep the app in **Testing**. Unverified apps work fine for the test
     users you add; publishing is only needed for the Gmail restricted-scope
     verification, which personal automation does not require.
3. **Credentials** → **Create credentials** → **OAuth client ID** →
   Application type: **Desktop app** → Create → download the JSON.

> The consent screen shows an "unverified app" warning while in Testing mode
> — expected. Proceed with your test user.

If the download is flaky: use the download icon on the OAuth client row in
the Credentials list, or create a new client secret.

## 3. Install the client secret for gws

```bash
mkdir -p ~/.config/gws
cp "$(ls -t ~/Downloads/client_secret_*.apps.googleusercontent.com.json | head -1)" \
  ~/.config/gws/client_secret.json
ls ~/.config/gws/
```

You should see `client_secret.json`.

## 4. Enable the Gmail API

APIs are off by default. Enable **Gmail** on **the same project** as the
OAuth client: <https://console.cloud.google.com/apis/library/gmail.googleapis.com>

(Optionally enable Drive/Calendar later if those flows are added.)

## 5. Authenticate (`gws auth login`)

Request only the scopes you need:

```bash
gws auth login -s gmail
```

Useful flags:

| Flag                    | When                                              |
| ----------------------- | ------------------------------------------------- |
| `-s gmail`              | Limit consent to Gmail                            |
| `--readonly`            | Read-only scopes (no Gmail send/modify)           |
| `--scopes "https://…"`  | Exact OAuth scopes                                |

Notes:

- The OAuth consent flow may open a browser — complete the prompt **yourself**.
  Agents must never use a browser to read or access Gmail afterwards.
- Sign in with the account you registered as a test user.
- Wrong account: `gws auth logout`, switch browser account, login again.
- Status: `gws auth status`

## 6. Verify

```bash
gws gmail users messages list --params '{"userId":"me","maxResults":5}'
```

If it returns messages, gws is ready. Agents should use `gws` (or ask you to
run it) — no Google secrets in `.envrc`.

## Security

- Keep `client_secret.json` and `credentials.enc` only under `~/.config/gws/`
  (mode `600`, owner-only).
- Never commit them or paste them into chat, posts, or `.envrc`.
- Rotate/revoke the OAuth client in Cloud Console if a secret is exposed.
- Prefer minimal scopes (`-s gmail`, `--readonly` when send is not needed).

## Troubleshooting

| Symptom                  | What to try                                                        |
| ------------------------ | ------------------------------------------------------------------ |
| API / permission errors  | Enable the Gmail API on the **same** project as the client (§4)    |
| `403 access_denied`      | Add your address as a **test user** on the consent screen (§2)     |
| OAuth page blank / error | Try Chrome; disable pop-up blockers                                |
| Wrong Google account     | `gws auth logout`, switch account, `gws auth login` again          |
| Token expired            | `gws auth login -s gmail` again                                    |
| `client_secret.json` missing | §3 — the file must be at `~/.config/gws/client_secret.json`     |

## References

- Upstream CLI: <https://github.com/googleworkspace/cli>
