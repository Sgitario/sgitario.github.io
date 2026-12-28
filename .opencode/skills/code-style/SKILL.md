---
name: code-style
description: "Best practices for writing and reviewing Java, Python, and shell/bash code in blog posts and companion demo repositories. Use when creating or editing .java, .py, or .sh/.bash files, or when a post includes code samples in those languages."
when_to_use: "write java, write python, shell script, bash script, code style, refactor, code review, code sample, best practices"
---

# Code style — Java, Python, shell/bash

Apply the reference for the language you are touching:

- [reference/java.md](reference/java.md)
- [reference/python.md](reference/python.md)
- [reference/shell.md](reference/shell.md)

## Universal rules

1. **Correctness first**: verify snippets compile or run when feasible before
   publishing them in a post or pushing a PR.
2. **Destination-repo tooling wins**: if the target repository has its own
   formatter/linter config (Checkstyle, `.editorconfig`, `pyproject.toml`,
   ShellCheck args), match it. These references are the fallback.
3. **Clear names, small functions, minimal comments** — comment invariants,
   constraints, and workarounds, not the obvious.
4. **English everywhere**: identifiers, comments, logs, and documentation.
5. **No secrets or personal data** in samples — use placeholders.

## Posts with code

- Keep listings short and focused; link to the companion demo repo for the
  full source.
- State versions when behavior depends on them (e.g. "Java 21", "Python 3.12",
  "Bash 5", "POSIX sh").
- The companion demo must match exactly what the post shows — same names,
  same versions, same behavior.
