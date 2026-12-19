#!/bin/sh
# inject.sh — make caveman and ponytail always-on by printing their skill bodies as context.
# Usage (from hooks.json): inject.sh session   -> plain text (SessionStart adds stdout to context)
#                          inject.sh subagent  -> SubagentStart JSON with additionalContext
# shortcut: no mode tracking; /caveman lite|ultra holds only through the conversation, subagents get the default.
dir=$(dirname "$0")/../skills
body() { awk 'NR==1 && /^---$/ {f=1; next} f && /^---$/ {f=0; next} !f' "$dir/$1/SKILL.md"; }
ctx=$(body caveman; printf '\n\n'; body ponytail)
if [ "$1" = subagent ]; then
  command -v python3 >/dev/null 2>&1 || exit 0
  printf '%s' "$ctx" | python3 -c 'import json,sys; print(json.dumps({"hookSpecificOutput": {"hookEventName": "SubagentStart", "additionalContext": sys.stdin.read()}}))'
else
  printf '%s\n' "$ctx"
fi
