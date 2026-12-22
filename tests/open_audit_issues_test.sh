#!/usr/bin/env bash
# Tests for plugins/debugging/scripts/open-audit-issues.sh, with a fake gh (no network).
# Usage: tests/open_audit_issues_test.sh
set -uo pipefail

script="$(cd "$(dirname "$0")/.." && pwd)/plugins/debugging/scripts/open-audit-issues.sh"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
cat > "$tmp/gh" <<'GH'
#!/usr/bin/env bash
case "$1 $2" in
  "issue list")   [ "$FAKE_LIST" = fail ] && exit 1; echo "$FAKE_LIST" ;;
  "issue create") touch "$FAKE_CREATED"; echo "https://github.com/o/r/issues/7" ;;
esac
GH
chmod +x "$tmp/gh"

failed=0
check() { # label, fake lookup result, expected exit code, expected created (yes|no)
  rm -f "$tmp/created"
  FAKE_LIST="$2" FAKE_CREATED="$tmp/created" PATH="$tmp:$PATH" \
    "$script" --new H-B-abc123 high bugs "title" "desc" >/dev/null 2>&1
  local code=$? created=no
  [ -e "$tmp/created" ] && created=yes
  if [ "$code" = "$3" ] && [ "$created" = "$4" ]; then echo "ok - $1"
  else echo "FAIL - $1 (exit $code, created $created)"; failed=1; fi
}
check "new finding creates an issue" 0 0 yes
check "existing issue is skipped" 1 0 no
check "failed lookup exits 1 and creates nothing" fail 1 no
exit $failed
