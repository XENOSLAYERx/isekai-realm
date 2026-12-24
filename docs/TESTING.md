# Testing report

Target: Bedrock Dedicated Server 1.26.71.1, stable script modules, simulated players. The counts are from the last run of each group.

## In-game tests (behaviour on a running server)

| Group | Covers | Checks | Failed |
|---|---|---|---|
| skills (8 parts) | every skill is cast and must do damage where it claims to | 420 | 0 |
| combat | damage, guard, parry, dodge, combos, statuses, uniques, rarity odds | 221 | 0 |
| mobs (6 parts) | every attack of every creature | 258 | 0 |
| grow (5 parts + 2) | both evolution paths and forms of 18 races, saves, reset, separation of players | 635 | 0 |
| origin (3 parts) | summoned, reborn elf, reborn spirit | 29 | 0 |
| wgen (9 parts) | all 26 kinds of place raised on real terrain | 1,498 | 0 |
| people (6 parts) | town life, dungeon, chests, boss altar, gates, raid, escort, exploring, HUD, dungeon surge | 70 | 0 |
| npc (2 parts) | every service of every resident, economy | 188 | 0 |
| quest (4 parts) | board, contracts, examinations, party, both stories | 237 | 0 |
| event (2 parts) | world events, ambush, mercy | 31 | 0 |
| ui (2 parts) | 82 pages, 235 presses, slots, storage, settings | 79 | 0 |
| persist (2 runs) | world data across a server restart | 5 | 0 |
| perf | 4 players casting among 40 to 80 creatures | 13 | 0 |

## Load test (server side, 4-core Linux host)

| Scene | Average tick | Worst | Effects sent per second |
|---|---|---|---|
| Idle | 50 ms | 66 ms | 0 |
| 40 creatures, Ultra | 50 ms | 77 ms | 1,437 |
| 40 creatures, Performance | 50 ms | 72 ms | 255 |
| 80 creatures, Automatic | 50 ms | 54 ms | stepped down to Performance |

50 ms is full speed.

## Static validation (files only)

JSON and script syntax; every texture, model, animation, particle, sound, icon, item, structure and text reference; reachability of every place on foot. The finished `.mcaddon` was unpacked and started on a clean server without experiments: no errors.

## Bugs these tests found and fixed

Merchant King could resell goods at a profit. The manual Performance setting saved far less than it should. Eidra could be missing when a fast player arrived there. Escorts were lost when the player used a waystone. A world event with no open ground nearby was skipped for a whole interval instead of retried. The build could package a script that did not parse; it now refuses to.
