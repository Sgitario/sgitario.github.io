# Shell / bash best practices

Prefer **bash** explicitly (`#!/usr/bin/env bash`). Stay POSIX (`#!/bin/sh`)
only when a script must run under `sh`/dash. Every script should pass
**ShellCheck** (`shellcheck <script>`) with no warnings when available.

## Robustness

- Strict mode at the top of every bash script:

  ```bash
  #!/usr/bin/env bash
  set -euo pipefail
  ```

- Quote **all** variable expansions: `"$var"`, `"$(cmd)"`, `"${arr[@]}"`.
- Fail early: validate arguments and environment with a clear error message
  and non-zero exit.
- Use `mktemp` for temp files and clean up with a trap:

  ```bash
  tmpdir="$(mktemp -d)"
  trap 'rm -rf "$tmpdir"' EXIT
  ```

- Set timeouts on anything that can hang: `curl --max-time`,
  `timeout <seconds> <cmd>`.

## Safety

- Never `eval` on external input; avoid backticks — use `$(...)`.
- Never pipe curl into bash; download, inspect, then run.
- No secrets in scripts or command lines — read them from environment
  variables or files with restricted permissions (`chmod 600`).
- Do not parse `ls`; use globs. Handle filenames with spaces via
  `find -print0` + `while IFS= read -r -d '' f`.
- Reference script assets relative to the script:
  `cd "$(dirname "$0")"` or a computed `SCRIPT_DIR`.

## Style

- Lowercase variables for locals, `local` inside functions; UPPERCASE only
  for exported/environment constants.
- Functions for anything used twice or longer than ~15 lines; use a `main()`
  entry pattern.
- `[[ ]]` in bash; plain `[ ]` only for POSIX scripts.
- Long options in scripts (`--force`); short options are fine interactively.
- Print errors to stderr (`echo "error" >&2`) and exit non-zero.
- A `--help`/usage function for any script taking more than one argument.
