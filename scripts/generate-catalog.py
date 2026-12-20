#!/usr/bin/env python3
"""generate-catalog.py — single source of truth for the marketplace catalog.

The per-plugin `plugins/<name>/.claude-plugin/plugin.json` manifests are authoritative.
This script derives, from those manifests + folder contents:

  * .claude-plugin/marketplace.json   (name, source, description, version, category)
  * the "Domains -> plugins" table in INVENTORY.md (between GENERATED markers)
  * the "Domains" table in README.md (between GENERATED markers)
  * llms.txt                          (one line per skill: install name, path, description)

This removes the old drift class where marketplace.json and INVENTORY.md were hand-edited
and fell out of sync with the actual plugins (e.g. a missing my-caveman, an 8-vs-9 count).

Usage:
  scripts/generate-catalog.py            # rewrite marketplace.json + INVENTORY table
  scripts/generate-catalog.py --check    # verify on-disk files match (CI); non-zero on drift

Requires PyYAML (`pip install pyyaml`) to read SKILL.md frontmatter.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
PLUGINS_DIR = ROOT / "plugins"
MARKETPLACE = ROOT / ".claude-plugin" / "marketplace.json"
INVENTORY = ROOT / "INVENTORY.md"
README = ROOT / "README.md"
LLMS = ROOT / "llms.txt"

OWNER = {"name": "Moris Zakay", "email": "moriszakay42@gmail.com", "url": "https://github.com/mnmz81"}
METADATA = {"description": "Personal skills & agents, organized by domain.", "version": "1.0.0"}
DEFAULT_CATEGORY = "development"

DOMAINS_BEGIN = "<!-- BEGIN GENERATED: domains (scripts/generate-catalog.py) -->"
DOMAINS_END = "<!-- END GENERATED: domains -->"

README_BEGIN = "<!-- BEGIN GENERATED: readme-domains (scripts/generate-catalog.py) -->"
README_END = "<!-- END GENERATED: readme-domains -->"

FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)

# A plugin whose description opens "Alternative to X" (or "Lighter alternative to X") is listed as an
# alternative to X; every other plugin is primary. The description stays the one source of truth.
ALTERNATIVE = re.compile(r"\A(?:Lighter )?[Aa]lternative to (?:the built-in )?(\S+?)[,:.]")


def status(description: str) -> str:
    m = ALTERNATIVE.match(description)
    return f"Alternative to `{m.group(1)}`" if m else "Primary"


def load_skill(skill_md: Path) -> dict:
    """Install name + one-line description from a SKILL.md frontmatter."""
    meta = yaml.safe_load(FRONTMATTER.match(skill_md.read_text(encoding="utf-8")).group(1))
    return {
        "name": meta["name"],
        "description": " ".join(str(meta["description"]).split()),
        "path": skill_md.relative_to(ROOT).as_posix(),
    }


def load_plugins() -> list[dict]:
    """Read every plugin.json, sorted by name for deterministic output."""
    plugins = []
    for manifest in sorted(PLUGINS_DIR.glob("*/.claude-plugin/plugin.json")):
        data = json.loads(manifest.read_text(encoding="utf-8"))
        plugin_dir = manifest.parent.parent
        skills = sorted(p.name for p in (plugin_dir / "skills").glob("*") if p.is_dir())
        agents = sorted(
            p.stem for p in (plugin_dir / "agents").glob("*.md")
        ) if (plugin_dir / "agents").is_dir() else []
        plugins.append({
            "name": data["name"],
            "version": data["version"],
            "description": data["description"],
            "category": data.get("category", DEFAULT_CATEGORY),
            "dir": plugin_dir.name,
            "skills": skills,
            "agents": agents,
            "skill_meta": [load_skill(p) for p in sorted((plugin_dir / "skills").glob("*/SKILL.md"))],
        })
    return plugins


def build_marketplace(plugins: list[dict]) -> str:
    catalog = {
        "name": "grimoire-cc-mmz",
        "owner": OWNER,
        "metadata": METADATA,
        "plugins": [
            {
                "name": p["name"],
                "source": f"./plugins/{p['dir']}",
                "description": p["description"],
                "version": p["version"],
                "category": p["category"],
            }
            for p in plugins
        ],
    }
    return json.dumps(catalog, indent=2, ensure_ascii=False) + "\n"


def build_domains_table(plugins: list[dict]) -> str:
    lines = [
        DOMAINS_BEGIN,
        "",
        "## Domains → plugins",
        "",
        "| Plugin | Skills | Agents |",
        "| ------ | ------ | ------ |",
    ]
    for p in plugins:
        skills = ", ".join(p["skills"]) or "—"
        agents = ", ".join(p["agents"]) or "—"
        lines.append(f"| `{p['name']}` | {skills} | {agents} |")
    lines += ["", f"_{len(plugins)} plugins. This table is generated — run `scripts/generate-catalog.py`._", "", DOMAINS_END]
    return "\n".join(lines)


def build_readme_table(plugins: list[dict]) -> str:
    lines = [
        README_BEGIN,
        "",
        "| Plugin | Status | What it covers |",
        "| ------ | ------ | -------------- |",
    ]
    for p in plugins:
        lines.append(f"| `{p['name']}` | {status(p['description'])} | {p['description']} |")
    lines += ["", README_END]
    return "\n".join(lines)


def build_llms(plugins: list[dict]) -> str:
    lines = [
        "# grimoire-cc-mmz",
        "",
        "> Personal agent skills organized by domain. Install as Claude Code plugins "
        "(`/plugin marketplace add mnmz81/grimoire-cc-mmz`), into any agent with "
        "`npx skills add mnmz81/grimoire-cc-mmz`, or by symlink with `./install.sh`. "
        "Link text is the install name.",
        "",
        "Generated by scripts/generate-catalog.py — do not edit by hand.",
    ]
    for p in plugins:
        lines += ["", f"## {p['name']}", "", p["description"], ""]
        lines += [f"- [{s['name']}]({s['path']}): {s['description']}" for s in p["skill_meta"]]
    return "\n".join(lines) + "\n"


def splice_block(text: str, begin: str, end: str, table: str) -> str:
    """Replace the marked block, or append it if the markers are absent yet."""
    if begin in text and end in text:
        return re.sub(
            re.escape(begin) + r".*?" + re.escape(end),
            table,
            text,
            flags=re.DOTALL,
        )
    return text.rstrip() + "\n\n" + table + "\n"


def main() -> int:
    check = "--check" in sys.argv[1:]
    plugins = load_plugins()
    if not plugins:
        print("no plugins found under plugins/*/.claude-plugin/plugin.json", file=sys.stderr)
        return 1

    marketplace = build_marketplace(plugins)
    inventory_text = INVENTORY.read_text(encoding="utf-8") if INVENTORY.exists() else ""
    new_inventory = splice_block(inventory_text, DOMAINS_BEGIN, DOMAINS_END, build_domains_table(plugins))
    readme_text = README.read_text(encoding="utf-8") if README.exists() else ""
    new_readme = splice_block(readme_text, README_BEGIN, README_END, build_readme_table(plugins))
    llms = build_llms(plugins)

    if check:
        drift = []
        on_disk = MARKETPLACE.read_text(encoding="utf-8") if MARKETPLACE.exists() else ""
        if on_disk != marketplace:
            drift.append("marketplace.json out of sync with plugin.json manifests")
        # Versions must agree between each plugin.json and its marketplace entry.
        mp = json.loads(marketplace)["plugins"]
        for entry, p in zip(mp, plugins):
            if entry["version"] != p["version"]:
                drift.append(f"{p['name']}: version mismatch")
        if new_inventory != inventory_text:
            drift.append("INVENTORY.md domains table out of sync")
        if new_readme != readme_text:
            drift.append("README.md domains table out of sync")
        if (LLMS.read_text(encoding="utf-8") if LLMS.exists() else "") != llms:
            drift.append("llms.txt out of sync")
        if drift:
            print("CATALOG DRIFT:\n  - " + "\n  - ".join(drift), file=sys.stderr)
            print("Run: scripts/generate-catalog.py", file=sys.stderr)
            return 1
        print(f"catalog in sync: {len(plugins)} plugins")
        return 0

    MARKETPLACE.parent.mkdir(parents=True, exist_ok=True)
    MARKETPLACE.write_text(marketplace, encoding="utf-8")
    if INVENTORY.exists():
        INVENTORY.write_text(new_inventory, encoding="utf-8")
    if README.exists():
        README.write_text(new_readme, encoding="utf-8")
    LLMS.write_text(llms, encoding="utf-8")
    print(f"wrote marketplace.json ({len(plugins)} plugins), INVENTORY domains table, README domains table, and llms.txt")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
