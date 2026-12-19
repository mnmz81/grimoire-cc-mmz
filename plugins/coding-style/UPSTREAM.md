# Upstream sources

| Skill | Source | Commit | License |
| --- | --- | --- | --- |
| `caveman` | [JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman) `skills/caveman/SKILL.md` (v4.0.1) | `bad48a0e1df55e05e3f52249afa35ecc1909ee76` | Apache-2.0, see `LICENSES/caveman-LICENSE` and `LICENSES/caveman-NOTICE` |
| `ponytail` | [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail) `skills/ponytail/SKILL.md` (v5.3.2) | `09c434ab73ca43761c5d8b0c5d341926c2fba710` | MIT, see `LICENSES/ponytail-LICENSE` |

## Changes from upstream

- `caveman`: the line about `ultracave` / `megacave` aliases and the hook-tracked mode was replaced with a short description of the levels, since this plugin ships neither those skills nor a mode tracker.
- `ponytail`: unchanged.
- `hooks/inject.sh` is new. It replaces the upstream Node hooks with one script that prints both skill bodies at SessionStart and SubagentStart.
