# Development

You are editing a generator, not a service. There is nothing to `uv sync` or run at the repo root.

## Layout

See [Architecture](architecture.md#layout). Orientation for AI sessions lives in [`CLAUDE-INIT.md`](https://git.notusmi.com/rob/python-repo-template/src/branch/main/CLAUDE-INIT.md).

## Checks

The door runs the gate on every pull. It has two parts:

1. The commit stage over the source repo. `copier.yml` must parse as YAML, `ci-matrix.toml` as TOML, with no conflict markers and no secrets. `template/` is excluded because it is Jinja source.
2. The render matrix from `ci-matrix.toml`, run through `template-ci.yml` in `foundry-stocks`. Each case is rendered with `--trust --skip-tasks --vcs-ref=HEAD`, its `present` and `absent` files are asserted, and every rendered `.toml` and `.json` is parsed.

Adding a variant means adding a `[[case]]` to `ci-matrix.toml`. You do not edit a workflow.

The repo also carries two pytest files, `test_gitignore_sync.py` (the template `.gitignore` must equal the wrapped `gitignore.rules`) and the tests under `tools/`:

```bash
uv run --with pytest pytest test_gitignore_sync.py tools
```

For a full check that a stamp builds, render one and run its gate:

```bash
copier copy --trust . /tmp/smoke-test --data project_name="Smoke Test" --defaults
cd /tmp/smoke-test && uv sync --extra dev && uv run pytest
```

Re-render with each answer combination that your edit touches (`variant`, `mcp`, `core_backed`, `sovereign_database`, `tooling_only`).

## Changing the template

- A new rendered file that stars own after birth goes in `_skip_if_exists` in `copier.yml`.
- A change that existing stars must take needs a `_migrations` entry with a version and a spec in `migrations/`, run through `tools/copier_migrate.py`.
- Changing `template/.gitignore` means editing `gitignore.rules`, rewrapping, and adding a migration that re-runs `managed-block`.

## Commits and landing

Commit messages follow the Forge changelog grammar (`feat(scope):`, `fix(scope):`, `docs:`). Work on a branch in a worktree (`forge-git wt python-repo-template <branch>`). Land through the door with `git_pr` action `open`; it merges on green with a two-parent merge. Squash merges are not allowed and nothing commits to `main` directly.
