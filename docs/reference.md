# Reference

This repo has no MCP verbs, REST routes or CLI of its own beyond `tools/copier_migrate.py`. Its public surface is the copier question set, the render matrix and the files a stamp contains.

## Questions

Defined in `copier.yml`. Computed answers (`when: false`) are never asked.

| Question | Type | Default | Asked when |
|---|---|---|---|
| `project_name` | str | none | always |
| `package_name` | str | snake_case of `project_name` | always |
| `service_name` | str | kebab-case of `project_name` | always |
| `description` | str | `A standard Forge Python project.` | always |
| `variant` | choice | `star` | always. `star` ships a container, `library` a wheel, `binary` a release binary. |
| `is_sdk` | bool | `false` | always. True only in the retired `stellar_core` SDK repo. |
| `tooling_only` | bool | `false` | always. True gates `src/` and `tests/` out entirely. |
| `service_skeleton` | bool | `variant != 'library'` | computed |
| `runs_process` | bool | `variant != 'library' or mcp` | computed |
| `package_dir` | str | `.` | `variant == 'library'` |
| `mcp` | bool | `true` | always |
| `core_backed` | bool | `false` | always |
| `oneiroi_stub` | bool | `true` | `mcp` |
| `core_base_tag` | str | `v0.1.0` | `mcp and core_backed` |
| `core_version` | str | `v0.2.0` | `mcp and core_backed` |
| `sovereign_database` | bool | `false` | `mcp` |
| `db_kind` | choice | `postgres` (or `pgvector`) | `mcp and sovereign_database` |
| `port` | int | `8000` | `variant == 'star' and mcp` |
| `verb_prefix` | str | empty | `mcp` |
| `critical_modules` | str | empty | always |
| `author_name` | str | `Rob Fischer` | always |
| `year` | int | `2026` | always |
| `charter` | str | `description` | always |
| `cluster` | str | `pantheon` | always |
| `star_namespace` | str | `package_name` | always |
| `substrate_kind` | str | `container` | always |
| `interstellar` | bool | `false` | always |

## Rendered files

| Path under `template/` | Rendered when |
|---|---|
| `pyproject.toml.jinja`, `README.md.jinja`, `CONTRIBUTING.md.jinja`, `LICENSE.jinja`, `catalog-info.yaml.jinja`, `mkdocs.yml.jinja`, `docs/index.md.jinja` | always |
| `justfile`, `cliff.toml`, `.editorconfig`, `.python-version`, `.gitignore`, `cosign.pub`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, `LICENSES/`, `.github/`, `rules/sast/dataflow.yml` | always |
| `.dockerignore` | `variant == 'star'` |
| `src/<package>/__init__.py` and `tests/` (`conftest.py`, `test_network_guard.py`, `__init__.py`, `test_smoke.py` unless `is_sdk`) | `not tooling_only` |
| `src/<package>/settings.py`, `health.py` | `runs_process and not is_sdk` |
| `src/<package>/heartbeat.py` | `runs_process or is_sdk` |
| `src/<package>/observability.py` | `service_skeleton and not is_sdk` |
| `src/<package>/oneiroi.py` | `service_skeleton and oneiroi_stub and not is_sdk` |
| `src/<package>/server.py` | `mcp` |
| `.copier-answers.yml` | always |

## Settings a stamp reads

Prefix is `<PACKAGE_NAME>_` in upper case.

| Variable | Default | Meaning |
|---|---|---|
| `LOG_LEVEL` | `INFO` | log level |
| `OTEL_ENDPOINT` | `http://hemera-otelcol:4318` | OTLP collector |
| `OTEL_ENABLED` | `true` | set false to silence export |
| `KAFKA_BOOTSTRAP` | `localhost:9092` | redpanda broker for the heartbeat |
| `HEARTBEAT_TOPIC` | `<service_name>._ops.heartbeat` | heartbeat topic |
| `HOST`, `PORT` | `127.0.0.1`, the `port` answer | listen address (`mcp` only). Set `HOST=0.0.0.0` for a reachable deploy. |
| `ALLOWED_HOSTS` | empty | comma list; enables DNS-rebinding protection when set |

## tools/copier_migrate.py

```text
copier_migrate.py {retire|swap|replace|recipes} PATH --spec SPEC.json
copier_migrate.py managed-block PATH --rules RULES --name NAME [--note TEXT ...]
copier_migrate.py referee PATH --prev PREV
```

It always exits 0 unless the invocation itself is wrong. Specs live in `migrations/`.

## ci-matrix.toml

One `[[case]]` per answer combination: `star`, `star-no-mcp`, `library`, `library-mcp`, `is-sdk`, `tooling-only`, `sovereign-db`, `core-backed`. Each case has `name`, `answers`, `present` and `absent` path lists. The top-level `parse` list names the globs whose rendered files must parse as TOML or JSON.
