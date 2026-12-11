# python-repo-template

A [copier](https://copier.readthedocs.io) template that scaffolds a standard Forge Python project: a FastMCP service, a published wheel, or a release-binary CLI.

Documentation lives in `docs/` and is served by Backstage TechDocs:
[overview](docs/index.md), [architecture](docs/architecture.md), [operations](docs/operations.md), [reference](docs/reference.md), [development](docs/development.md).

## Quickstart

```bash
copier copy --trust https://git.notusmi.com/rob/python-repo-template my-new-service
cd my-new-service && copier update --trust   # later, to take template changes
```

`--trust` is required because the template runs setup tasks.
