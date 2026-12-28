# Python best practices

Target Python 3.11+ unless the repo says otherwise. PEP 8 naming and layout.
Format and lint with **Ruff** (`ruff format`, `ruff check --fix`) when the
destination repo has no config of its own.

## Layout and style

- Type hints on public APIs and non-obvious data; use
  `from __future__ import annotations` when it helps.
- Prefer `pathlib` over `os.path`, f-strings over `%`/`.format`,
  `dataclasses` (or pydantic models) for structured data.
- Imports: explicit, grouped (stdlib → third-party → local); no wildcard
  imports, no unused imports.
- 4-space indent; line length per repo config (100 by default).

## Errors and robustness

- Explicit exceptions (`except FileNotFoundError:`) — never bare `except:`
  or `except Exception: pass`.
- Wrap external I/O (network, files, subprocess) with clear error context;
  one failing external call must never crash a whole flow.
- `subprocess`: list argv (never `shell=True`), always `timeout=`, check
  return codes; validate paths built from external input against traversal.
- Use `logging` (not `print`) with lazy formatting: `log.info("x=%s", x)`.

## Testing

- pytest; arrange-act-assert; fixtures over setup boilerplate.
- Cover edge cases: empty input, unicode, failure paths, and timeouts for
  anything touching the network or filesystem.

## Tooling

- Dependencies in `pyproject.toml` (uv/pip-tools lockfiles as the repo
  prefers); never commit virtualenvs or caches.
- Prefer standard library (`argparse`, `http.server`) for small demo
  utilities; add third-party deps only when they earn their weight in a demo.
