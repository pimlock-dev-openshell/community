#!/usr/bin/env bash
# SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: Apache-2.0

# Open an OpenShell bump pull request in every active extension of the index
# by dispatching each repository's bump-openshell.yml.
#
# usage: scripts/bump-all.sh <version>

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if [[ "$#" -ne 1 ]]; then
  echo "usage: $0 <version>" >&2
  exit 2
fi

while read -r repository; do
  gh workflow run bump-openshell.yml -R "$repository" -f "openshell-version=$1"
  echo "dispatched the bump to OpenShell $1 in $repository"
done < <(python3 -I "$ROOT/scripts/index.py" names --active)
