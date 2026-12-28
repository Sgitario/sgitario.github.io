# Gmail SMTP setup — digest delivery

The RSS digest (`.github/workflows/digest.yml`) sends email through Gmail
SMTP (`smtp.gmail.com:465`) using an **App Password**. This is unrelated to
the `gws` CLI (`.opencode/docs/google-oauth-setup.md`), which is only for
interactive mail reads.

**Receiving requires no configuration**: the digest lands in whatever inbox
`RECIPIENT_EMAIL` points to. This page covers the sending side and the
GitHub secrets.

## What you end up with

| Piece             | Location                                              |
| ----------------- | ----------------------------------------------------- |
| App Password      | Google Account → Security → 2-Step Verification → App passwords |
| GitHub secrets    | Repository → Settings → Secrets and variables → Actions |

## 1. Create the App Password

1. Go to <https://myaccount.google.com/security> with the **sending**
   account (the one that will send the digest).
2. Enable **2-Step Verification** if it is not active yet (App Passwords
   require it).
3. In the settings search box, type **App passwords**
   (<https://myaccount.google.com/apppasswords>).
4. Create one named e.g. `github-blog-digest`.
5. Copy the **16 characters without spaces**. Shown only once.

## 2. Add the repository secrets

GitHub → repository → **Settings → Secrets and variables → Actions**:

| Secret              | Value                                            |
| ------------------- | ------------------------------------------------ |
| `GMAIL_ADDRESS`     | The sending Gmail address                        |
| `GMAIL_APP_PASSWORD`| The 16-character App Password (no spaces)        |
| `RECIPIENT_EMAIL`   | Inbox that receives the digest (can be the same) |

## 3. Receiving: practical tips

- **Check Spam on the first digest.** Automated SMTP mail can be filtered;
  mark it *Not spam* once and future digests stay in the inbox.
- Optional Gmail filter for automatic labeling (Settings → Filters →
  Create): from `GMAIL_ADDRESS`, subject contains `Blog digest` →
  apply label `blog-digest`, *Never send to spam*.
- If sender and recipient are the same account, Gmail threads the digests
  into one conversation — convenient for reviewing the history.

## 4. Test locally (optional)

```bash
cp .envrc.example .envrc   # fill GMAIL_*, RECIPIENT_EMAIL
source .envrc
make digest
```

A static API key (`ANTHROPIC_API_KEY`) is used for local runs; GitHub
Actions uses Workload Identity Federation instead.

## Troubleshooting

| Symptom                        | Fix                                                              |
| ------------------------------ | ---------------------------------------------------------------- |
| SMTP `535 authentication failed` | Wrong App Password (typos, spaces) or 2-Step Verification off   |
| App passwords option missing   | 2-Step Verification must be enabled first                        |
| Digest not arriving            | Check Spam; check the Actions run log for the send step          |
| Workflow fails at token fetch  | WIF issue — see the federation notes in `claude.yml`             |

## Security

- The App Password grants **sending mail as the account** — it is a
  credential. Keep it only in the GitHub secret (and `.envrc`, gitignored).
- Never commit it, paste it in chat, or log it.
- Revoke and recreate it from the App passwords page if it ever leaks.
