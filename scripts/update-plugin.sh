#!/usr/bin/env bash
# update-plugin.sh — sync the current repo state into Claude Code's local
# marketplace clone and plugin cache so changes take effect on next session.
#
# BRANCH GUARD: only runs on the 'main' branch. Feature branches are blocked
# to prevent incomplete or untested changes from reaching the local plugin system.
#
# Usage: scripts/update-plugin.sh
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

REQUIRED_BRANCH="main"
MARKETPLACE_CLONE="$HOME/.claude/plugins/marketplaces/grimoire-cc-mmz"
PLUGIN_CACHE="$HOME/.claude/plugins/cache/grimoire-cc-mmz"
INSTALLED_PLUGINS="$HOME/.claude/plugins/installed_plugins.json"
CATALOG_CACHE="$HOME/.claude/plugins/plugin-catalog-cache.json"
MARKETPLACE="$ROOT/.claude-plugin/marketplace.json"

# --- Branch guard ---
CURRENT_BRANCH=$(git rev-parse --abbrev-ref HEAD)
if [ "$CURRENT_BRANCH" != "$REQUIRED_BRANCH" ]; then
  echo "ERROR: update-plugin.sh can only run on '$REQUIRED_BRANCH'."
  echo "       Current branch: '$CURRENT_BRANCH'"
  echo "       Merge your changes to $REQUIRED_BRANCH first, then re-run."
  exit 1
fi

# --- Step 1: Regenerate catalog ---
echo "==> Regenerating catalog..."
python3 scripts/generate-catalog.py
echo "    done."

# --- Step 2: Sync into marketplace clone ---
if [ -d "$MARKETPLACE_CLONE" ]; then
  echo "==> Syncing to marketplace clone..."
  rsync -a --delete \
    --exclude='.git' \
    --exclude='.DS_Store' \
    --exclude='node_modules' \
    --exclude='__pycache__' \
    "$ROOT/" "$MARKETPLACE_CLONE/"
  echo "    synced."
else
  echo "    !! marketplace clone not found at $MARKETPLACE_CLONE — skipping."
fi

# --- Step 3: Clear plugin cache ---
if [ -d "$PLUGIN_CACHE" ]; then
  echo "==> Clearing plugin cache..."
  rm -rf "$PLUGIN_CACHE"
  echo "    cleared."
fi

# --- Step 4: Update SHA in installed_plugins.json ---
if [ -f "$INSTALLED_PLUGINS" ]; then
  LOCAL_SHA=$(git rev-parse HEAD 2>/dev/null || echo "local")
  echo "==> Updating installed_plugins.json (sha: $LOCAL_SHA)..."
  python3 -c "
import json, sys
path, sha = sys.argv[1], sys.argv[2]
with open(path) as f:
    data = json.load(f)
n = 0
for key, entries in data.get('plugins', {}).items():
    if '@grimoire-cc-mmz' not in key:
        continue
    for e in entries:
        e['gitCommitSha'] = sha
        n += 1
with open(path, 'w') as f:
    json.dump(data, f, indent=2)
    f.write('\n')
print(f'    updated {n} entries.')
" "$INSTALLED_PLUGINS" "$LOCAL_SHA"
fi

# --- Step 5: Prune orphaned installed entries ---
# After a consolidation, installed_plugins.json can still list @grimoire-cc-mmz
# plugins that no longer exist in the marketplace (e.g. bug-hunting after it was
# folded into debugging). Those orphans error on load, so drop any whose name is
# not in the current marketplace.json.
if [ -f "$INSTALLED_PLUGINS" ]; then
  echo "==> Pruning orphaned installed entries..."
  python3 -c "
import json, sys
installed_path, marketplace_path = sys.argv[1], sys.argv[2]
valid = {p['name'] for p in json.load(open(marketplace_path))['plugins']}
data = json.load(open(installed_path))
removed = []
for key in list(data.get('plugins', {})):
    if key.endswith('@grimoire-cc-mmz') and key.split('@', 1)[0] not in valid:
        del data['plugins'][key]; removed.append(key)
json.dump(data, open(installed_path, 'w'), indent=2); open(installed_path, 'a').write('\n')
print('    removed: ' + (', '.join(removed) if removed else 'none'))
" "$INSTALLED_PLUGINS" "$MARKETPLACE"
fi

# --- Step 6: Invalidate the catalog cache ---
# /plugin reads plugin-catalog-cache.json, not the marketplace clone. Without
# clearing it, newly added plugins are reported "not found in marketplace" until
# the cache is rebuilt. Removing it forces a rebuild on next launch.
if [ -f "$CATALOG_CACHE" ]; then
  echo "==> Invalidating catalog cache..."
  rm -f "$CATALOG_CACHE"
  echo "    cleared (rebuilds on next launch)."
fi

# --- Step 7: Rebuild the cache and move bumped plugins to their new version ---
# Step 3 deletes the cache and nothing refills it, so every installed plugin
# would fail to load. Steps 3-4 also keep each entry's old version and
# installPath. `claude plugin install` re-creates a missing cache folder;
# `claude plugin update` moves a bumped plugin to its new version. Project- and
# local-scope installs belong to other projects, so they are only reported.
stale_entries() {
  python3 -c "
import json, os, sys
installed_path, marketplace_path = sys.argv[1], sys.argv[2]
latest = {p['name']: p.get('version') for p in json.load(open(marketplace_path))['plugins']}
for key, entries in json.load(open(installed_path)).get('plugins', {}).items():
    if not key.endswith('@grimoire-cc-mmz'):
        continue
    name = key.split('@', 1)[0]
    for e in entries:
        missing = not os.path.isdir(e.get('installPath', ''))
        if missing or e.get('version') != latest.get(name):
            print(key, e.get('scope', 'user'), e.get('version'), latest.get(name), 'missing' if missing else 'bumped')
" "$INSTALLED_PLUGINS" "$MARKETPLACE"
}

if [ -f "$INSTALLED_PLUGINS" ]; then
  STALE=$(stale_entries)
  if [ -n "$STALE" ]; then
    echo "==> Rebuilding cache / updating plugins..."
    if command -v claude >/dev/null 2>&1; then
      while read -r id scope old new why; do
        if [ "$scope" = "user" ]; then
          echo "    $id: $old -> $new ($why)"
          if [ "$why" = "missing" ]; then
            claude plugin install "$id" --scope user </dev/null
          fi
          claude plugin update "$id" --scope user </dev/null
        else
          echo "    !! $id ($scope scope): run 'claude plugin update $id --scope $scope' in that project."
        fi
      done <<< "$STALE"
      STILL=$(stale_entries | awk '$2 == "user"')
      if [ -n "$STILL" ]; then
        echo "    !! still on an old version after the update:"
        echo "$STILL"
        exit 1
      fi
    else
      echo "    !! claude CLI not found. Run 'claude plugin update <id> --scope <scope>' for:"
      echo "$STALE"
    fi
  fi
fi

echo ""
echo "==> Done. Restart Claude Code, then: /plugin install <name>@grimoire-cc-mmz"
