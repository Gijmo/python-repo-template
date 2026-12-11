# Architecture

## Layout

```text
copier.yml              questions, _skip_if_exists, _tasks
template/               _subdirectory: the tree that is rendered
ci-matrix.toml          render-matrix cases the door gates every pull on
gitignore.rules         the rules template/.gitignore wraps in its managed block
test_gitignore_sync.py  asserts template/.gitignore equals the wrapped rules
test_claude_init.py     asserts template/ carries no CLAUDE-INIT.md
tools/                  birth_refresh.py, which writes a birth's uv.lock, and the render tests
ownership.toml          who owns each path a repo carries
```

## Render model

```mermaid
flowchart LR
  Q[answers] --> C[copier]
  T[template/] --> C
  C -->|render| R[new repo]
  C -->|_tasks| X[git init, remotes, uv sync, uv lock]
  X --> R
```

- `_subdirectory: template`. Path segments carry Jinja. A segment such as `{% if mcp %}server.py{% endif %}` renders empty when false, and copier skips the file.
- A `.jinja` suffix means the content is templated and the suffix is stripped. Files without it are copied byte for byte (`CODE_OF_CONDUCT.md`, `SECURITY.md`, `cosign.pub`, `justfile`). The `justfile` is deliberately not `.jinja`, because just and Jinja share `{{ }}`.
- `template/src` and `template/tests` are gated by `not tooling_only`. Files under `src/<package>/` are gated by `service_skeleton`, `runs_process`, `mcp`, `oneiroi_stub` and `is_sdk`.
- `service_skeleton` (`variant != 'library'`) and `runs_process` (`variant != 'library' or mcp`) are computed answers (`when: false`), re-derived on update.

## Ownership on update

| Group | Paths | On update |
|---|---|---|
| Star-owned (`_skip_if_exists`) | `pyproject.toml`, `README.md`, `CONTRIBUTING.md`, `src/**`, `tests/**`, `LICENSES/**`, `rules/**`, `docs/**`, `.python-version`, `.dockerignore` | an existing file is untouched |
| Template-owned (the rest) | `justfile`, `ruff.toml`, `.gitignore`, `.editorconfig`, `LICENSE`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, `cosign.pub` | three-way merged with local edits |

A change every star must take to a star-owned file goes out as a fleet sweep, one pull per repo.

## Tasks

`_tasks` run in this order. Tasks marked `copy` run only on `copier copy`, `update` only on update, unmarked on both.

| Task | When |
|---|---|
| `git init`, set `origin` (`https://git.notusmi.com/<name>.git`) and `github` remotes | copy |
| `uv sync --extra dev` | copy |
| `uv lock` (so `uv sync --locked` in the gate never meets a stale lock) | both |

A birth renders with `--skip-tasks` and runs `tools/birth_refresh.py` instead, so all the tasks run only for a hand-run `copier copy --trust`. `uv lock` is skipped where `uv` is absent, as in Renovate's container.

`template/.gitignore` is `gitignore.rules` already wrapped in `# >>> python-repo-template` and `# <<< python-repo-template <<<` markers, so a fresh copy lays the block whole.

## Design decisions in the code

- Skip over merge: `pyproject.toml` is in `_skip_if_exists` because Renovate also writes it, and a three-way merge from the template's older copy would lose data.
- The template renders no governance: gavel compiles `AGENTS.md` and `CLAUDE.md`.
- `variant` (`star`, `library`, `binary`) decides what ships. `mcp` adds `server.py` in any variant, plus the `settings.py`, `health.py` and `heartbeat.py` it needs in a library.
