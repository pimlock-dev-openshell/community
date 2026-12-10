#!/usr/bin/env bash
# SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: Apache-2.0

# Apply the organization's repository settings from RULES.md to the
# infrastructure repositories and to every active extension in the index:
# maintainers teams, a ruleset on main, and private vulnerability reporting.
# Needs an org owner's gh login with the admin:org scope.
#
# usage: scripts/apply-settings.sh

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ORG="pimlock-dev-openshell"
# GitHub Actions app id, so only Actions can satisfy the required checks.
ACTIONS_APP_ID=15368
CORE_TEAM="core-maintainers"

ensure_team() {
  local team="$1" description="$2"
  if ! gh api "orgs/$ORG/teams/$team" --silent 2>/dev/null; then
    gh api -X POST "orgs/$ORG/teams" -f name="$team" -f description="$description" \
      -f privacy=closed --silent
    echo "created team $team"
  fi
}

grant() {
  local team="$1" repository="$2" permission="$3"
  gh api -X PUT "orgs/$ORG/teams/$team/repos/$ORG/$repository" -f permission="$permission" --silent
}

ruleset() {
  local repository="$1"
  shift
  local checks="" context
  for context in "$@"; do
    checks+="${checks:+,}{\"context\":\"$context\",\"integration_id\":$ACTIONS_APP_ID}"
  done
  local body
  body="$(
    cat <<EOF
{
  "name": "main",
  "target": "branch",
  "enforcement": "active",
  "conditions": {"ref_name": {"include": ["~DEFAULT_BRANCH"], "exclude": []}},
  "bypass_actors": [{"actor_id": 1, "actor_type": "OrganizationAdmin", "bypass_mode": "always"}],
  "rules": [
    {"type": "deletion"},
    {"type": "non_fast_forward"},
    {"type": "pull_request", "parameters": {
      "required_approving_review_count": 1,
      "require_code_owner_review": true,
      "dismiss_stale_reviews_on_push": true,
      "require_last_push_approval": false,
      "required_review_thread_resolution": false,
      "allowed_merge_methods": ["squash"]
    }},
    {"type": "required_status_checks", "parameters": {
      "strict_required_status_checks_policy": false,
      "required_status_checks": [$checks]
    }}
  ]
}
EOF
  )"
  local id
  id="$(gh api "repos/$ORG/$repository/rulesets" --jq '.[] | select(.name == "main") | .id')"
  if [[ -n "$id" ]]; then
    gh api -X PUT "repos/$ORG/$repository/rulesets/$id" --input - --silent <<<"$body"
  else
    gh api -X POST "repos/$ORG/$repository/rulesets" --input - --silent <<<"$body"
  fi
}

security() {
  gh api -X PUT "repos/$ORG/$1/private-vulnerability-reporting" --silent
}

ensure_team "$CORE_TEAM" "Core maintainers: sponsors of extensions and owners of the infrastructure repositories"

declare -A INFRA_CHECKS=(
  [.github]="dco / DCO"
  [community]="dco / DCO|Index"
  [workflows]="dco / DCO|Lint"
  [extension-template]="dco / DCO|ci / Checks|ci / Build|ci / Compatibility"
)
for repository in "${!INFRA_CHECKS[@]}"; do
  IFS='|' read -r -a checks <<<"${INFRA_CHECKS[$repository]}"
  grant "$CORE_TEAM" "$repository" maintain
  ruleset "$repository" "${checks[@]}"
  echo "applied settings to $repository"
done

while read -r repository; do
  name="${repository#"$ORG"/}"
  team="$name-maintainers"
  ensure_team "$team" "Maintainers of the $name extension"
  grant "$team" "$name" maintain
  grant "$CORE_TEAM" "$name" maintain
  ruleset "$name" "dco / DCO" "ci / Checks" "ci / Build" "ci / Compatibility"
  security "$name"
  echo "applied settings to $name"
done < <(python3 -I "$ROOT/scripts/index.py" names --active | grep "^$ORG/")
