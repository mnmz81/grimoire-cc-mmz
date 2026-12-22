# CLAUDE.md

Public marketplace of Claude Code plugins. Each domain is one folder under `plugins/`.
Update this file in the same PR when commands, structure or conventions change.

## Commands

```bash
scripts/generate-catalog.py            # rebuild marketplace.json, README and INVENTORY tables, llms.txt
scripts/generate-catalog.py --check    # what CI runs; fails on drift
scripts/check-frontmatter.py           # SKILL.md frontmatter is strict YAML
scripts/check-skills-cli.sh            # `npx skills` finds every skill
tests/install_test.sh
tests/open_audit_issues_test.sh
tests/pre_commit_test.sh
python3 tests/catalog_status_test.py
claude plugin validate .
scripts/update-plugin.sh               # main only, after a merge: refresh the local install
```

The Python scripts in `scripts/` need `pyyaml`. `.github/workflows/validate.yml` is the full list of checks.

## Conventions

- `plugins/<name>/.claude-plugin/plugin.json` is the source of truth. Never hand-edit `marketplace.json`, `llms.txt` or a block between `GENERATED` markers: edit `plugin.json` or the SKILL frontmatter, then regenerate.
- Bump the plugin's `version` when its content changes; installed copies update by version.
- A plugin's files stay inside its folder and are referenced through `${CLAUDE_PLUGIN_ROOT}`.
- A description that opens with "Alternative to X" marks the plugin as an alternative in the README table.
- `taste-skill/skills/` is vendored: change `overrides/` and run `scripts/vendor-taste-skill.sh`. Other vendored skills list their source in `UPSTREAM.md`.
- Evals live in `plugins/<name>/evals/`, not inside `skills/`. They spend Claude usage, so run one case first.
- The repo is public: no secrets, emails or local paths. Run `git config core.hooksPath .githooks` once per clone. The hook blocks secrets, personal email addresses and any git email that is not GitHub noreply.
- `main` takes squash-merged PRs only, with Conventional Commits titles.
