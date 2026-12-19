#!/usr/bin/env bash
# Usage: np-settings.sh [owner/repo] [--checks name,name]   (default checks: gitleaks,pr-title)
# Applies repo settings and rulesets to an already-public repo, without the audit gate of np-publish.sh.
# Run after np-retrofit.sh's PR is merged, so the required checks exist on the default branch.
# Updates an existing main ruleset (any name containing "main") instead of adding a duplicate.
set -uo pipefail

repo="" checks="gitleaks,pr-title"
while [ $# -gt 0 ]; do
  case "$1" in --checks) checks="$2"; shift 2 ;; *) repo="$1"; shift ;; esac
done
[ -n "$repo" ] || repo=$(gh repo view --json nameWithOwner --jq .nameWithOwner)
failed=0
api() { gh api -X "$1" "repos/$repo${2:+/$2}" "${@:3}" >/dev/null && echo "ok   $1 $2" || { failed=1; echo "FAIL $1 $2" >&2; }; }

api PATCH "" -F allow_squash_merge=true -F allow_merge_commit=false -F allow_rebase_merge=false \
  -F delete_branch_on_merge=true -F has_wiki=false -F has_projects=false -F has_discussions=false \
  -f squash_merge_commit_title=PR_TITLE -f squash_merge_commit_message=PR_BODY
api PATCH "" --input - <<<'{"security_and_analysis":{"secret_scanning":{"status":"enabled"},"secret_scanning_push_protection":{"status":"enabled"}}}'
api PUT vulnerability-alerts; api PUT automated-security-fixes; api PUT private-vulnerability-reporting
api PUT actions/permissions --input - <<<'{"enabled":true,"allowed_actions":"selected"}'
api PUT actions/permissions/selected-actions --input - <<<'{"github_owned_allowed":true,"verified_allowed":true,"patterns_allowed":["gitleaks/*","amannn/*"]}'
api PUT actions/permissions/workflow --input - <<<'{"default_workflow_permissions":"read","can_approve_pull_request_reviews":false}'
api PUT actions/permissions/fork-pr-contributor-approval --input - <<<'{"approval_policy":"all_external_contributors"}'

ctx=$(printf '%s' "$checks" | perl -pe 's/([^,]+)/{"context":"$1"}/g; s/^/[/; s/$/]/')
main_rs='{"name":"protect-main","target":"branch","enforcement":"active",
 "conditions":{"ref_name":{"include":["~DEFAULT_BRANCH"],"exclude":[]}},
 "bypass_actors":[{"actor_id":5,"actor_type":"RepositoryRole","bypass_mode":"pull_request"}],
 "rules":[{"type":"deletion"},{"type":"non_fast_forward"},{"type":"required_linear_history"},
  {"type":"pull_request","parameters":{"required_approving_review_count":1,"dismiss_stale_reviews_on_push":true,"require_code_owner_review":true,"require_last_push_approval":false,"required_review_thread_resolution":true,"allowed_merge_methods":["squash"]}},
  {"type":"required_status_checks","parameters":{"strict_required_status_checks_policy":true,"required_status_checks":'"$ctx"'}}]}'
id=$(gh api "repos/$repo/rulesets" --jq '.[]|select(.target=="branch" and (.name|ascii_downcase|test("main")))|.id' | head -1)
if [ -n "$id" ]; then api PUT "rulesets/$id" --input - <<<"$main_rs"; else api POST rulesets --input - <<<"$main_rs"; fi

if ! gh api "repos/$repo/rulesets" --jq '.[].name' | grep -qx protect-release-tags; then
  api POST rulesets --input - <<'JSON'
{"name":"protect-release-tags","target":"tag","enforcement":"active","conditions":{"ref_name":{"include":["refs/tags/v*"],"exclude":[]}},"rules":[{"type":"deletion"},{"type":"non_fast_forward"},{"type":"update"}]}
JSON
fi
echo "--- $repo"; gh api "repos/$repo/rulesets" --jq '.[]|"ruleset \(.name) \(.enforcement)"'
exit $failed
