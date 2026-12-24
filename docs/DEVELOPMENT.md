# Development

## Layout

```
behavior_pack/scripts/
  core/         utilities, event bus, profiles, saving, stats, damage, status effects
  performance/  adaptive engine: tiers, per-viewer budgets, metrics
  player/       join and leave, items, progress, crowns
  origin/       the Threshold, summoning, rebirth, Unique Skill reveal, reset
  races/ skills/ combat/ entities/ fx/
  world/        site planner and builder, residents, travel, events, music and fog
  quests/ guilds/ ui/ debug/
  data/         all content as plain data; gen_*.js and sites.js are generated
tools/          generators for every asset, plus build, checks and the server test runner
tests/suite/    in-game tests, never shipped
```

Modules talk through `core/bus.js`: `emit("kill", ...)`, `on("kill", fn, "where")`. A module listed in `modules.js` may export `startup(ev)`, `start()` and `init()`.

## Rules that keep it stable

- Stable API only: `@minecraft/server` 2.12.0 and `@minecraft/server-ui` 2.4.0. No experiments.
- Persistent state lives in the player profile (`core/state.js`). Everything on the session object is rebuilt at join.
- Saving writes to the inactive of two slots and then flips a header, so an interrupted save falls back to the previous one.
- All effects go through `fx/fx.js`. Never call `spawnParticle` directly, or the player's settings will not apply. Enemy warnings use the `tele` category, which is never reduced.
- Spend an item or crowns first, then grant. Never grant on a form result without checking again.

## Build

Needs Python 3.11+ with `numpy` and `Pillow`, Node 20+ and `ffmpeg`.

```
export NODE_PATH=$(npm root -g)
python3 tools/build.py            # regenerate everything, then package
python3 tools/build.py --fast     # items, entities, blocks, icons and text only
python3 tools/build.py --pack-only
```

The build stops without packaging if a JSON file or script does not parse, or an id or asset reference does not resolve (`tools/check.py`). Output: `dist/Isekai-Rebirth.mcaddon`.

## Tests on a real server

Set `ISK_SCRATCH` to a folder with `bds/` (an unpacked Bedrock Dedicated Server) and `level_template.dat` (a `level.dat` from any new world).

```
export ISK_SCRATCH=/path
SECS=100 python3 tools/run_tests.py combat quest:0/1 event:0/1
```

`group:part/parts` runs a slice; up to four servers run at once. Tests add the beta `server-gametest` module to a temporary copy only.

## Adding content

| To add | Edit |
|---|---|
| Skill | `scripts/data/skills.js`: name, element, text, cost and a list of operations from `skills/ops.js` |
| Unique Skill | `data/uniques.js`, plus rules in `skills/uniques.js` |
| Creature | `tools/data_mobs.py` and a model function in `tools/mobs_*.py` |
| Item | `tools/data_items.py` |
| Place | `tools/sites_a.py` or `sites_b.py`, then the plan in `world/sites.js` |
| Quest text, story chapter | `data/quests.js` |
| World event | a function in `KIND` in `world/events.js` |

## Operator commands

`/isekai:level`, `crowns`, `learn`, `event` (rift, dragon, outbreak, conflict, surge, merchant, veil), `goto`, `spawn`, `gauge`. World rules (events, monster strength, player combat, building protection) are in Settings, World settings.
