---
name: github-workflow
description: "GitHub operations for the blog and companion demo repositories using plain git and the GitHub web UI (no gh CLI installed). Also covers the @claude automation in GitHub Actions. Use when the user asks to create or review PRs, manage issues or branches, or work on any managed repository."
when_to_use: "pull request, pr, issue, branch, companion repo, demo repo, release, review pr, create pr, merge, github"
---

# GitHub workflow

Manage GitHub with **plain git** plus the **GitHub web UI** — the `gh` CLI is
not installed in this setup. The registry of managed repositories lives in
`.opencode/config/projects.yaml`.

> Read `.opencode/skills/_shared.md` first.
> Git boundaries: `.opencode/config/guardrails.yaml`.

## Two agents, two places

- **Local (OpenCode)** — interactive work: drafting posts, editing files,
  preparing branches. The user commits and pushes.
- **Remote (@claude in GitHub)** — `.github/workflows/claude.yml` runs
  `anthropics/claude-code-action` when a comment on an issue or PR mentions
  `@claude`. That agent edits files and opens PRs on its own branches
  (`claude/` prefix), authenticating via Workload Identity Federation
  (GitHub OIDC → short-lived Anthropic token; no static API key).
- Do not duplicate the remote agent's job: if a change is better suited to
  the `@claude` flow, say so instead of making the same edits locally.

## Triggers

- "create a PR", "review PR #12", "open an issue for …"
- "update the demo repo for post X"
- Anything touching GitHub remotes, issues, PRs, or releases

## Repository model

- **The blog repo** (`sgitario/sgitario.github.io`): content changes go
  through PRs into `main`. Merging or pushing to `main` **publishes the live
  site** — always the user's call.
- **Companion demo repos**: standalone code repositories. Local clones live
  where `projects.yaml` says (default `~/sources/Sgitario/<repo>`).

## Standard flow (blog or demo repo)

1. **Sync**: `git fetch origin && git status`
2. **Branch**: `git switch -c <type>/<slug>` from latest `main`
   (types: `post/`, `feat/`, `fix/`, `docs/`)
3. **Change**: make the edits; stage **explicit paths** (`git add <paths>`)
4. **Commit message**: draft a conventional commit message; let the user
   run the commit
5. **Push + PR** — only after explicit consent:
   - `git push -u origin <branch>`
   - Open the PR from the GitHub web UI, or give the user the compare URL:
     `https://github.com/<owner>/<repo>/compare/main...<branch>`
6. **PR body**: what changed, why, how to verify, and screenshots for visual
   changes. Keep PRs small: one post or one concern per PR.

## Rules

1. **Never push to `main`**; never merge or close a PR yourself unless the
   user explicitly asked for that in the current task.
2. Push (any branch) requires explicit consent — `guardrails.yaml` → `git_remote`.
3. Stage explicit paths only — never `git add -A` / `git add .` / `git commit -a`.
4. For companion repos, check `.github/workflows/` when present and run the
   repo's build/tests before proposing a PR.
5. If the repo is not in `projects.yaml`, ask the user before treating it as
   managed.
6. Workflow secrets live only in GitHub → Settings → Secrets and variables →
   Actions. Never write them into files, chat, or commits.
