---
name: new-public-project
description: >
  Start a new project that will be public on GitHub, secure from the first commit. Scaffolds
  it locally (LICENSE, SECURITY.md, CODEOWNERS, templates, CI with gitleaks, CodeQL and
  PR-title lint, security-only Dependabot, a secret-blocking pre-commit hook), creates a
  PRIVATE repo, and later audits for secrets and personal data before making it public with
  branch protection, push protection and locked-down Actions.
  Use whenever the user wants to start, create, bootstrap or open-source a new project or repo,
  or says "new project", "new repo", "make it public", "publish this repo", "פרויקט חדש",
  "ריפו חדש", "להפוך לציבורי".
argument-hint: "<name> [--type ts|node|python|static] [--desc text]"
---

# new-public-project

Two stages, because on the GitHub free plan branch protection and secret scanning only work on public repos. Work happens in a private repo first, then an audit gates the flip to public.

Scripts live in `${CLAUDE_PLUGIN_ROOT}/scripts/`. Needs `gh` (authenticated), `git`, `perl`; `gitleaks` recommended (`brew install gitleaks`).

## Stage 1: start the project (private)

1. Ask the user for the project name, stack (`ts`, `node`, `python`, `static`), and a one-line description if not given.
2. Run in the folder where the project should live:
   ```bash
   ${CLAUDE_PLUGIN_ROOT}/scripts/np-init.sh <name> --type <stack> --desc "<text>"
   ```
   It creates `./<name>`, scaffolds files, pins every GitHub Action to a commit SHA, installs and self-tests the secret-blocking hook, sets the project's git email to the GitHub noreply address and the commit name to the GitHub username (never the real name), makes the first commit, and creates the PRIVATE repo. Add `--no-remote` for a local-only scaffold.
3. Tell the user the repo is private and protections are not active yet (free plan limit), so they work on branches anyway.
4. Once the project has real code (its first feature PR, or right away when retrofitting an existing repo), run `claude-code-setup:claude-automation-recommender` once and offer its suggestions. It recommends hooks, skills and MCP servers from the code, so an empty scaffold gives it nothing to read. Run it again only after a big change of stack or structure, not on every PR.

## Stage 2: publish (public)

1. If the site serves users in Israel, run the `il-web-compliance` skill first. Do not publish on a FAIL without the user's explicit OK.
2. From the repo folder run `np-publish.sh` with no flag. It runs `np-audit.sh`: gitleaks on history, tracked secret files, local paths (`/Users/...`), email addresses and Israeli phone numbers (in current files and in every past commit, so a leak deleted later is still caught), non-noreply emails in commit history. Fix every hit before going on.
3. Ask the user, in plain words, to confirm making the repo public. This is the one irreversible step: once public, anything in the history is exposed.
4. Only after a clear yes, run `np-publish.sh --yes`. It makes the repo public and applies:
   - ruleset `protect-main`: PR only, 1 approval from the code owner, stale approvals dismissed, threads resolved, squash only, linear history, no force-push or delete, required checks `gitleaks`, `pr-title` (+ `ci`). Repo admin (the owner) may bypass through a PR, so a force merge stays possible but direct push does not.
   - ruleset `protect-release-tags`: `v*` tags cannot be moved or deleted.
   - secret scanning + push protection, Dependabot alerts and security fixes, private vulnerability reporting.
   - Actions: read-only default token, approval required for all outside-contributor runs, only GitHub-owned, verified and listed actions.
   - squash-merge only, auto-delete merged branches, wiki, projects and discussions off.

## Angular and Nx projects (any stack that uses them)

The user wants these on every new project. Apply them after `np-init.sh`, or when retrofitting:

1. **Nx workspace.** Create the project as an Nx workspace (`npx create-nx-workspace`), not a plain `ng new`. Commit `nx.json`.
2. **Tests run on affected only.** CI runs `nx affected -t lint test build` with `nrwl/nx-set-shas` and `fetch-depth: 0`, never the full suite on every PR. Add the job name to the `checks` list in `np-publish.sh` if it becomes a required check.
3. **Angular component harnesses.** In Angular tests, query components through CDK harnesses (`TestbedHarnessEnvironment` from `@angular/cdk/testing/testbed`), not raw `querySelector` or `debugElement`. Ship a harness with each reusable component.
4. **CLAUDE.md stays current.** `np-init.sh` copies `templates/common/CLAUDE.md` into every project and the PR template carries a checkbox for it. Fill in its Commands and Conventions sections at scaffold time, and update it in every PR that changes commands, structure or conventions.

## Dependency updates: one issue, no automatic PRs

The user does not want Dependabot to open version-update PRs. The scaffold sets this up; keep it that way in every project, and apply the same when asked to "turn off Dependabot PRs" in an existing repo:

- `.github/dependabot.yml`: every `updates` entry has `open-pull-requests-limit: 0`. Do not delete the entries: Dependabot security updates need them (and the `registries` block, if the project has a private registry).
- npm projects (`ts`, `node`): `outdated-issue.sh` (copied into the project from `${CLAUDE_PLUGIN_ROOT}/templates/outdated-npm/scripts/`) and the `outdated` workflow (Monday 06:00 UTC, or `gh workflow run outdated.yml`). It keeps one issue, "Dependency updates available", and closes it when nothing is outdated. `DRY_RUN=1` prints the body only.
- Security-fix PRs and Dependabot alerts stay on (`np-publish.sh` enables them). Turn security PRs off only if the user asks.
- Existing repo: run `${CLAUDE_PLUGIN_ROOT}/scripts/np-deps.sh [--secret NAME]` (adds limit-0 entries for actions, npm per lockfile dir, uv/pip, the outdated workflow, and `NPM_READ_TOKEN` for a private GitHub Packages registry; opens a PR, never merges; `DRY_RUN=1` previews). A private package of another owner needs a PAT secret: `GITHUB_TOKEN` gets 403.
- In an existing repo, ask before closing open Dependabot PRs, then close them with `gh pr close <n> --comment ...`.
- Limits: the issue covers npm only. `python` projects and GitHub Actions versions get no update report. A project with a private registry must pass its token (`NODE_AUTH_TOKEN`) to both steps of the workflow.

## Notes and limits

- `ci` and `codeql` skip their steps until the repo has a `package.json` or source files, so a fresh scaffold passes its required checks.
- If the repo gets a required check from a new workflow, add its job name to the `checks` list in `np-publish.sh` (or edit the ruleset on GitHub).
- Branch protection is not applied while private. Do not invite collaborators before publishing.
- If a protection step fails, `np-publish.sh --yes` keeps going, prints `STEP FAILED` lines, and ends with `INCOMPLETE` and exit 1. The repo is already public then: fix the cause and rerun (an already-created ruleset will report a harmless duplicate error).
- Tested end to end on a throwaway repo: audit, public flip, rulesets, direct push to `main` rejected, and a PR where `gitleaks`, `pr-title`, `ci` and `codeql` all pass. Not tested: the owner force-merge (`gh pr merge --admin`), so try it once on your first real PR.
- Never bypass the pre-commit hook with `--no-verify` unless the user confirms a false positive.
