---
description: "Run infrastructure health check: git state, digest env vars, gws auth"
---

Run these checks and report the results in a compact table:

1. Repository state: !`git status --short --branch`
2. Unpushed commits (informational): !`git log @{u}..HEAD --oneline 2>/dev/null || echo "(no upstream configured)"`
3. Digest environment variables — names only, never values: !`printenv | cut -d= -f1 | grep -E '^(ANTHROPIC_API_KEY|GMAIL_ADDRESS|GMAIL_APP_PASSWORD|RECIPIENT_EMAIL|RSS_FEEDS)$' | sort || echo "(none set — copy .envrc.example to .envrc and fill it in)"`
4. gws CLI auth (optional, interactive mail reads): !`gws auth status 2>&1 || true`

If a check fails or reports a problem, suggest a fix: `.envrc.example` for the
digest variables, `.opencode/docs/google-oauth-setup.md` for gws. Do not
attempt to fix auth interactively yourself.
