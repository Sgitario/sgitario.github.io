# Code style (agent output)

When creating or editing Java, Python, or shell/bash files — in this repo or
in any managed companion repository — load the **code-style** skill
(`@code-style`) and follow `.opencode/skills/code-style/reference/<language>.md`
for the language in question. That is the only style source for
agent-generated code when the destination repo has no config of its own.

Core principles regardless of language:

- Clear names, small focused functions, obvious control flow.
- Comment only what matters: invariants, security/performance constraints,
  public contracts, workarounds.
- Prefer standard tooling: Ruff (Python), Checkstyle / Google Java Style
  (Java), ShellCheck (shell).
- Destination-repo CI, formatters, and pre-commit hooks are authoritative
  when present — match them before these references.
- English everywhere: identifiers, comments, logs, and documentation.
