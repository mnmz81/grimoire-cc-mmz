# Upstream source

| Skill | Source | Commit | License |
| --- | --- | --- | --- |
| `unslop` | [heydamir/unslop](https://github.com/heydamir/unslop) `skills/unslop/` | `7b01aa91a3f0074dadc00d6d4b3d098ab12dcbfd` | CC-BY-4.0, see `LICENSE` |

Created by Damir Sokolovsky ([@heydamir](https://x.com/heydamir)). Keep this credit in any copy or adaptation.

## Changes from upstream

Both changes are marked with a `// grimoire:` comment.

- `scripts/snapshot.mjs`: the saved snapshot of an untrusted page also loses `on*` attributes, `javascript:` / `vbscript:` URLs, and `iframe`, `object`, `embed`, `base` and `meta[http-equiv]` elements.
- `scripts/story.mjs`: the local render server answers only requests whose `Host` is `127.0.0.1:<port>` or `localhost:<port>`, against DNS rebinding.
