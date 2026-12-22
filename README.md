# grimoire-cc-mmz

Personal Claude Code skills & agents, consolidated into a **domain-based plugin marketplace**. Install any domain at user scope and it's available in every project.

## Install

```
/plugin marketplace add mnmz81/grimoire-cc-mmz
/plugin install <domain>@grimoire-cc-mmz
/reload-plugins
```

Replace `<domain>` with any plugin below, e.g. `/plugin install debugging@grimoire-cc-mmz`.

## Install in other agents (Codex, Cursor, Copilot, Gemini, …)

The skills are plain `SKILL.md` folders, so any agent that reads Agent Skills can use them. Claude Code users should stick with the plugins above: they also ship the agents, hooks and scripts.

**With the [`skills` CLI](https://github.com/vercel-labs/skills)** — it finds every skill through `.claude-plugin/marketplace.json`:

```bash
npx skills add mnmz81/grimoire-cc-mmz --list
npx skills add mnmz81/grimoire-cc-mmz --skill design-taste-frontend --agent codex
```

Pass the **install name** (the `name:` in the SKILL frontmatter, listed in [`llms.txt`](./llms.txt)), not the folder name.

**With `install.sh`** — clone once, then symlink. Links instead of copies, so `git pull` updates every installed skill in place:

```bash
./install.sh --codex                       # ~/.agents/skills (Codex, Cline, Warp, Zed, …)
./install.sh --cursor                      # ~/.cursor/skills
./install.sh --codex --plugin taste-skill  # one plugin only
./install.sh --codex caveman ponytail      # named skills only
./install.sh --list                        # install name -> folder
./install.sh --codex --uninstall           # remove only links that point into this repo
```

`--claude`, `--all-agents` and `--target DIR` are also available; `./install.sh --help` shows everything. Existing folders and symlinks from other installs are never replaced.

Caveat: `hunt`, `conductor`, `repo-init` and `new-public-project` call scripts through `${CLAUDE_PLUGIN_ROOT}`; outside Claude Code their instructions load but those scripts need the plugin.

## Domains

<!-- BEGIN GENERATED: readme-domains (scripts/generate-catalog.py) -->

| Plugin | Status | What it covers |
| ------ | ------ | -------------- |
| `coding-style` | Primary | Always-on output and coding discipline: caveman output compression and ponytail laziest-senior-dev minimalism (YAGNI, stdlib-first, shortest working diff), injected at every session and subagent start. Skills: caveman, ponytail. |
| `debugging` | Primary | Whole-repo bug sweeps: the hunt skill fans out 10 read-only hunter agents across a codebase, dedups findings by stable ID, and files one GitHub issue per finding on request. Root-cause debugging is left to superpowers:systematic-debugging. Skills: hunt. |
| `hebrew-localization` | Primary | Hebrew writing and localization for Angular-first web apps: product and marketing copy, removing AI tells from Hebrew text, i18n (plurals, he-IL dates and shekels, Israeli IDs) and RTL layout. Skills: hebrew-copywriting, hebrew-ai-tells, hebrew-i18n, hebrew-rtl-layout. |
| `il-web-compliance` | Primary | Compliance gate for websites serving users in Israel: Privacy Protection Law Amendment 13 and accessibility under reg. 35 / IS 5568 / WCAG 2.1 AA. Scans the code, writes COMPLIANCE.md with a PASS/FAIL verdict, and proposes fixes. Skills: il-web-compliance. |
| `mushilu-studio` | Primary | End-to-end Mushilu-San-UI component pipeline — scope, spec, build, parallel review/audit, test, docs, and release — orchestrated as one workflow. |
| `new-public-project` | Primary | Start a new open-source project secure from the first commit: scaffolds LICENSE, SECURITY.md, CODEOWNERS, PR and issue templates, CI (gitleaks, CodeQL, PR-title lint), Dependabot and a secret-blocking pre-commit hook, creates a private GitHub repo, then audits for secrets and personal data before making it public and applying branch protection, push protection and locked-down Actions. |
| `planning` | Primary | Plan stress-testing before you build: grilling interviews you in rounds over a design tree, with a recommended answer for every question, until nothing is left assumed. Skills: grilling. |
| `repo-init` | Alternative to `new-public-project` | Lighter alternative to new-public-project: GitHub settings only. Creates a new GitHub repository with protection already switched on: nobody can push straight to main, every change needs a pull request with 1 approval, CI checks must pass, merges are squash-only, secret scanning and Dependabot alerts are enabled, and merged branches are deleted automatically. Runs one script (needs the gh CLI, logged in) in about a minute. Adds no CI workflows, license, security policy or privacy audit; for those, use new-public-project. |
| `skill-authoring` | Primary | Audit, grade, and improve Claude Code skills and Cursor rules, resolve overlap between them, and design or review AI agents around a frozen model by improving the harness. Skills: skill-qa-agent, building-agents. |
| `taste-skill` | Alternative to `unslop` | Alternative to unslop, with ready-made style presets. Anti-slop frontend design skills vendored from leonxlnx/taste-skill (MIT) — brief-driven design read, VARIANCE/MOTION/DENSITY dials, AI-tell ban list, redesign audit, style presets (soft, minimalist, brutalist, stitch), full-output enforcement, and image-gen reference skills (web, mobile, brandkit). |
| `triple-lens-review` | Alternative to `/code-review` | Alternative to the built-in /code-review. Three-lens code review — bugs, security, and performance — strongest on JavaScript/TypeScript/Python, applies to any language. |
| `unslop` | Primary | Turn AI-looking UI into a designed interface with its own character, vendored from heydamir/unslop (CC-BY-4.0, by Damir Sokolovsky): audit the tells, set a direction from the product, then fix spacing, color, icons, copy, type, layout and motion in order. Polish mode keeps an existing brand. Skills: unslop. |
| `ux-design` | Alternative to `unslop` | Alternative to unslop, as a rulebook rather than a redesign pass. UI/UX design rules for web and mobile — accessibility, layout, typography, components, and data visualization. |
| `writing` | Primary | Long-form writing that reads as if a person wrote it: blog posts, articles, news stories and features in English or Hebrew for readers who know the field, in the author's voice, with concrete specifics, no AI-template phrasing, and links to existing posts instead of re-explaining basics. Skills: article-writing. |

<!-- END GENERATED: readme-domains -->

See [`INVENTORY.md`](./INVENTORY.md) for the full asset → domain mapping and provenance.

## Structure

```
.claude-plugin/
  marketplace.json          # catalog listing every domain plugin
plugins/
  <domain>/
    .claude-plugin/plugin.json
    skills/<skill>/SKILL.md  # auto-discovered
    agents/<agent>.md        # auto-discovered (mushilu-studio, debugging)
    references/*.md          # shared protocol/schema docs (not auto-loaded)
install.sh                  # symlink skills into Codex/Cursor/Claude skill dirs
llms.txt                    # generated index: one line per skill (install name, path, description)
tests/install_test.sh       # install.sh tests (throwaway dirs only)
tests/open_audit_issues_test.sh  # hunt issue filing, with a fake gh
tests/pre_commit_test.sh    # what .githooks/pre-commit blocks
scripts/
  generate-catalog.py       # source of truth: regenerate marketplace.json, INVENTORY/README tables, llms.txt
  check-frontmatter.py      # every SKILL.md frontmatter is strict YAML (--fix quotes bad descriptions)
  check-skills-cli.sh       # `npx skills` discovers every skill
  update-plugin.sh          # after a merge: sync main into the local Claude Code install
  vendor-taste-skill.sh     # re-sync taste-skill from upstream
```

`skills/`, `agents/`, `commands/`, and `hooks/` inside a plugin are **auto-discovered** — nothing is listed individually in the manifests.

## Evals

Eval suites live at the plugin level, in `plugins/<plugin>/evals/<case>/` (`case.yaml`, `prompt.md`,
`graders/*.md`). `claude plugin eval` refuses an eval dir inside `skills/`. Each run spends your own
Claude usage, so run one case first:

```bash
# hebrew-localization: hebrew-ai-tells (3 cases, text in and out)
claude plugin eval plugins/hebrew-localization --runs 1 --ablation none

# writing: article-writing (4 cases; three copy input files and save a post)
claude plugin eval plugins/writing --scaffold --allow-tools Write Edit --runs 1 --ablation none
```

`--scaffold` runs each case's `place-files.sh` and `--allow-tools Write Edit` lets the skill save its
file; without them those cases fail for the harness, not the skill. Graders judge only the finished
text, not the user's input or the notes that explain the changes.

## Adding a new domain

1. Create `plugins/<domain>/` with a `.claude-plugin/plugin.json` (use kebab-case for the name):
   ```json
   {
     "name": "<domain>",
     "version": "1.0.0",
     "description": "<one line>",
     "author": { "name": "Moris Zakay", "url": "https://github.com/mnmz81" }
   }
   ```
2. Drop skills under `plugins/<domain>/skills/<skill>/` and agents under `plugins/<domain>/agents/`. Keep every asset a skill references **inside** its own plugin folder (reference it as `${CLAUDE_PLUGIN_ROOT}/...`) — plugins are copied to a cache on install, so any path pointing outside the plugin breaks.
3. Regenerate the catalog: `scripts/generate-catalog.py`. The per-plugin `plugin.json` is the **single source of truth** — the script derives `.claude-plugin/marketplace.json` and the INVENTORY domains table from it, so there is no second file to keep in sync by hand.
4. Validate: `claude plugin validate .`, `scripts/generate-catalog.py --check`, `scripts/check-frontmatter.py`, `tests/install_test.sh` and `scripts/check-skills-cli.sh` (all run in CI; the Python scripts need `pip install pyyaml`).
5. Open a PR — `main` is protected and only merges via PR.

## Contributing

Enable the pre-commit hook once per clone. It blocks secrets, personal email addresses, and commits whose git email is not a GitHub noreply address:

```bash
git config core.hooksPath .githooks
```
