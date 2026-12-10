# Community

The index of OpenShell extensions in this organization, and the [rules](RULES.md) they follow.

## Extensions

Check an extension's designation before you run it. [RULES.md](RULES.md#designations) defines each one.

<!-- index:start -->
| Extension | Designation | Language | Description | Latest release |
| --- | --- | --- | --- | --- |
| [content-guard](https://github.com/pimlock-dev-openshell/content-guard) | Supported | Rust | Redacts or denies configured terms in HTTP bodies and WebSocket text messages. | [![release](https://img.shields.io/github/v/release/pimlock-dev-openshell/content-guard?label=)](https://github.com/pimlock-dev-openshell/content-guard/releases/latest) |
| [header-stamp](https://github.com/pimlock-dev-openshell/header-stamp) | Example | Python | Adds configured headers and the sandbox name to outgoing HTTP requests. | [![release](https://img.shields.io/github/v/release/pimlock-dev-openshell/header-stamp?label=)](https://github.com/pimlock-dev-openshell/header-stamp/releases/latest) |
<!-- index:end -->

To install an extension for OpenShell `X.Y.x`, use its image tag `:X.Y`, such as `ghcr.io/pimlock-dev-openshell/content-guard:0.1`. Each extension's README shows how to register it with the gateway.

## Proposing an extension

Use the [proposal form](https://github.com/pimlock-dev-openshell/community/issues/new?template=propose-extension.yml). [RULES.md](RULES.md#accepting-an-extension) lists what an extension needs.

## Scripts

| Script | What it does |
| --- | --- |
| `scripts/index.py check` | Validates `extensions.toml` and fails when the table above is stale. CI runs it. |
| `scripts/index.py render` | Rewrites the table above from `extensions.toml`. |
| `scripts/index.py online` | Also checks every repository on GitHub. CI runs it daily. |
| `scripts/apply-settings.sh` | Applies teams, rulesets, and security settings to every repository. Needs an org owner. |
| `scripts/bump-all.sh <version>` | Opens an OpenShell bump pull request in every active extension. |
