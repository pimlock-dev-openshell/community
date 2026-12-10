# Rules for projects

A project is one repository built around one use case. It can hold several extensions, such as a supervisor middleware and a gateway interceptor, written in any language. These rules cover every project in this organization. Org owners apply them, and core maintainers sponsor projects.

## Designations

Every project has one designation, recorded in [projects.toml](projects.toml).

| Designation | Meaning | Promise |
| --- | --- | --- |
| Example | It shows how to build a project. It is short so it is easy to read. Base your own project on it, but don't run it as is. | It builds and passes the compatibility check. It gets no support and no security fixes. |
| Supported | It is ready for production use. | It has named maintainers, a release for each OpenShell minor line, and security fixes. |
| Deprecated | We plan to remove it, and we name a replacement if one exists. | We release it for at least two more OpenShell minor lines, with no new features. |
| Archived | Nobody maintains it. | We publish no new releases. The repository is archived, and its images stay available. |

## Accepting a project

Propose a project with the [proposal form](https://github.com/pimlock-dev-openshell/community/issues/new?template=propose-project.yml). A project is accepted when it has:

- A sponsor, a core maintainer who agrees to watch the project and is named in the index.
- A maintainers team with at least one member. Supported projects need at least two.
- A repository created from [repo-template](https://github.com/pimlock-dev-openshell/repo-template), or an existing repository transferred in and changed to match the [repository contract](https://github.com/pimlock-dev-openshell/workflows#project-repository-contract).
- The Apache 2.0 license.
- Passing CI, including the compatibility check against the OpenShell release the organization currently pins.

The sponsor adds the project to the private infra repository, which creates the repository and the maintainers team. Once its CI passes, the sponsor opens the pull request that adds it to the index.

## Repository settings

The infra repository, which only core maintainers can see, applies the same settings to every repository:

- A ruleset on `main` that requires a pull request, an approval from a code owner, and passing DCO and CI checks, and blocks force pushes and deletion.
- The project's maintainers team gets the maintain role. Org owners keep admin, so they can change, transfer, or archive any repository.
- Workflows can use only actions from this organization, from GitHub, and from a short list in infra.

## CI changes

CI runs on the organization's runners, and the release holds a token that can push images. So core maintainers own `.github/` in every project repository, and review every change to its workflows and to `CODEOWNERS`. The project's maintainers own the rest. The daily index check fails when a project's `CODEOWNERS` differs.

## Versioning

- A project version `X.Y.N` works with every OpenShell `X.Y.x`. `X.Y` is the minor line of the OpenShell release in `.openshell-version`.
- The release workflow computes `N`, runs the compatibility check against the release image, pushes `ghcr.io/pimlock-dev-openshell/<name>:X.Y.N` and `:X.Y`, and creates the tag `vX.Y.N` and a GitHub release.
- To install a project for OpenShell `X.Y.x`, use the image tag `:X.Y`, or the newest `vX.Y.N` release.

## Following OpenShell releases

When OpenShell publishes a release, an org owner runs `scripts/bump-all.sh <version>`. It opens a pull request in every active project that pins the release and syncs `proto/`, and runs CI on it. Maintainers merge the pull request and release.

A supported project releases `X.Y.0` within four weeks of OpenShell starting the minor line `X.Y`.

## Changing a designation

- Example to Supported: the maintainers ask, and the sponsor agrees.
- Supported to Deprecated: the maintainers or the sponsor decide. The sponsor also proposes it when a supported project misses the four-week release deadline, or its maintainers don't respond for six weeks.
- Deprecated to Archived: after two more OpenShell minor lines. An org owner archives the repository, and the index keeps the entry with the designation Archived.

Each change is a pull request to [projects.toml](projects.toml) that the sponsor approves.
