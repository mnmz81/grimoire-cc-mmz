#!/usr/bin/env bash
# Usage: np-retrofit.sh   (run inside an existing repo with a clean tree)
# Brings an existing public repo up to the new-public-project baseline: adds only MISSING files
# (never overwrites), pins every GitHub Action to a commit SHA, installs the secret-blocking hook,
# then commits on chore/public-repo-hardening, pushes and opens a PR.
# Repo settings and rulesets are applied afterwards, once the PR is merged: np-settings.sh.
set -euo pipefail

S="$(cd "$(dirname "$0")/.." && pwd)/templates/common"
git rev-parse --show-toplevel >/dev/null
cd "$(git rev-parse --show-toplevel)"
gh auth status >/dev/null 2>&1 || { echo "gh not authenticated" >&2; exit 1; }
[ -z "$(git status --porcelain --untracked-files=no)" ] || { echo "tracked files modified, commit or stash first" >&2; exit 1; }

repo=$(gh repo view --json nameWithOwner --jq .nameWithOwner)
owner=${repo%/*} name=${repo#*/}
base=$(gh repo view --json defaultBranchRef --jq .defaultBranchRef.name)
branch=chore/public-repo-hardening
git fetch -q origin
git switch -c "$branch" "origin/$base"

# shortcut: one CodeQL language per repo (the one with more files), upgrade to a matrix if a repo is truly mixed
py=$(git ls-files '*.py' | wc -l); js=$(git ls-files '*.js' '*.jsx' '*.ts' '*.tsx' | wc -l)
if [ "$py" -gt "$js" ]; then lang=python glob="'**/*.py'"; eco=pip
else lang=javascript-typescript glob="'**/*.js', '**/*.jsx', '**/*.ts', '**/*.tsx'"; eco=npm; fi

# fill templates in a temp dir, then copy only files the repo lacks
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
cp -R "$S/." "$tmp/"
rm -f "$tmp/README.md" "$tmp/CONTRIBUTING.md"
for f in $(grep -rlE '\{\{[A-Z_]+\}\}' "$tmp"); do
  OWNER="$owner" NAME="$name" YEAR="$(date +%Y)" LANG_="$lang" GLOB="$glob" \
    perl -pi -e 's/\{\{OWNER\}\}/$ENV{OWNER}/g; s/\{\{NAME\}\}/$ENV{NAME}/g; s/\{\{YEAR\}\}/$ENV{YEAR}/g; s/\{\{CODEQL_LANG\}\}/$ENV{LANG_}/g; s/\{\{CODEQL_GLOB\}\}/$ENV{GLOB}/g' "$f"
done
# repo already runs CodeQL in its own workflow: drop the duplicate job from security.yml
if grep -rqs 'github/codeql-action' .github/workflows; then
  perl -0pi -e 's/\n  codeql:.*\z/\n/s' "$tmp/.github/workflows/security.yml"
fi
[ ! -f package.json ] && [ "$eco" = npm ] && eco=""
# limit 0: no version-update PRs, the entry only keeps security updates working
[ -z "$eco" ] || printf '  - package-ecosystem: %s\n    directory: /\n    schedule:\n      interval: weekly\n    open-pull-requests-limit: 0\n' "$eco" >> "$tmp/.github/dependabot.yml"
# npm projects get one weekly "outdated packages" issue instead of Dependabot PRs
[ "$eco" != npm ] || cp -R "$S/../outdated-npm/." "$tmp/"

added=()
while IFS= read -r f; do
  rel=${f#"$tmp/"}
  [ -e "$rel" ] || { mkdir -p "$(dirname "$rel")"; cp "$f" "$rel"; added+=("$rel"); }
done < <(find "$tmp" -type f)

# mark bare tag refs in existing workflows, then pin every "# pin" ref to a SHA
for w in .github/workflows/*.yml; do
  [ -e "$w" ] || continue
  perl -pi -e 's/(uses: [^\s@]+\@(?![0-9a-f]{40}\b)[^\s#]+)\s*$/$1 # pin\n/' "$w"
done
grep -rhoE 'uses: [^ ]+@[^ ]+ # pin' .github/workflows 2>/dev/null | sort -u | while read -r _ ref _; do
  act=${ref%@*} tg=${ref#*@}
  sha=$(gh api "repos/$(echo "$act" | cut -d/ -f1-2)/commits/$tg" --jq .sha)
  ACT="$act" TG="$tg" SHA="$sha" perl -pi -e 's|uses: \Q$ENV{ACT}\E\@\Q$ENV{TG}\E # pin|uses: $ENV{ACT}\@$ENV{SHA} # $ENV{TG}|' .github/workflows/*.yml
done

# secret-blocking hook: install only if the repo has none, and prove it works
hp=$(git config core.hooksPath || true)
if [ ! -e .githooks/pre-commit ] && [ -z "$hp" ]; then
  mkdir -p .githooks; cp "$S/../githooks/pre-commit" .githooks/pre-commit; chmod +x .githooks/pre-commit
  git config core.hooksPath .githooks; added+=(.githooks/pre-commit)
  printf 'ok\n' > .hooktest; git add .hooktest
  .githooks/pre-commit || { echo "hook self-test: normal file blocked" >&2; exit 1; }
  printf 'password = "%s"\n' "$(printf 'x%.0s' {1..20})" > .hooktest; git add .hooktest
  if .githooks/pre-commit >/dev/null 2>&1; then echo "hook self-test: fake secret NOT blocked" >&2; exit 1; fi
  git rm -qf --cached .hooktest; rm .hooktest
elif [ -n "$hp" ]; then echo "note: core.hooksPath=$hp already set, hook kept as is (check it blocks secrets)"; fi
if [ -f README.md ] && ! grep -q 'core.hooksPath' README.md; then
  printf '\n## Contributing\n\nEnable the secret-blocking pre-commit hook once per clone:\n\n```bash\ngit config core.hooksPath .githooks\n```\n' >> README.md
fi

[ ${#added[@]} -gt 0 ] || [ -n "$(git status --porcelain --untracked-files=no)" ] || { echo "nothing to change, repo already has the baseline"; exit 0; }
email=$(git config user.email || true)
[[ "$email" == *@users.noreply.github.com ]] || echo "WARNING: git email is '$email', not a noreply address" >&2
# stage only what this script touched: modified tracked files plus the files it added (never other untracked files)
git add -u
[ ${#added[@]} -eq 0 ] || git add -- "${added[@]}"
git commit -q -m "chore: add public-repo security baseline" -m "Added: ${added[*]:-none}. Actions pinned to commit SHAs."
git push -q -u origin "$branch"
gh pr create --base "$base" --head "$branch" --title "chore: add public-repo security baseline" \
  --body "Brings the repo to the new-public-project baseline. Added (missing only, nothing overwritten): ${added[*]:-none}. All GitHub Actions pinned to commit SHAs. Repo settings and rulesets follow after merge."
