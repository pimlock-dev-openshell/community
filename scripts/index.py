# SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: Apache-2.0

"""Validate extensions.toml and render the extensions table in README.md.

usage:
  python3 scripts/index.py check            validate the index, fail if README.md is stale
  python3 scripts/index.py render           rewrite the table in README.md
  python3 scripts/index.py online           also check each repository on GitHub
  python3 scripts/index.py names [--active] print one repository per line

The online check reads GITHUB_TOKEN when set. It fails when a repository is
missing, when its archived state disagrees with its designation, when an
extension's extension.toml disagrees with the index, or when its CODEOWNERS
does not give .github/ to core-maintainers and the rest to the extension's
maintainers.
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
INDEX = ROOT / "extensions.toml"
README = ROOT / "README.md"
START = "<!-- index:start -->"
END = "<!-- index:end -->"

DESIGNATIONS = ("supported", "example", "deprecated", "archived")
ACTIVE = ("supported", "example", "deprecated")
KINDS = ("supervisor-middleware",)
LANGUAGES = ("python", "rust")
REQUIRED = ("name", "repository", "designation", "kind", "language", "description", "maintainers", "sponsor")
NAME = re.compile(r"^[a-z][a-z0-9-]{1,38}$")
HANDLE = re.compile(r"^@[A-Za-z0-9-]+(/[A-Za-z0-9-]+)?$")


def load():
    with INDEX.open("rb") as file:
        return tomllib.load(file).get("extension", [])


def validate(extensions):
    errors = []
    seen = set()
    for position, extension in enumerate(extensions, start=1):
        label = extension.get("name", f"entry {position}")
        for key in REQUIRED:
            if not extension.get(key):
                errors.append(f"{label}: missing {key}")
        for key in extension:
            if key not in REQUIRED and key != "replacement":
                errors.append(f"{label}: unknown key {key}")
        name = extension.get("name", "")
        if name and not NAME.match(name):
            errors.append(f"{label}: name must be lowercase letters, digits, and hyphens")
        if name in seen:
            errors.append(f"{label}: duplicate name")
        seen.add(name)
        if extension.get("designation") not in DESIGNATIONS:
            errors.append(f"{label}: designation must be one of {', '.join(DESIGNATIONS)}")
        if extension.get("kind") not in KINDS:
            errors.append(f"{label}: kind must be one of {', '.join(KINDS)}")
        if extension.get("language") not in LANGUAGES:
            errors.append(f"{label}: language must be one of {', '.join(LANGUAGES)}")
        for key in ("maintainers", "sponsor"):
            if extension.get(key) and not HANDLE.match(extension[key]):
                errors.append(f"{label}: {key} must be a GitHub user or team, such as @user or @org/team")
        if extension.get("repository", "").count("/") != 1:
            errors.append(f"{label}: repository must be owner/name")
        if "replacement" in extension and extension.get("designation") != "deprecated":
            errors.append(f"{label}: only a deprecated extension names a replacement")
    return errors


def render(extensions):
    order = {designation: position for position, designation in enumerate(DESIGNATIONS)}
    rows = [
        "| Extension | Designation | Language | Description | Latest release |",
        "| --- | --- | --- | --- | --- |",
    ]
    for extension in sorted(extensions, key=lambda item: (order[item["designation"]], item["name"])):
        repository = extension["repository"]
        designation = extension["designation"].capitalize()
        if extension.get("replacement"):
            designation += f", use {extension['replacement']}"
        release = (
            f"[![release](https://img.shields.io/github/v/release/{repository}?label=)]"
            f"(https://github.com/{repository}/releases/latest)"
        )
        rows.append(
            f"| [{extension['name']}](https://github.com/{repository}) | {designation} "
            f"| {extension['language'].capitalize()} | {extension['description']} | {release} |"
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


def codeowners_errors(extension, text):
    """Check that core maintainers own .github/ and the maintainers own the rest."""
    core = f"@{extension['repository'].split('/')[0]}/core-maintainers"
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
    if default_owners != [extension["maintainers"]]:
        errors.append(f"CODEOWNERS gives * to {default_owners}, the index has {extension['maintainers']}")
    if github_owners != [core]:
        errors.append(f"CODEOWNERS gives /.github/ to {github_owners}, it must be {core} alone")
    return errors


def check_online(extensions):
    errors = []
    for extension in extensions:
        name = extension["name"]
        repository = github(f"repos/{extension['repository']}")
        if repository is None:
            errors.append(f"{name}: repository {extension['repository']} not found")
            continue
        archived = extension["designation"] == "archived"
        if repository["archived"] != archived:
            state = "archived" if repository["archived"] else "not archived"
            errors.append(f"{name}: repository is {state} but the designation is {extension['designation']}")
        if archived:
            continue
        metadata = raw_file(extension["repository"], "extension.toml")
        if metadata is None:
            errors.append(f"{name}: repository has no extension.toml")
            continue
        metadata = tomllib.loads(metadata.decode())
        for key in ("name", "kind", "language"):
            if metadata.get(key) != extension[key]:
                errors.append(f"{name}: extension.toml has {key} = {metadata.get(key)!r}, the index has {extension[key]!r}")
        codeowners = raw_file(extension["repository"], ".github/CODEOWNERS")
        if codeowners is None:
            errors.append(f"{name}: repository has no .github/CODEOWNERS")
        else:
            errors.extend(f"{name}: {error}" for error in codeowners_errors(extension, codeowners.decode()))
        release = github(f"repos/{extension['repository']}/releases/latest")
        print(f"{name}: {extension['designation']}, latest release {release['tag_name'] if release else 'none'}")
    return errors


def main():
    command = sys.argv[1] if len(sys.argv) > 1 else "check"
    extensions = load()
    errors = validate(extensions)
    if errors:
        for error in errors:
            print(f"error: {error}", file=sys.stderr)
        return 1

    if command == "names":
        active = "--active" in sys.argv[2:]
        for extension in extensions:
            if not active or extension["designation"] in ACTIVE:
                print(extension["repository"])
        return 0

    expected = readme_with(render(extensions))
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
    print(f"index valid: {len(extensions)} extensions")

    if command == "online":
        errors = check_online(extensions)
        for error in errors:
            print(f"error: {error}", file=sys.stderr)
        return 1 if errors else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
