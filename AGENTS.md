# Blog Command Center — sgitario.github.io

AI agent harness for Jose Carvajal's personal technical blog and its companion
code-demo repositories. Modeled on the swatch-command harness structure.

## Project

This repository is a Jekyll blog published via GitHub Pages:

- Site: <https://sgitario.github.io> (custom domain in `CNAME`)
- Posts: `_posts/YYYY-MM-DD-title.md` with front matter `layout: post`,
  `title`, `date: YYYY-MM-DD`, `tags: [ ... ]`
- Profile/CV pages: `about.md`, `principles.md` (root Markdown pages)
- Assets: `images/`, `fonts/`, `diagrams/`
- Site config: `_config.yml` (Jekyll Now base + minima theme)
- Automation: `.github/workflows/digest.yml` (RSS digest cron) and
  `.github/workflows/claude.yml` (@claude on issues/PRs);
  `scripts/rss_digest.py` + `requirements.txt` + `Makefile`

Never edit `_site/` or Jekyll-generated files; always edit sources. Internal
agent files (`.opencode/`, `AGENTS.md`, `Makefile`, `requirements.txt`,
`scripts/`) are excluded from the published site.

## Mission

The agent helps write and publish technical content and manage companion demo repos:

1. **Blog content** — draft, review, and edit posts and profile/CV pages;
   follow the post conventions in `.opencode/skills/_shared.md`.
2. **GitHub** — manage this repository and companion code-demo repositories
   through branches and pull requests (**github-workflow** skill; plain git
   and the web UI, no `gh` CLI).
3. **Gmail / Google Workspace** — read mail interactively via the `gws` CLI
   (**gws-gmail** skill).

## Automation (GitHub Actions)

The end-to-end agent runs in GitHub Actions, not locally:

- **RSS digest** — `.github/workflows/digest.yml` (Mon & Thu ~08:00, plus a
  manual button in the Actions tab) runs `scripts/rss_digest.py`: it fetches
  the curated feeds in `scripts/feeds.txt` (overridable via `RSS_FEEDS`),
  asks Claude for an industry-trends summary plus 3 blog post ideas and
  LinkedIn drafts (capped at 5 items per feed), appends a per-feed list of
  links for everything published **since the last successful digest**
  (resolved from the Actions API, fallback: last 3 days), and emails it via
  Gmail SMTP (`GMAIL_ADDRESS` / `GMAIL_APP_PASSWORD`) to `RECIPIENT_EMAIL`.
- **@claude on issues/PRs** — `.github/workflows/claude.yml` runs
  `anthropics/claude-code-action` when a comment mentions `@claude`; that
  agent can edit files and open PRs on its own branches.
- **Anthropic authentication** uses **Workload Identity Federation**: the
  workflows exchange GitHub's short-lived OIDC token for an Anthropic access
  token — there is no `ANTHROPIC_API_KEY` secret anywhere. The federation
  identifiers (`fdrl_...`, org ID) live in the workflow files; they are
  identifiers, not credentials. A static API key is only used for local runs
  (`.envrc`, gitignored).
- Gmail secrets live only in GitHub → Settings → Secrets and variables →
  Actions; never in files.
- Dependency updates run through Dependabot (enabled per repository).

## Skills

| Skill | Triggers |
|-------|----------|
| [github-workflow](.opencode/skills/github-workflow/SKILL.md) | GitHub operations — issues, branches, PRs, releases, companion demo repos via `gh` |
| [gws-gmail](.opencode/skills/gws-gmail/SKILL.md) | Gmail read/send via the `gws` CLI — never a browser |
| [code-style](.opencode/skills/code-style/SKILL.md) | Writing or reviewing Java, Python, or shell/bash code in any managed repo or post |

Shared context for all skills: [.opencode/skills/_shared.md](.opencode/skills/_shared.md)

## Config

- Security and automation boundaries → `.opencode/config/guardrails.yaml`
- Managed repository registry → `.opencode/config/projects.yaml`
- gws CLI setup → `.opencode/docs/google-oauth-setup.md`

## Commands

- `/health` — check git state, GitHub CLI auth, and gws CLI auth
  (`.opencode/commands/health.md`)

## Conventions

- **English only** for all content, code, comments, commit messages, and
  agent-generated artifacts. The user may chat in Spanish; output stays English.
- **Posts:** `_posts/YYYY-MM-DD-slug.md`; front matter `layout: post` /
  `title` / `date: YYYY-MM-DD` / `tags: [ ... ]`; permalinks are `/:title/`.
- **Conventional commits** (`feat:`, `docs:`, `fix:`, …) — subject under 72 characters.
- **Never commit secrets.** Credentials go in environment variables and
  `.envrc` (gitignored); gws credentials live under `~/.config/gws/`.
- **Never `git commit`** — the user performs all commits. The agent stages
  explicit paths and drafts commit messages (`guardrails.yaml` → `git_commit`).
- **Never `git push`** without explicit user consent in the current task
  (`guardrails.yaml` → `git_remote`). **Never push to `main`.**
- Scratch space: `.scratch/` (gitignored, never published). Never store
  credentials there.
- After content changes, sanity-check the build when possible:
  `bundle exec jekyll build` — or report that it was not run.

## Gmail / Google Workspace

Two paths, never a browser:

- **Automated sends (digest)** — Gmail SMTP with an App Password, sent from
  GitHub Actions. Setup: `.opencode/docs/gmail-smtp-setup.md`; credentials
  live in the repository secrets, never in files.
- **Interactive reads** — the `gws` CLI
  (`.opencode/docs/google-oauth-setup.md`); credentials under `~/.config/gws/`.
  If `gws` is unavailable or auth fails, report the blocker instead of
  improvising fallbacks.
