# python-repo-template

A [copier](https://copier.readthedocs.io) template that scaffolds a standard Forge Python project: a FastMCP streamable-HTTP service (a star), a published wheel, or a release-binary CLI. What `template/` renders is the Forge Python service-repo standard.

This repo is the generator, not a service. It has no `pyproject.toml`, no package and no tests of its own beyond two tool tests. Nothing runs from it in a cluster.

| | |
|---|---|
| Kind | Component, type `config`, lifecycle `experimental` |
| Owner | `group:default/rob` |
| System | `python-repo-template` |
| Runs | Nowhere. It is read by `copier copy` and `copier update` on a developer machine or in the birth flow. |
| Callers | `backstage_birth` and a person running `copier copy`; every existing Python star through `copier update`. |
| Calls | `foundry-stocks` (a `copier copy` task lays the AI/governance layer), `git`, `uv`, `specify` (spec-kit), `uvx` |

## Quickstart

```bash
copier copy https://git.notusmi.com/rob/python-repo-template my-new-service
cd my-new-service
```

Copier asks the questions listed in the [reference](reference.md#questions), renders `template/` into the destination, then runs the [post-copy tasks](architecture.md#tasks). A failed task rolls back the whole stamp.

Update an existing repo:

```bash
cd my-new-service
copier update
```

An update adds files the repo never had. It rewrites nothing else: every rendered path is in `_skip_if_exists`, so changes to existing files reach a star only through a fleet sweep.

## What a stamped repo contains

- `src/<package>/` PEP 621 layout, hatchling build, version single-sourced from `__init__.py`.
- For a service (`variant: star`, or any variant that runs a process): `settings.py`, `health.py`, `heartbeat.py`; for any non-library variant also `observability.py`, and `oneiroi.py` when `mcp` and `oneiroi_stub`.
- When `mcp`: `server.py`, a stateless FastMCP streamable-HTTP server with no tools registered; the star adds its own.
- `tests/` with a smoke test and an autouse no-network guard.
- `pyproject.toml` with ruff `select = ["ALL"]`, mypy strict, pytest with coverage.
- `justfile`, `cliff.toml`, `rules/sast/fleet-python.yml` and `ruff.toml` (inert copies of the CI rulesets), `cosign.pub`, `catalog-info.yaml`, `mkdocs.yml` and `docs/index.md` (a TechDocs site), and the community files (LICENSE, CONTRIBUTING, SECURITY, CODE_OF_CONDUCT).
- `.dockerignore` for `variant: star`.

The Dockerfile, `compose.yaml`, `star.toml` and CI workflows are not rendered. The door derives the image, the lanes and `star.toml`.
