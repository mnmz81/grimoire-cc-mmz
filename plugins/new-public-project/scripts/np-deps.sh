#!/usr/bin/env bash
# Usage: np-deps.sh [--secret NAME]   (run inside an existing repo clone with a clean tree)
# Turns off Dependabot version-update PRs and reports npm updates in one issue instead:
#  - .github/dependabot.yml: one entry per ecosystem found (github-actions, npm per lockfile dir,
#    uv or pip), each with open-pull-requests-limit: 0. Security-fix PRs and alerts stay on.
#    An existing `registries:` block is kept and attached to the npm entries.
#  - .github/workflows/outdated.yml + <dir>/scripts/outdated-issue.sh for the first npm dir.
#  - If that dir's .npmrc points at npm.pkg.github.com, the install steps use secret NAME
#    (default NPM_READ_TOKEN): GITHUB_TOKEN cannot read a private package of another owner.
# Then commits on chore/dependency-updates-issue, pushes and opens a PR (never merges).
# Safe to re-run: never overwrites an existing outdated workflow or script; when nothing changes it says so and exits. Existing Dependabot PRs are not
# touched: close them yourself (gh pr close) after asking the owner.
set -euo pipefail

secret=NPM_READ_TOKEN
[ "${1:-}" != --secret ] || { secret=${2:?--secret needs a name}; }
T="$(cd "$(dirname "$0")/.." && pwd)/templates/outdated-npm"
cd "$(git rev-parse --show-toplevel)"
gh auth status >/dev/null 2>&1 || { echo "gh not authenticated" >&2; exit 1; }
[ -z "$(git status --porcelain --untracked-files=no)" ] || { echo "tracked files modified, commit or stash first" >&2; exit 1; }
base=$(gh repo view --json defaultBranchRef --jq .defaultBranchRef.name)
branch=chore/dependency-updates-issue
git fetch -q origin
git switch -q -c "$branch" "origin/$base"

# ecosystems: dirs come from tracked lockfiles, node_modules never
dirof() { local d; d=$(dirname "$1"); [ "$d" = . ] && echo / || echo "/$d"; }
npm_dirs=(); while IFS= read -r f; do npm_dirs+=("$(dirof "$f")"); done < <(git ls-files | grep -E '(^|/)package-lock\.json$' | grep -v node_modules || true)
py=""; if git ls-files --error-unmatch uv.lock >/dev/null 2>&1; then py=uv
elif git ls-files | grep -qE '(^|/)(requirements[^/]*\.txt|pyproject\.toml)$'; then py=pip; fi
[ ${#npm_dirs[@]} -le 1 ] || echo "note: ${#npm_dirs[@]} npm dirs, the outdated issue covers only ${npm_dirs[0]} (shortcut: one issue title, split per dir if needed)" >&2

# keep an existing registries block (private registries for security updates)
regs=""; [ ! -f .github/dependabot.yml ] || regs=$(perl -0ne 'print $1 if /^(registries:\n.*?)(?=^\S)/ms' .github/dependabot.yml)
mkdir -p .github/workflows
{
  echo "# Version-update PRs are off (open-pull-requests-limit: 0). The entries stay so Dependabot"
  echo "# security updates keep working. scripts/outdated-issue.sh lists npm updates in one issue."
  echo "version: 2"
  [ -z "$regs" ] || printf '%s\n' "$regs"
  echo "updates:"
  entry() { printf '  - package-ecosystem: %s\n    directory: %s\n' "$1" "$2"
    [ -z "${3:-}" ] || printf '    registries:\n      - %s\n' "$3"
    printf '    schedule:\n      interval: weekly\n    open-pull-requests-limit: 0\n'; }
  reg=""; [ -z "$regs" ] || reg=$(printf '%s\n' "$regs" | perl -ne 'print $1 if /^  (\S+):/ && !$s++')
  entry github-actions /
  for d in "${npm_dirs[@]}"; do entry npm "$d" "$reg"; done
  [ -z "$py" ] || entry "$py" /
} > .github/dependabot.yml

if [ ${#npm_dirs[@]} -gt 0 ]; then
  d=${npm_dirs[0]#/}; wd=${d:-.}
  lock=${d:+$d/}package-lock.json
  pin() { local tag; tag=$(gh api "repos/$1/releases/latest" --jq .tag_name)
    echo "$1@$(gh api "repos/$1/commits/$tag" --jq .sha) # $tag"; }
  private=""; grep -qs 'npm.pkg.github.com' "${d:+$d/}.npmrc" && private=1 || true
  tok=""; [ -z "$private" ] || tok="
          NODE_AUTH_TOKEN: \${{ secrets.$secret }}"
  mkdir -p "$wd/scripts"
  [ -e "$wd/scripts/outdated-issue.sh" ] || { cp "$T/scripts/outdated-issue.sh" "$wd/scripts/"; chmod +x "$wd/scripts/outdated-issue.sh"; }
  [ ! -e .github/workflows/outdated.yml ] || echo "note: .github/workflows/outdated.yml exists, kept as is" >&2
  [ -e .github/workflows/outdated.yml ] || cat > .github/workflows/outdated.yml <<EOF
name: outdated
# Reports npm updates in one issue instead of Dependabot version-update PRs.
on:
  schedule:
    - cron: '0 6 * * 1'
  workflow_dispatch:
permissions:
  contents: read
concurrency:
  group: outdated
  cancel-in-progress: true
jobs:
  outdated:
    name: outdated
    runs-on: ubuntu-latest
    timeout-minutes: 10
    permissions:
      contents: read
      issues: write
    defaults:
      run:
        working-directory: $wd
    steps:
      - uses: $(pin actions/checkout)
      - uses: $(pin actions/setup-node)
        if: hashFiles('$lock') != ''
        with:
          node-version: lts/*
      # npm outdated compares against what is installed. No install scripts: nothing is built here.
      - run: npm ci --ignore-scripts
        if: hashFiles('$lock') != ''$( [ -z "$private" ] || printf '\n        env:%s' "$tok" )
      - run: ./scripts/outdated-issue.sh
        if: hashFiles('$lock') != ''
        env:
          GH_TOKEN: \${{ github.token }}$tok
EOF
  if [ -n "$private" ] && ! gh secret list --json name --jq '.[].name' | grep -qx "$secret"; then
    echo "WARNING: repo secret $secret is missing: create a PAT with read:packages and run: gh secret set $secret" >&2
  fi
fi

[ -n "$(git status --porcelain)" ] || { echo "nothing to change, repo already set up"; git switch -q "$base"; git branch -q -D "$branch"; exit 0; }
[ -z "${DRY_RUN:-}" ] || { git --no-pager diff --stat; git status --short; echo "DRY_RUN: stopped before commit"; exit 0; }
git add -A .github
[ ${#npm_dirs[@]} -eq 0 ] || git add "${wd}/scripts"
git commit -q -m "chore(deps): report updates in one issue instead of Dependabot PRs"
git push -q -u origin "$branch"
gh pr create --base "$base" --head "$branch" --title "chore(deps): report updates in one issue instead of Dependabot PRs" \
  --body "Dependabot entries get \`open-pull-requests-limit: 0\` (security fixes still open PRs). The weekly \`outdated\` workflow keeps one issue, \"Dependency updates available\", for npm. Python and GitHub Actions versions are not covered by the report."
