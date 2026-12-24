# Known limitations

## Not verified

- **Nothing has been seen in a real game client.** All testing ran on Bedrock Dedicated Server with simulated players. Models and textures were checked with an offline renderer; particles, animations, camera scenes, forms, HUD glyphs, fog, first-person poses and sound mix still need a look on a phone and with a controller.
- **Sound was checked by measurement, not by ear.**
- **Phone frame rate has not been measured.** The server load test shows script cost and how many effects are sent, not how fast a given phone draws them.
- Leaving and returning was tested by rebuilding the session from saved data, and world data across a real server restart. A real account disconnecting and reconnecting was not.
- Direct tapping of waystones, boards and chests could not be triggered by a simulated player. The code behind each was tested by calling it.

## Platform limits

- Bedrock does not let an add-on read graphics settings or frame rate. Automatic mode uses the memory tier the device reports plus the measured server tick.
- Skills are cast with items, because add-ons cannot add touch buttons.
- Weather cannot be read directly in the stable API; the add-on follows weather changes from the moment it loads.
- NPC and menu text is English only.

## Behaviour to know about

- Towns are placed about 200 to 2,200 blocks from spawn and built when someone comes near. On slow hosts a town can take up to about 20 seconds to rise.
- Digging and explosions are blocked inside towns and dungeons. An operator can turn this off.
- Two add-ons that both replace the player's appearance cannot be used together; this one does, to show races and transformations.
- `Recipe "minecraft:iron_nugget" has the same ingredients` in the server log is harmless.
