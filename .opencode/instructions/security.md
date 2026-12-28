# Security rules

NEVER read files matching the context exclusions in
`.opencode/config/guardrails.yaml` (`.env`, `.envrc`, `*.pem`, `*.key`,
`credentials*`, `secrets/`).

- WARN before processing anything that looks like a credential, password, or token.
- NEVER use `git add -A`, `git add .`, or `git commit -a`. Stage explicit paths only.
- NEVER run `git commit` in any form — the user performs all commits
  (`guardrails.yaml` → `git_commit`). Draft the message; leave the commit to the user.
- NEVER run `git push` (any variant) unless the user explicitly asked to push
  in the current task (`guardrails.yaml` → `git_remote`).
- NEVER push to `main` — merging to `main` publishes the live site.
- Never commit secrets; use environment variables and `.envrc` (gitignored).
- Read `.opencode/config/guardrails.yaml` for the full policy.
