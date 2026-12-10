# Rules for extensions

These rules cover every extension in this organization. Org owners apply them, and core maintainers sponsor extensions.

## Designations

Every extension has one designation, recorded in [extensions.toml](extensions.toml).

| Designation | Meaning | Promise |
| --- | --- | --- |
| Example | It shows what an extension can do. It is short so it is easy to read. Base your own extension on it, but don't run it as is. | It builds and passes the compatibility check. It gets no support and no security fixes. |
| Supported | It is ready for production use. | It has named maintainers, a release for each OpenShell minor line, and security fixes. |
| Deprecated | We plan to remove it, and we name a replacement if one exists. | We release it for at least two more OpenShell minor lines, with no new features. |
| Archived | Nobody maintains it. | We publish no new releases. The repository is archived, and its images stay available. |

## Accepting an extension

Propose an extension with the [proposal form](https://github.com/pimlock-dev-openshell/community/issues/new?template=propose-extension.yml). An extension is accepted when it has:

- A sponsor, a core maintainer who agrees to watch the extension and is named in the index.
- A maintainers team with at least one member. Supported extensions need at least two.
- A repository created from [repo-template](https://github.com/pimlock-dev-openshell/repo-template), or an existing repository transferred in and changed to match the [repository contract](https://github.com/pimlock-dev-openshell/workflows#extension-repository-contract).
- The Apache 2.0 license.
- Passing CI, including the compatibility check against the OpenShell release the organization currently pins.

The sponsor adds the extension to [infra](https://github.com/pimlock-dev-openshell/infra#adding-an-extension), which creates the repository and the maintainers team. Once its CI passes, the sponsor opens the pull request that adds it to the index.

## Repository settings

[infra](https://github.com/pimlock-dev-openshell/infra) applies the same settings to every repository:

- A ruleset on `main` that requires a pull request, an approval from a code owner, and passing DCO and CI checks, and blocks force pushes and deletion.
- The extension's maintainers team gets the maintain role. Org owners keep admin, so they can change, transfer, or archive any repository.
- Workflows can use only actions from this organization, from GitHub, and from a short list in infra.

## CI changes

CI runs on the organization's runners, and the release holds a token that can push images. So core maintainers own `.github/` in every extension repository, and review every change to its workflows and to `CODEOWNERS`. The extension's maintainers own the rest. The daily index check fails when an extension's `CODEOWNERS` differs.

## Versioning

- An extension version `X.Y.N` works with every OpenShell `X.Y.x`. `X.Y` is the minor line of the OpenShell release in `.openshell-version`.
- The release workflow computes `N`, runs the compatibility check against the release image, pushes `ghcr.io/pimlock-dev-openshell/<name>:X.Y.N` and `:X.Y`, and creates the tag `vX.Y.N` and a GitHub release.
- To install an extension for OpenShell `X.Y.x`, use the image tag `:X.Y`, or the newest `vX.Y.N` release.

## Following OpenShell releases

When OpenShell publishes a release, an org owner runs `scripts/bump-all.sh <version>`. It opens a pull request in every active extension that pins the release and syncs `proto/`, and runs CI on it. Maintainers merge the pull request and release.

A supported extension releases `X.Y.0` within four weeks of OpenShell starting the minor line `X.Y`.

## Changing a designation

- Example to Supported: the maintainers ask, and the sponsor agrees.
- Supported to Deprecated: the maintainers or the sponsor decide. The sponsor also proposes it when a supported extension misses the four-week release deadline, or its maintainers don't respond for six weeks.
- Deprecated to Archived: after two more OpenShell minor lines. An org owner archives the repository, and the index keeps the entry with the designation Archived.

Each change is a pull request to [extensions.toml](extensions.toml) that the sponsor approves.
