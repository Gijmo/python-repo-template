# Development

You are editing a generator, not a service. There is nothing to `uv sync` or run at the repo root.

## Layout

See [Architecture](architecture.md#layout). Orientation for AI sessions lives in `CLAUDE-INIT.md` at the repo root.

## Checks

Push the branch: the door runs its CI lanes on the cluster, and `git_pr` waits for them. `repo_ci_logs` reads the result. The checks specific to a template live in the `foundry-tools` repo, under `atoms/template/`:

| Atom | Checks |
|---|---|
| `template:render-matrix` | Renders every case in `ci-matrix.toml`, and the recorded answers of real consumers, at HEAD. It asserts each case's `present` and `absent` paths and parses the rendered `.toml` and `.json`. |
| `template:newborn-python` | Renders the `newborn = true` case, runs `tools/birth_refresh.py` over it, then builds and tests the result. |
| `template:shared-boilerplate` | Compares the boilerplate files shared between the templates. |

Adding a variant means adding a `[[case]]` to `ci-matrix.toml`.

`python:pytest` runs the repo's own tests: `test_gitignore_sync.py`, `test_claude_init.py` and the suites under `tools/`. To run them by hand from a worktree (the `tools/` suites need the network):

```bash
uvx pytest -q -c /dev/null --rootdir=.
```

To look at a render of the working tree, uncommitted edits included, use an empty directory outside the repo. Without `--vcs-ref=HEAD`, copier renders the newest tag instead of your branch.

```bash
uvx copier copy --trust --skip-tasks --vcs-ref=HEAD --defaults --data project_name="Smoke Test" . <empty dir>
```

Re-render with each answer combination that your edit touches (`variant`, `mcp`, `sovereign_database`, `tooling_only`).

## Changing the template

- A new rendered file that stars own after birth goes in `_skip_if_exists` in `copier.yml`.
- A change that existing stars must take to a skipped file goes out as a fleet sweep, one pull per repo. The template carries no migrations.
- A landing is tagged, and so reaches births and updates, only when a commit type moves the version (`feat`, `fix`, `refactor` and the like) and the diff touches `copier.yml` or `template/`. A `docs` or `chore` change under `template/` waits for the next tagged landing.
- Changing `template/.gitignore` means editing `gitignore.rules` and rewrapping (`test_gitignore_sync.py` fails on drift).

## Commits and landing

Commit messages follow the Forge changelog grammar (`feat(scope):`, `fix(scope):`, `docs:`). Work on a branch in a worktree (`forge-git wt python-repo-template <branch>`). Land through the door with `git_pr` action `open`; it merges on green with a two-parent merge. Squash merges are not allowed and nothing commits to `main` directly.
