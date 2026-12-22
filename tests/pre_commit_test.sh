#!/usr/bin/env bash
# Tests for .githooks/pre-commit in a throwaway repo. Fake values are built at runtime.
# Usage: tests/pre_commit_test.sh
set -uo pipefail

hook="$(cd "$(dirname "$0")/.." && pwd)/.githooks/pre-commit"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
cd "$tmp" && git init -q .
unset GIT_AUTHOR_EMAIL GIT_COMMITTER_EMAIL
git config user.name test
noreply="1+test@users.noreply.github.com"
personal="someone@$(printf 'gm%s' ail).com"

failed=0
check() { # label, git email, file content, expected exit code
  git config user.email "$2"
  printf '%s\n' "$3" > file.txt; git add file.txt
  "$hook" >/dev/null 2>&1; local code=$?
  if [ "$code" = "$4" ]; then echo "ok - $1"; else echo "FAIL - $1 (exit $code)"; failed=1; fi
}
check "normal commit passes" "$noreply" "hello" 0
check "personal git email is blocked" "$personal" "hello" 1
check "personal email in a file is blocked" "$noreply" "contact: $personal" 1
check "example address passes" "$noreply" "contact: privacy@example.com" 0
check "secret is blocked" "$noreply" "password = \"$(printf 'x%.0s' {1..20})\"" 1
exit $failed
