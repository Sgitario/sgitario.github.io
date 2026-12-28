---
name: gws-gmail
description: "Read, search, and send Gmail via the gws CLI. Use when the user asks to read, search, summarize, or send email through their Google account, or when a blog workflow needs email (digests, notifications, replies). Never use a browser for Gmail."
when_to_use: "read email, send email, gmail, inbox, search mail, email digest, draft reply, check inbox"
---

# Gmail via the gws CLI

All Google Workspace access goes through the **`gws` CLI**. Credentials live
under `~/.config/gws/` — never in `.envrc`, chat, or the repository.

> Read `.opencode/skills/_shared.md` first.
> Setup and troubleshooting: `.opencode/docs/google-oauth-setup.md`.

## Triggers

- "check my inbox", "read my email", "search gmail for X"
- "send an email to …", "draft a reply to …"
- Blog workflows that involve email (idea digests, notifications)

## Prerequisites

- `gws` installed and authenticated — verify with `gws auth status`
- Gmail API enabled in the Google Cloud project (see the setup doc)

## Reading email

List and filter messages:

```bash
gws gmail users messages list --params '{"userId":"me","maxResults":10}'
gws gmail users messages list --params '{"userId":"me","q":"is:unread newer_than:7d","maxResults":20}'
```

Fetch one message (full format):

```bash
gws gmail users messages get --params '{"userId":"me","id":"<MESSAGE_ID>","format":"full"}'
```

The payload is MIME with base64url-encoded parts. For plain-text extraction
prefer `format: "full"` and walk `payload.parts` for `mimeType: "text/plain"`
(decoding base64url) — or summarize from the snippet returned by `list`.

Gmail search operators (`q`) work like the Gmail UI: `from:`, `to:`,
`subject:`, `is:unread`, `newer_than:`, `has:attachment`, quoted phrases.

## Sending email

1. Build the RFC 2822 message (headers + body) and base64url-encode it.
2. Send it through `gws gmail users messages send` with the `raw` field.

The exact input flags differ between CLI versions: **before the first send in
a session, run `gws gmail users messages send --help`** and follow the input
shape it documents. Never guess flags for a send operation.

**Always confirm recipient, subject, and body with the user first** — show
one clear preview, then send only on explicit approval.

## Rules

1. **Never use a browser** for Gmail — no Chrome, Safari, or in-app browser
   fallback, ever.
2. Never paste message contents that contain credentials into logs,
   conversations, or scratch files; redact instead.
3. If `gws` is missing or auth fails: report the blocker and point to
   `.opencode/docs/google-oauth-setup.md`. Do not improvise alternative access.
4. Large result sets: page through them (`pageToken`) instead of dumping
   everything; summarize and offer details on demand.
5. Do not mark messages as read, label, archive, or delete unless the user
   explicitly asked for that mutation.
