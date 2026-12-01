# Architecture

## Layout

```text
copier.yml              questions, _skip_if_exists, _tasks, _migrations
template/               _subdirectory: the tree that is rendered
tools/copier_migrate.py the one command every _migrations entry runs
migrations/*.json       specs read by copier_migrate.py
ci-matrix.toml          render-matrix cases the door gates every pull on
gitignore.rules         rules merged into a stamp's .gitignore managed block
test_gitignore_sync.py  asserts template/.gitignore equals the wrapped rules
```

## Render model

```mermaid
flowchart LR
  Q[answers] --> C[copier]
  T[template/] --> C
  C -->|render| R[new repo]
  C -->|_tasks| X[git init, remotes, uv sync, foundry-stocks, specify]
  X --> R
  M[_migrations] -->|copier update| R
```

- `_subdirectory: template`. Path segments carry Jinja. A segment such as `{% if mcp %}server.py{% endif %}` renders empty when false, and copier skips the file.
- A `.jinja` suffix means the content is templated and the suffix is stripped. Files without it are copied byte for byte (`CODE_OF_CONDUCT.md`, `SECURITY.md`, `cosign.pub`, `justfile`, `cliff.toml`). The `justfile` is deliberately not `.jinja`, because just and Jinja share `{{ }}`.
- `template/src` and `template/tests` are gated by `not tooling_only`. Files under `src/<package>/` are gated by `service_skeleton`, `runs_process`, `mcp`, `oneiroi_stub` and `is_sdk`.
- `service_skeleton` (`variant != 'library'`) and `runs_process` (`variant != 'library' or mcp`) are computed answers (`when: false`), re-derived on update.
- `template/{% if core_backed %}cosign.pub{% endif %}` and `template/cosign.pub` render to the same path with identical bytes.

## Ownership on update

`_skip_if_exists` lists every rendered path, including `pyproject.toml`, `.gitignore`, `justfile`, `catalog-info.yaml`, `src/**`, `tests/**`, `.github/**`, `rules/**` and `cosign.pub`. After birth the star owns them. A change every star must take rides a versioned migration.

## Tasks

`_tasks` run in this order. Tasks marked `copy` run only on `copier copy`, `update` only on update, unmarked on both.

| Task | When |
|---|---|
| Stamp SPDX headers on every `*.py` | update |
| Append `[tool.ruff.lint.flake8-copyright]` to `pyproject.toml` | update, not `tooling_only` |
| `git rm` retired `compose.yaml` and `infra/` (skipped if locally modified) | update, `mcp` |
| `git init`, set `origin` (`https://git.notusmi.com/<service_name>.git`) and `github` remotes | copy |
| `uv sync --extra dev` | copy |
| `uv lock` (so `uv sync --locked` in the gate never meets a stale lock) | both |
| `copier copy` of `foundry-stocks` over the stamp (governance layer) | copy |
| `specify init`, disable `agent-context`, re-lay the plan skill, `specify preset resolve speckit.plan`, grep check | copy |
| `copier_migrate.py managed-block .gitignore` | copy |

The `.gitignore` is seeded before the first render by the cast conform arm, so it is in `_skip_if_exists`. Removing it from the list makes copier die with "Interactive session required". The managed-block task merges `gitignore.rules` between `# >>> python-repo-template` and `# <<< python-repo-template <<<` markers instead. Everything outside the markers belongs to the repo.

## Migrations

`copier_migrate.py` has verbs `retire`, `replace`, `swap`, `recipes`, `managed-block` and `referee` (`referee` guards `package.json` keys and is unused by this template). `retire`, `replace` and `swap` read a JSON spec from `migrations/` and act only on files whose sha256 matches a known rendering, so a locally edited file is left alone with a message.

| Version | Effect |
|---|---|
| v0.20.2, v0.25.13, v0.34.0 | swap `justfile` recipes; v0.34.0 also retires `.pre-commit-config.yaml` |
| v0.32.0, v0.39.1 | refresh the `.gitignore` managed block |
| v0.44.2 | swap the SAST rule file |
| v0.45.0 | replace `cosign.pub` (fleet-cosign-1 to fleet-cosign-2) |

## Design decisions in the code

- Skip plus migrations over merge: `pyproject.toml` was once a three-way merge seam guarded by a manifest guard that was deleted. The comment block in `copier.yml` records why the seam closed.
- Governance (`.claude/`, `AGENTS.md`) is not a copier task of this template's own files. It is laid by the `foundry-stocks` copy task and by gavel.
- `variant` (`star`, `library`, `binary`) decides what ships. `mcp` only decides whether `server.py` exists.
