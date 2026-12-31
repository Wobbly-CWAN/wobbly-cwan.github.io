---
title: Lua examples
---

# Lua examples

Short scripts from WobblyScript's own README and packs, to read and copy.

These run in WobblyScript 1.0, which CWAN installs. [Lua scripts](lua-scripts.md) explains what a pack is and where its files go.

## Say hello to everyone who joins

An add-on runs for as long as its pack is on. This one greets players:

```lua
addons.register{
  id = "greeter",
  name = "Greeter",
  start = function()
    for _, p in ipairs(players.all()) do log.info("here: " .. p.name) end
    events.on("player_joined", function(p)
      notify.banner(nil, "Hi " .. p.name .. "!")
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

- [Packs/tag/shared/rules.lua](https://github.com/Wobbly-CWAN/WobblyScript/blob/v1.0.1/Packs/tag/shared/rules.lua): the rules
- [Packs/tag/server/main.lua](https://github.com/Wobbly-CWAN/WobblyScript/blob/v1.0.1/Packs/tag/server/main.lua): the game
- [Packs/tag/wobblyscript.json](https://github.com/Wobbly-CWAN/WobblyScript/blob/v1.0.1/Packs/tag/wobblyscript.json): the description file, with four settings

Have an example worth showing? [Tell us in Discussions](https://github.com/orgs/Wobbly-CWAN/discussions).
