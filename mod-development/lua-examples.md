---
title: Lua examples
---

# Lua examples

Short scripts from WobblyScript's own README and packs, to read and copy.

CWAN installs WobblyScript. The [example packs](#example-packs) need version 1.1 or newer; the rest also runs in 1.0. [Lua scripts](lua-scripts.md) explains what a pack is and where its files go.

## Say hello to everyone who joins

An add-on runs for as long as its pack is on. This one greets players:

```lua
addons.register{
  id = "greeter",
  name = "Greeter",
  start = function()
    for _, p in ipairs(players.all()) do log.info("here: " .. p.name) end
    events.on("player_joined", function(p)
      local name = string.gsub(p.name, "[<>%c]", "") -- banners read rich text
      notify.banner(nil, "Hi " .. name .. "!")
    end)
    events.on("player_left", function(p) log.info(p.name .. " left") end)
    events.on("world_unloading", function() log.info("bye") end)
  end,
}
```

From the [WobblyScript README, "Add-ons and game modes"](https://github.com/Wobbly-CWAN/WobblyScript#add-ons-and-game-modes). The README's examples are run by the project's own tests, so they stay right.

## A countdown

A task is a function that can wait without stopping the game:

```lua
addons.register{ id = "countdown", start = function()
  task.spawn(function()
    for i = 3, 1, -1 do
      notify.banner(nil, tostring(i))
      wait(4)
    end
    log.info("go")
  end)
end }
```

Banners go out at most one every 4 seconds, so the countdown waits that long between numbers.

<!-- preview: v1-countdown.mp4 -->

From the [README, "Tasks"](https://github.com/Wobbly-CWAN/WobblyScript#tasks), with a longer wait between the numbers. The section after it shows [commands](https://github.com/Wobbly-CWAN/WobblyScript#commands) players can type.

## A whole game: Tag

Tag is a full game mode in two files. The rules that need no game sit in a file of their own, such as how many players are "it":

```lua
function rules.it_count(n)
  if n >= 13 then return 3 end
  if n >= 7 then return 2 end
  return 1
end
```

The other file runs the rounds: it colours players, takes outfits off and puts them back, keeps score, and reads the host's settings.

- [Packs/tag/shared/rules.lua](https://github.com/Wobbly-CWAN/WobblyScript/blob/v1.1.0/Packs/tag/shared/rules.lua): the rules
- [Packs/tag/server/main.lua](https://github.com/Wobbly-CWAN/WobblyScript/blob/v1.1.0/Packs/tag/server/main.lua): the game
- [Packs/tag/wobblyscript.json](https://github.com/Wobbly-CWAN/WobblyScript/blob/v1.1.0/Packs/tag/wobblyscript.json): the description file, with four settings

## Example packs

Three small packs show the calls added in 1.1.0. They aren't built into WobblyScript, and comments in each file explain it. They pass their tests outside the game; none has been run in a game yet.

| Pack | What it shows | The host has to allow |
|---|---|---|
| [King of the hill](https://github.com/Wobbly-CWAN/WobblyScript/tree/v1.1.0/docs/examples/king-of-the-hill) | A game mode that scores whoever stands alone in an area, and moves the area and its flag every minute. | `spawn` |
| [Checkpoint dash](https://github.com/Wobbly-CWAN/WobblyScript/tree/v1.1.0/docs/examples/checkpoint-dash) | A race in which the host places the gates with a command, and a player who respawns is taken back to their last gate. | `spawn` |
| [Prop storm](https://github.com/Wobbly-CWAN/WobblyScript/tree/v1.1.0/docs/examples/prop-storm) | An add-on that drops beach balls around players and shakes their cameras while the weather is a storm. It doesn't start the storm. | `spawn` and `players.control` |

To try one, copy its whole folder into `CWAN/scripts/` in your game folder, switch the pack on, and tick what it asks for. [Permissions](lua-scripts.md#permissions) explains the ticks.

Have an example worth showing? [Tell us in Discussions](https://github.com/orgs/Wobbly-CWAN/discussions).
