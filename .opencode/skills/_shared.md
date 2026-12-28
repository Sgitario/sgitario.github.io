# Shared skill context

Read this preamble before executing any skill.

## Config sources

- `.opencode/config/guardrails.yaml` — security exclusions, git commit/push policy
- `.opencode/config/projects.yaml` — managed repository registry (blog + companion demo repos)
- `.opencode/docs/google-oauth-setup.md` — gws CLI setup and troubleshooting
- `AGENTS.md` — project overview, mission, and conventions

## Project vocabulary

- **The blog** — this repository (`sgitario/sgitario.github.io`), a Jekyll site
  published on GitHub Pages. Posts live in `_posts/`; profile/CV pages
  (`about.md`, `principles.md`) at the repository root.
- **Companion demo repo** — a standalone GitHub repository with runnable code
  that accompanies a blog post. Registry and local paths: `projects.yaml`.
- **Published site** — <https://sgitario.github.io>. Everything merged to
  `main` deploys automatically via GitHub Pages; there is no staging step.

## Process rules

- **English only** for all generated content, code, and commits (the user may
  chat in Spanish; output stays English).
- The agent never commits; the user commits. Push requires explicit consent.
  Publishing happens only when the user merges a PR or pushes themselves.
- Scratch space: `.scratch/` (gitignored, Jekyll-excluded). Never put
  credentials there. Do not create scratch files at the repository root.
- Correctness beats speed: verify Java/Python/shell snippets compile or run
  before publishing them in a post when feasible.

## Post conventions (quick reference)

- File: `_posts/YYYY-MM-DD-slug.md`
- Front matter: `layout: post`, `title`, `date: YYYY-MM-DD`, `tags: [ ... ]`
- Permalinks are `/:title/`; internal links use the post title path
  (e.g. `/java-21-to-25-new-features/`).
- Images go under `images/`; diagrams under `diagrams/`.
- Internal agent files (`.opencode/`, `AGENTS.md`) are Jekyll-excluded and
  never published; keep it that way.
