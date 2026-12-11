# CLAUDE-INIT.md

Orientation for changing `rob/python-repo-template`, the copier template every new Forge Python repo is born from. Nothing here builds or runs: `template/` (`_subdirectory` in `copier.yml`) is the only part consumer repos receive, and every other file serves this repo alone. Where this file and `docs/` disagree, check the code; parts of `docs/` are stale. Never create or edit `CLAUDE.md` or `AGENTS.md`; gavel compiles them.

This file stays at the repo root. Never add a `CLAUDE-INIT.md` under `template/`: one generic copy would be wrong in every consumer repo. `test_claude_init.py` fails when one appears.

## Commands

- Render the working tree, uncommitted edits included:
  `uvx copier copy --trust --skip-tasks --vcs-ref=HEAD --defaults --data project_name="Gate X" . <empty dir outside the repo>`
  The default is an MCP star; `ci-matrix.toml` lists the answers for every other shape.
- Run this repo's tests from a worktree: `uvx pytest -q -c /dev/null --rootdir=.`. One test: append `test_gitignore_sync.py`. The suites in `tools/` fetch copier, ruff and semgrep, so they need the network.
- Build and test a newborn: CI does it (`template:newborn-python` renders the `newborn = true` case, `star`, runs `tools/birth_refresh.py` over it, then `uv sync --locked` and pytest). `tools/test_render_formatted.py` runs ruff over `star`, `star-no-mcp` and `library`. No CI check runs mypy on a render, so run `uv run mypy src tests` in one after changing rendered source.
- Test an update before landing a change to `copier.yml`: in a scratch clone, render an older tag into a scratch git repo, commit it, then run `uvx copier update --trust --skip-tasks --defaults --vcs-ref=HEAD` there and read `git status`.
- Land: push a branch, open it with `git_pr`, read CI with `repo_ci_logs` (repo + pr). The atoms specific to templates are `template:render-matrix`, `template:newborn-python` and `template:shared-boilerplate`; `python:pytest` runs the root and `tools/` tests.

## Architecture

**How a change reaches a new repo.** The door tags a landing only when both hold: a commit type moves the version (`feat`, `fix`, `perf`, `refactor`, `revert`, `remove`, `deprecate`, or any `!`), and the diff touches `copier.yml` or a non-excluded path under `template/`. argus (`internal/slab/birth`) then serves Backstage births from the newest tag with `--skip-tasks`, and runs `tools/birth_refresh.py` over the render to write `uv.lock`. So `_tasks` run in full only for a hand-run `copier copy --trust`, never in a birth.

**How a change reaches an existing repo.** Renovate opens a `copier` pull in each consumer that runs `copier update` to the new tag. What it changes depends on which group the path is in:

| Group | Paths | On update |
| :-- | :-- | :-- |
| Consumer-owned (`_skip_if_exists`) | `pyproject.toml`, `README.md`, `CONTRIBUTING.md`, `src/**`, `tests/**`, `LICENSES/**`, `rules/**`, `docs/**`, `.python-version`, `.dockerignore` | existing file untouched |
| Template-owned (everything else) | `justfile`, `ruff.toml`, `.gitignore`, `.editorconfig`, `LICENSE`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, `cosign.pub` | three-way merged with local edits |

A change to a consumer-owned file therefore reaches births only; existing repos need one pull each. There are no `_migrations`.

**What renders.** Conditions sit in file and directory names as Jinja: copier drops a path whose rendered segment is empty. `.jinja` files are rendered and lose the suffix; other files are copied byte for byte. Search `template/` by content, because a conditional path does not match its rendered name.

- `variant` (`star`, `library`, `binary`) decides whether the service modules render: settings, health, heartbeat, observability, oneiroi. `copier.yml` computes `service_skeleton` and `runs_process` from it and `mcp`, and file names test those.
- `mcp` (default true) adds `server.py` in any variant, plus the three modules it needs in a library.
- `tooling_only` drops `src/` and `tests/` whole, for a repo whose Python is tooling around another language's product.
- `is_sdk` exists for stellar-core alone. It renders a placeholder `heartbeat.py` so an update does not delete the runner that repo keeps there.
- `sovereign_database` and `db_kind` change only the extras in `template/pyproject.toml.jinja`.

The template ships no Dockerfile, compose file, `star.toml` or workflow.

**CI matrix.** `ci-matrix.toml` is the list of renders `template:render-matrix` checks for `present` and `absent` paths. CI also renders the recorded answers of real consumers, one per distinct shape, so a pull can fail on a `real-rob-<repo>` case that no file here names. A new conditional path needs a `present` entry in one case and an `absent` entry in the others. The atom code is in foundry-tools (`atoms/template/`), not here.

## Traps

- **Two writers on a manifest lose data silently.** `pyproject.toml` was three-way merged until 2026-09-30 while Renovate also wrote it, and the template's copy is always older. Keep every file that Renovate or a toolchain writes in `_skip_if_exists`.
- **`_skip_if_exists` protects content, not existence.** Copier recreates a listed path the consumer deleted, and deletes a file the template stops rendering when the consumer never edited it. That is how an update once deleted stellar-core's own heartbeat runner.
- **`settings.py` must hold every field `heartbeat.py` reads, whatever `mcp` is.** The Kafka fields were once gated on `mcp`, so every `mcp: false` render failed mypy.
- **A fleet package needs two entries:** a source pinned to the `fleet` index in `template/pyproject.toml.jinja`, or uv takes whatever holds the name on public PyPI; and a name in `FLEET_PYPI` in `tools/birth_refresh.py`, or births wait 14 days for each release of it instead of one.
- **The `uv lock` task has no `when:`, so it also runs on update,** and its `command -v uv` guard must stay: Renovate's container has no uv, and a failing task made Renovate discard the whole update.
- **`_exclude` replaces copier's defaults.** The list restates `.git`, `__pycache__` and the rest on purpose; dropping one starts rendering it. `/catalog-info.yaml` is listed because without it an update deletes the consumer's own file when an older template version had rendered one.
- **A `chore`, `docs`, `ci`, `style` or `test` commit under `template/` gets no tag**, so no birth and no update sees it until a later landing is tagged.
- **Omitting `--vcs-ref=HEAD` renders the newest tag**, not your branch, and the render looks fine. Check `_commit` in the rendered answers file.
- **pytest in a worktree under `~/Forge` picks up the workspace `pytest.ini`** and fails to collect `tools/`; `-c /dev/null --rootdir=.` avoids it.
- **`template/.gitignore` is `gitignore.rules` between two marker lines.** Edit both; `test_gitignore_sync.py` compares bytes.
- **The word `pyright` anywhere under `template/` fails `tools/test_no_pyright.py`.** mypy strict is the one type checker.
- **Shared boilerplate is compared with other templates' `main`.** `go-repo-template` is canonical for `CODE_OF_CONDUCT.md`, `LICENSE.jinja`, `SECURITY.md` and `ruff.toml` under `template/`; `config-repo-template` for `.editorconfig`, `cosign.pub` and the answers-file template. Change them there first.
- **Generated copies:** `ruff.toml` and `rules/sast/` (root and `template/`) come from foundry-tools `rulesets emit`. CI scans with its own embedded rules, so editing a copy changes no check and `fleet:ci-config-current` rewrites it.
- **A lint suppression in a rendered source file fails the matrix**, because every repo born from the template would inherit it.
