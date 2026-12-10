# Community

The index of OpenShell community projects in this organization, and the [rules](RULES.md) they follow. Each project is one repository built around one use case, and can hold several extensions.

## Projects

Check a project's designation before you run it. [RULES.md](RULES.md#designations) defines each one.

<!-- index:start -->
| Project | Designation | Description | Latest release |
| --- | --- | --- | --- |
| [content-guard](https://github.com/pimlock-dev-openshell/content-guard) | Supported | Redacts or denies configured terms in HTTP bodies and WebSocket text messages. | [![release](https://img.shields.io/github/v/release/pimlock-dev-openshell/content-guard?label=)](https://github.com/pimlock-dev-openshell/content-guard/releases/latest) |
| [header-stamp](https://github.com/pimlock-dev-openshell/header-stamp) | Example | Adds configured headers and the sandbox name to outgoing HTTP requests. | [![release](https://img.shields.io/github/v/release/pimlock-dev-openshell/header-stamp?label=)](https://github.com/pimlock-dev-openshell/header-stamp/releases/latest) |
<!-- index:end -->

To install a project for OpenShell `X.Y.x`, use its image tag `:X.Y`, such as `ghcr.io/pimlock-dev-openshell/content-guard:0.1`. Each project's README shows how to register its extensions with the gateway.

## Proposing a project

Use the [proposal form](https://github.com/pimlock-dev-openshell/community/issues/new?template=propose-project.yml). [RULES.md](RULES.md#accepting-a-project) lists what a project needs.

Core maintainers manage repositories, teams, access, and rulesets in a private infra repository.

## Scripts

| Script | What it does |
| --- | --- |
| `scripts/index.py check` | Validates `projects.toml` and fails when the table above is stale. CI runs it. |
| `scripts/index.py render` | Rewrites the table above from `projects.toml`. |
| `scripts/index.py online` | Also checks every repository on GitHub. CI runs it daily. |
| `scripts/bump-all.sh <version>` | Opens an OpenShell bump pull request in every active project. |
