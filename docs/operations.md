# Operations

This repo is not deployed. There is no flux manifest, no image, no health endpoint, no metrics and no alerts. It is consumed from git.

## Where it is read

| Consumer | How |
|---|---|
| New repo birth | `copier copy` against `https://git.notusmi.com/rob/python-repo-template` |
| Existing stars | `copier update` inside the star; copier resolves the newest tag of this repo |
| The door | runs the render matrix on every pull (see [Development](development.md)) |

## Tools a stamp needs

`git`, `uv` and `copier >= 9.0.0` on `PATH`. Packages `forge-testkit` resolve from the fleet devpi index (`packages.notusmi.com/pypi/fleet/prod/`), so a stamp needs network access to the fleet.

Secrets: none. `cosign.pub` is a public key.

## Failure modes

| Symptom | Cause | Action |
|---|---|---|
| "Interactive session required" | A seeded file collides with a rendered one that is not in `_skip_if_exists` | Add the rendered path to `_skip_if_exists`. |
| Whole stamp vanishes | A task failed; copier rolls back | Read the failing task's output and rerun. |
| `uv sync --locked` fails in a star after update | Stale `uv.lock` | The `uv lock` task ran before; rerun `uv lock` and commit. |
| A star missed a template change | Existing files are skipped on update | Sweep the fleet, one pull per repo. |
| `.claude/` already tracked | Ignore rules do not evict tracked files | `git rm -r --cached .claude`. |
