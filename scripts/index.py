# SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: Apache-2.0

"""Validate projects.toml and render the projects table in README.md.

usage:
  python3 scripts/index.py check            validate the index, fail if README.md is stale
  python3 scripts/index.py render           rewrite the table in README.md
  python3 scripts/index.py online           also check each repository on GitHub
  python3 scripts/index.py names [--active] print one repository per line

The online check reads GITHUB_TOKEN when set. It fails when a repository is
missing, when its archived state disagrees with its designation, when a project's
extension.toml names it differently, or when its CODEOWNERS does not give
.github/ to core-maintainers and the rest to the project's maintainers.
"""

import json
import os
import re
import sys
import tomllib
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "projects.toml"
README = ROOT / "README.md"
START = "<!-- index:start -->"
END = "<!-- index:end -->"

DESIGNATIONS = ("supported", "example", "deprecated", "archived")
ACTIVE = ("supported", "example", "deprecated")
REQUIRED = ("name", "repository", "designation", "description", "maintainers", "sponsor")
NAME = re.compile(r"^[a-z][a-z0-9-]{1,38}$")
HANDLE = re.compile(r"^@[A-Za-z0-9-]+(/[A-Za-z0-9-]+)?$")


def load():
    with INDEX.open("rb") as file:
        return tomllib.load(file).get("project", [])


def validate(projects):
    errors = []
    seen = set()
    for position, project in enumerate(projects, start=1):
        label = project.get("name", f"entry {position}")
        for key in REQUIRED:
            if not project.get(key):
                errors.append(f"{label}: missing {key}")
        for key in project:
            if key not in REQUIRED and key != "replacement":
                errors.append(f"{label}: unknown key {key}")
        name = project.get("name", "")
        if name and not NAME.match(name):
            errors.append(f"{label}: name must be lowercase letters, digits, and hyphens")
        if name in seen:
            errors.append(f"{label}: duplicate name")
        seen.add(name)
        if project.get("designation") not in DESIGNATIONS:
            errors.append(f"{label}: designation must be one of {', '.join(DESIGNATIONS)}")
        for key in ("maintainers", "sponsor"):
            if project.get(key) and not HANDLE.match(project[key]):
                errors.append(f"{label}: {key} must be a GitHub user or team, such as @user or @org/team")
        if project.get("repository", "").count("/") != 1:
            errors.append(f"{label}: repository must be owner/name")
        if "replacement" in project and project.get("designation") != "deprecated":
            errors.append(f"{label}: only a deprecated project names a replacement")
    return errors


def render(projects):
    order = {designation: position for position, designation in enumerate(DESIGNATIONS)}
    rows = [
        "| Project | Designation | Description | Latest release |",
        "| --- | --- | --- | --- |",
    ]
    for project in sorted(projects, key=lambda item: (order[item["designation"]], item["name"])):
        repository = project["repository"]
        designation = project["designation"].capitalize()
        if project.get("replacement"):
            designation += f", use {project['replacement']}"
        release = (
            f"[![release](https://img.shields.io/github/v/release/{repository}?label=)]"
            f"(https://github.com/{repository}/releases/latest)"
        )
        rows.append(
            f"| [{project['name']}](https://github.com/{repository}) | {designation} "
            f"| {project['description']} | {release} |"
        )
    return "\n".join(rows)


def readme_with(table):
    text = README.read_text()
    before, rest = text.split(START, 1)
    _, after = rest.split(END, 1)
    return f"{before}{START}\n{table}\n{END}{after}"


def github(path):
    request = urllib.request.Request(f"https://api.github.com/{path}")
    request.add_header("Accept", "application/vnd.github+json")
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        request.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return None
        raise


def raw_file(repository, path):
    data = github(f"repos/{repository}/contents/{path}")
    if data is None:
        return None
    request = urllib.request.Request(data["download_url"])
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read()


def codeowners_errors(project, text):
    """Check that core maintainers own .github/ and the maintainers own the rest."""
    core = f"@{project['repository'].split('/')[0]}/core-maintainers"
    default_owners = github_owners = None
    for line in text.splitlines():
        fields = line.split("#", 1)[0].split()
        if not fields:
            continue
        pattern, owners = fields[0], fields[1:]
        # The last matching rule wins, so a later * also covers .github/.
        if pattern == "*":
            default_owners = github_owners = owners
        elif pattern in ("/.github/", "/.github/**", ".github/"):
            github_owners = owners
    errors = []
    if default_owners != [project["maintainers"]]:
        errors.append(f"CODEOWNERS gives * to {default_owners}, the index has {project['maintainers']}")
    if github_owners != [core]:
        errors.append(f"CODEOWNERS gives /.github/ to {github_owners}, it must be {core} alone")
    return errors


def check_online(projects):
    errors = []
    for project in projects:
        name = project["name"]
        repository = github(f"repos/{project['repository']}")
        if repository is None:
            errors.append(f"{name}: repository {project['repository']} not found")
            continue
        archived = project["designation"] == "archived"
        if repository["archived"] != archived:
            state = "archived" if repository["archived"] else "not archived"
            errors.append(f"{name}: repository is {state} but the designation is {project['designation']}")
        if archived:
            continue
        metadata = raw_file(project["repository"], "extension.toml")
        if metadata is None:
            errors.append(f"{name}: repository has no extension.toml")
            continue
        metadata = tomllib.loads(metadata.decode())
        if metadata.get("name") != name:
            errors.append(f"{name}: extension.toml has name = {metadata.get('name')!r}, the index has {name!r}")
        codeowners = raw_file(project["repository"], ".github/CODEOWNERS")
        if codeowners is None:
            errors.append(f"{name}: repository has no .github/CODEOWNERS")
        else:
            errors.extend(f"{name}: {error}" for error in codeowners_errors(project, codeowners.decode()))
        release = github(f"repos/{project['repository']}/releases/latest")
        print(f"{name}: {project['designation']}, latest release {release['tag_name'] if release else 'none'}")
    return errors


def main():
    command = sys.argv[1] if len(sys.argv) > 1 else "check"
    projects = load()
    errors = validate(projects)
    if errors:
        for error in errors:
            print(f"error: {error}", file=sys.stderr)
        return 1

    if command == "names":
        active = "--active" in sys.argv[2:]
        for project in projects:
            if not active or project["designation"] in ACTIVE:
                print(project["repository"])
        return 0

    expected = readme_with(render(projects))
    if command == "render":
        README.write_text(expected)
        print("README.md updated")
        return 0
    if command not in ("check", "online"):
        print(__doc__, file=sys.stderr)
        return 2
    if README.read_text() != expected:
        print("error: README.md is stale; run python3 scripts/index.py render", file=sys.stderr)
        return 1
    print(f"index valid: {len(projects)} projects")

    if command == "online":
        errors = check_online(projects)
        for error in errors:
            print(f"error: {error}", file=sys.stderr)
        return 1 if errors else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
