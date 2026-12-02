# Architecture

## Layout

```text
copier.yml              questions, _skip_if_exists, _tasks
template/               _subdirectory: the tree that is rendered
ci-matrix.toml          render-matrix cases the door gates every pull on
gitignore.rules         the rules template/.gitignore wraps in its managed block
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
```

- `_subdirectory: template`. Path segments carry Jinja. A segment such as `{% if mcp %}server.py{% endif %}` renders empty when false, and copier skips the file.
- A `.jinja` suffix means the content is templated and the suffix is stripped. Files without it are copied byte for byte (`CODE_OF_CONDUCT.md`, `SECURITY.md`, `cosign.pub`, `justfile`, `cliff.toml`). The `justfile` is deliberately not `.jinja`, because just and Jinja share `{{ }}`.
- `template/src` and `template/tests` are gated by `not tooling_only`. Files under `src/<package>/` are gated by `service_skeleton`, `runs_process`, `mcp`, `oneiroi_stub` and `is_sdk`.
- `service_skeleton` (`variant != 'library'`) and `runs_process` (`variant != 'library' or mcp`) are computed answers (`when: false`), re-derived on update.

## Ownership on update

`_skip_if_exists` lists every rendered path, including `pyproject.toml`, `.gitignore`, `justfile`, `catalog-info.yaml`, `src/**`, `tests/**`, `.github/**`, `rules/**` and `cosign.pub`. After birth the star owns them. A change every star must take goes out as a fleet sweep, one pull per repo.

## Tasks

`_tasks` run in this order. Tasks marked `copy` run only on `copier copy`, `update` only on update, unmarked on both.

| Task | When |
|---|---|
| `git init`, set `origin` (`https://git.notusmi.com/<service_name>.git`) and `github` remotes | copy |
| `uv sync --extra dev` | copy |
| `uv lock` (so `uv sync --locked` in the gate never meets a stale lock) | both |
| `copier copy` of `foundry-stocks` over the stamp (governance layer) | copy |
| `specify init`, disable `agent-context`, re-lay the plan skill, `specify preset resolve speckit.plan`, grep check | copy |

`.gitignore` is in `_skip_if_exists`. Removing it from the list makes copier die with "Interactive session required" on a seeded tree. `template/.gitignore` is `gitignore.rules` already wrapped in `# >>> python-repo-template` and `# <<< python-repo-template <<<` markers, so a fresh copy lays the block whole.

## Design decisions in the code

- Skip over merge: `pyproject.toml` was once a three-way merge seam guarded by a manifest guard that was deleted. The comment block in `copier.yml` records why the seam closed.
- Governance (`.claude/`, `AGENTS.md`) is not a copier task of this template's own files. It is laid by the `foundry-stocks` copy task and by gavel.
- `variant` (`star`, `library`, `binary`) decides what ships. `mcp` only decides whether `server.py` exists.
