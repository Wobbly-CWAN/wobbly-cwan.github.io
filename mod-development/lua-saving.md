---
title: A game that remembers its players
---

# A game that remembers its players

Ann was a farmer in your town yesterday and had 40 coins. Today you open the world again, and the town should still know that. On this page you build such a roleplaying game: each player has a job and earns coins, the whole town counts its deliveries, and all of it is there the next time you play.

It begins with a small script that you can try right away. The sections after it explain the parts of the town one by one. They don't run on their own: the [complete script](#the-whole-script) is further down, with the steps to play it.

You need WobblyScript 1.2.0. If `wobblyscript.json` and `modes.register` are new to you, start with [Your first Lua script](lua-first-script.md).

Scripts run on the host's PC, and so does the saving. Friends who play without mods can have a job and coins like everybody else.

## Make the pack

Make a folder `town` in `CWAN/scripts`, in the folder of the game you play with mods. [Make the folder](lua-first-script.md#make-the-folder) shows where that is for Steam and for PC Game Pass. Put this in `town/wobblyscript.json`:

```json
{
  "id": "town",
  "name": "Our town",
  "version": "0.1.0",
  "wobblyscript": "1.2",
  "permissions": [ "world.spawn" ],
  "modes": [ { "id": "town", "name": "Our town" } ]
}
```

The permission is for the signs that the script puts into the world later. The host allows it with a tick beside the pack: **Allow Our town: spawn props and vehicles (some, like potions, affect players)**. The PC remembers the answer. Without the tick the town works, but it has no signs.

## Remember one number

Begin with a small script in `town/server/main.lua`. It counts how often each player has been here:

```lua
players.joined:connect(function(player)
  local visits = player.data:get("visits", 0) + 1
  player.data:set("visits", visits)
  player:banner("Hello, " .. player.name .. "! Visit number " .. visits)
end)
```

Switch the pack on under **Mods** in the pause menu, tick the permission, and load the world again. The banner says visit number 1. Go back to the main menu, open the same world once more, and it says 2.

`player.data` is what your pack remembers about one player:

- `player.data:get("visits", 0)` reads the value with the name `visits`. The 0 is the answer for somebody who has none yet. Without it, the answer is `nil`.
- `player.data:set("visits", visits)` keeps the new value under that name.
- `player.data:remove("visits")` forgets it.

You don't have to do anything for the saving itself. WobblyScript writes the values to the world's save folder about a second after a change, and once more when the pack stops.

**What friends without mods see:** the banner. The three calls themselves show nothing to anybody.

## One player or the whole world?

There are two places to keep something:

| | `player.data` | `storage` |
|---|---|---|
| Belongs to | one player | the whole world |
| In our town | job, coins | number of deliveries, where the farm is |
| Read | `player.data:get("coins", 0)` | `storage.get("deliveries", 0)` |
| Write | `player.data:set("coins", 10)` | `storage.set("deliveries", 1)` |
| Forget | `player.data:remove("coins")` | `storage.remove("deliveries")` |
| Is it saved? | `player.data.is_saved` | `storage.is_saved` |

Watch the sign in front of `get`, `set` and `remove`: it's a `:` after `player.data`, and a `.` after `storage`.

Each world has its own values, and so does each pack. A second pack can't read what `town` saved. The island and Space are two maps of the same world. Going by the code, a pack finds the same values on both, but that hasn't been tried in the game yet.

You can save numbers, texts, `true` and `false`, positions, colours, and tables of these. A player, a spawned thing or a function can't be saved. To remember a player, use their `player.data`.

## Let the host place the town

The town needs a farm, a harbour and a market. Instead of writing numbers into the script, the host walks to each place and types a command. The script remembers the three positions for this world:

```lua
local places_key = "places_" .. world.map

commands.register{
  id = "place",
  help = "farm, harbour or market: puts it where you stand",
  run = function(player, words)
    local name = words[1]
    if not signs[name or ""] then return "type cmd place farm, cmd place harbour or cmd place market" end
    if not player.position then return "try again when you stand somewhere" end
    local places = storage.get(places_key, {})
    places[name] = player.position
    storage.set(places_key, places)
    return "the " .. name .. " is here now"
  end
}
```

`commands.register` adds a command for the console (F6). The host types `cmd place farm`, and `words[1]` is then `farm`. The text after `return` is the answer in the console. `signs` is a table at the top of the script with an entry for each of the three places, so a typing mistake gets an answer too. `signs[name or ""]` looks for an empty name when no word was typed.

`world.map` is the map you are on, for example `island` or `space`. It is part of the name here, because a position on the island is somewhere else in Space.

A command is modkit-only: typing it needs [ModdingToolkit](../mods/moddingtoolkit/). Here only the host types it, and the host has it.

## Change a table

The command above has three lines that belong together:

```lua
local places = storage.get(places_key, {})
places[name] = player.position
storage.set(places_key, places)
```

`get` gives you a copy. You can change it as you like, and what is saved stays as it was until you call `set`. So a table always takes three steps: get it, change it, set it again. When you leave out the third one, there is no error. The change is gone the next time you ask.

The town uses the same steps to count how often each player has worked in each job:

```lua
local done = player.data:get("done", {})
done[job] = (done[job] or 0) + 1
player.data:set("done", done)
```

`done` can be `{ farmer = 4, fisher = 1 }`. For somebody who has never been a farmer, `done.farmer` is `nil`, and `or 0` makes a zero out of it.

## Give out jobs

Whoever comes to the farm becomes a farmer, and at the harbour you become a fisher:

```lua
for name, job in pairs(jobs) do
  areas.circle(places[name], 5).entered:connect(function(player)
    carrying[player.id] = job
    player.data:set("job", job)
    player:banner("You are a " .. job .. ". Take your goods to the market")
  end)
end
```

`areas.circle(places[name], 5)` is an area that reaches 5 metres in each direction, and `entered` runs when a player comes into it, or is in there already when the mode starts. [Places and areas](lua-places.md#areas) has more about them. `pairs` goes through a table that has names in place of numbers.

`carrying` is an ordinary table of the script. It holds who has goods with them, and it isn't saved. When a player leaves or the game ends, the goods are gone. That's a choice you make for each thing in your game: what has to be there tomorrow goes into `player.data`, the rest can stay in a `local`.

An area can't be seen by anybody, with or without mods. That's why the town has signs.

## Put up signs

```lua
task.every(10, function()
  for name, kind in pairs(signs) do
    local thing = things[name]
    if not (thing and thing.is_valid) then
      things[name] = world.spawn(kind, places[name], { anchored = true })
    end
  end
end)
```

`world.spawn` puts a thing of the game into the world: a wagon at the farm, an anchor at the harbour and a treasure chest at the market. `anchored = true` holds it in place, so nobody can drag it away.

A thing can only appear when a player is near its place and nobody stands on the spot. It can also go away when everybody has left that part of the map. So the script looks every 10 seconds and puts up each sign that is missing. [A ball, two goals and a score](lua-things-and-goals.md) has more about spawned things. When you have placed the market and stay on the spot, take a few steps to the side.

The end of the mode takes the signs away again.

## Pay at the market

```lua
local coins = player.data:get("coins", 0) + 10
player.data:set("coins", coins)

local deliveries = storage.get("deliveries", 0) + 1
storage.set("deliveries", deliveries)
```

The coins belong to the player, and the deliveries to the town. On every tenth delivery the script tells everybody about it, with `players.banner`.

These coins are a number in your pack. They have nothing to do with the money in the game, and nobody's game money changes.

## Welcome people back

A player who has a job gets another greeting than somebody new:

```lua
players.joined:connect(function(player)
  local job, coins = player.data:get("job"), player.data:get("coins", 0)
  if not player.data.is_saved then
    player:banner("Welcome! Coins aren't saved for you here. Get a job at the farm or the harbour")
  elseif job then
    player:banner("Welcome back, " .. job .. "! You have " .. coins .. " coins")
  else
    player:banner("Welcome! Get a job at the farm or the harbour")
  end
end)
```

There are cases in which WobblyScript can't recognise a player the next time, and [What isn't saved](#what-isnt-saved) lists them. `player.data.is_saved` is `false` then. `get` and `set` still work, so the player can take part today. Tell them, so that nobody collects coins for an evening and wonders where they went.

## The whole script

This is all of `town/server/main.lua`:

```lua
-- Our town: get a job, bring goods to the market, earn coins.
-- The host sets it up once: cmd place farm, cmd place harbour, cmd place market. Then: mode town

local jobs = { farm = "farmer", harbour = "fisher" }
local signs = { farm = "wagon", harbour = "anchor", market = "treasure_chest" }
local places_key = "places_" .. world.map

commands.register{
  id = "place",
  help = "farm, harbour or market: puts it where you stand",
  run = function(player, words)
    local name = words[1]
    if not signs[name or ""] then return "type cmd place farm, cmd place harbour or cmd place market" end
    if not player.position then return "try again when you stand somewhere" end
    local places = storage.get(places_key, {})
    places[name] = player.position
    storage.set(places_key, places)
    return "the " .. name .. " is here now"
  end
}

modes.register{ on_start = function()
  local places = storage.get(places_key, {})
  if not (places.farm and places.harbour and places.market) then
    return false, "place the farm, the harbour and the market first, with cmd place"
  end

  local carrying = {}  -- the job a player has goods from, by player.id
  local things = {}    -- the signs that stand in the world

  players.joined:connect(function(player)
    local job, coins = player.data:get("job"), player.data:get("coins", 0)
    if not player.data.is_saved then
      player:banner("Welcome! Coins aren't saved for you here. Get a job at the farm or the harbour")
    elseif job then
      player:banner("Welcome back, " .. job .. "! You have " .. coins .. " coins")
    else
      player:banner("Welcome! Get a job at the farm or the harbour")
    end
  end)

  for name, job in pairs(jobs) do
    areas.circle(places[name], 5).entered:connect(function(player)
      carrying[player.id] = job
      player.data:set("job", job)
      player:banner("You are a " .. job .. ". Take your goods to the market")
    end)
  end

  areas.circle(places.market, 5).entered:connect(function(player)
    local job = carrying[player.id]
    if not job then return end
    carrying[player.id] = nil

    local coins = player.data:get("coins", 0) + 10
    player.data:set("coins", coins)

    local done = player.data:get("done", {})
    done[job] = (done[job] or 0) + 1
    player.data:set("done", done)
    player:banner("10 coins! You have " .. coins .. ". Deliveries as a " .. job .. ": " .. done[job])

    local deliveries = storage.get("deliveries", 0) + 1
    storage.set("deliveries", deliveries)
    if deliveries % 10 == 0 then
      players.banner("The town has had " .. deliveries .. " deliveries!")
    end
  end)

  task.every(10, function()
    for name, kind in pairs(signs) do
      local thing = things[name]
      if not (thing and thing.is_valid) then
        things[name] = world.spawn(kind, places[name], { anchored = true })
      end
    end
  end)
end }
```

<!-- picture: lua12-saving-market | still | A character in front of the treasure chest at the market, with the banner "10 coins! You have 40. Deliveries as a farmer: 4". The wagon of the farm in the background if the places are close enough. -->

`deliveries % 10` is what is left over when you divide by 10. It is 0 at 10, 20, 30 and so on.

### Play it

1. Load the world again, so that the game reads the new script.
2. Walk to the place for the farm, open the console with F6 and type `cmd place farm`. Do the same with `cmd place harbour` and `cmd place market`. Leave at least 15 metres between them.
3. Type `mode town`. The signs appear within about 10 seconds, each one when somebody is near.
4. Walk to the wagon, and then to the treasure chest. You have 10 coins.
5. Go to the main menu, open the world again and type `mode town`. The banner says "Welcome back, farmer! You have 10 coins".

Step 2 is needed once for each world. To move a place, type its command again somewhere else and start the mode again.

To play with friends, open **Play World** on the main menu, press **Custom Game**, and tick **Our town** and its permission in the **Custom Multiplayer Game** window before you host. Choose the same world, because its values are in there.

## When a player leaves and comes back

Coins and job are saved at the moment they change, so the script has nothing to do when somebody leaves. When they join again, they are a new `player` with a new `player.id`, as [Players and teams](lua-players.md#one-player) explains. Their `player.data` has the old values again, if `is_saved` was true for them.

`player.data` also still works after somebody has left. That is useful when your script pays later:

```lua
players.left:connect(function(player)
  local coins = player.data:get("coins", 0)
  player.data:set("coins", coins + 5)
end)
```

This gives everybody 5 coins when they go, and they find them the next time. Don't use `player.id` as a name in `storage`: the same person has another one the next time, and you would never find the value again.

When a mode ends, colours, spawned things and areas go away by themselves. Saved values stay. To begin again from zero, remove them, in the script or with [`ws data`](#look-at-the-saved-values).

## What isn't saved

For most players and places, saving works or should work. This table has all cases, and how sure we are of each:

| Who or where | What happens | How we know |
|---|---|---|
| The host | Saved. Also after the world was closed and hosted again | Tried in the game |
| A friend who joined by IP address | Works while they are here. After they leave and join again, they start from nothing | Tried in the game |
| A friend who joined with a Steam or Epic account | Should be saved, under their account | **Not proven yet:** we haven't tried it with a second account |
| The second player on a split screen | Should be saved for the seat, so whoever plays there gets the same values | Not tried yet |
| Anybody, when the host goes from the island to Space or back | The values should be the same on both maps | Read in the code |
| Anybody in the arcade | Nothing is saved, neither `player.data` nor `storage` | Read in the code |
| A file that can't be read | WobblyScript leaves the file alone and saves nothing over it. The log says so | Read in the code |

What was tried ran in the Steam version. On PC Game Pass the saving hasn't been tried yet. Until somebody has tried it there and with a second account, test your own game with a friend: let them earn something, leave, and join again.

Someone who plays the same world once through Steam and once through Epic or PC Game Pass has two accounts, and so two sets of values. For the host this doesn't matter: WobblyScript also recognises the host's PC.

Values that aren't saved last as long as your pack runs, or for a guest who joined by IP, until they leave. `ws reload` in dev mode clears them. Saved values survive it.

## How much fits

| Limit | |
|---|---|
| A name, such as `"coins"` | 1 to 100 characters |
| One value | 256 KB |
| Everything about one player | 256 KB |
| Everything of one pack in one world | 8 MB |
| Tables inside tables | 8 deep |

Jobs, coins and small tables stay far below that. When something doesn't fit, `set` changes nothing and gives back `false, "too much data"`. At 80 percent there is a warning in the log. Lists that grow without end are the usual reason, for example one with every delivery there ever was. Keep a number, or the last ten entries.

Saving often is fine. WobblyScript collects changes and writes them together, about a second after the first one. When a pack has more than 256 KB, it writes every 10 seconds, and above 1 MB every 30 seconds. If the PC loses power, the changes since the last writing are lost.

## Look at the saved values

The host can type these in the console (F6). They also work when dev mode is off.

| Command | What it does |
|---|---|
| `ws data town` | Lists the names of the values in `storage`, and one line for each player: a code, how much is saved, the last day they were here, and their name if they are here now |
| `ws data town reset world` | Removes the values in `storage` |
| `ws data town reset 3f9a1c` | Removes the values of the player with that code |
| `ws data town reset all` | Removes both, for everybody |
| `ws data town prune 90` | Removes players who haven't been here for 90 days. Hosts and players who are here stay |
| `ws data town copy-to newtown` | Copies everything to a pack with another `id`. Both packs have to be off |

The answer to `ws data town` looks like this:

```text
town, the world: 157 B: "deliveries", "places_island"
  128e13  34 B  last here 2027-01-01  Ann  host
  56e89a  11 B  last here 2026-12-30
```

Only the first one works at once. The others tell you what they would do. To do it, type the same line again with `confirm` at the end, for example `ws data town reset world confirm`. `reset` and `prune` first write a copy of the values into the world's `Mods` folder, and the answer tells you its name.

`copy-to` is for the day you rename your pack. The values belong to the `id` in `wobblyscript.json`, so a pack with a new `id` starts empty.

The list shows codes and no account numbers, and a script can't read them either.

## What friends without mods see

- The banners: their greeting, their job, their coins, the town's tenth delivery.
- The three signs, because they are things of the game.
- They earn and keep coins like you do, with the limits under [What isn't saved](#what-isnt-saved).

They can't type `cmd place` or `ws data`, because they have no console. Nothing in the game waits for them to do it.

## Try three changes

- Pay more for the longer way: write `local pay = { farmer = 10, fisher = 15 }` at the top, and add `pay[job]` in place of 10. Change the number in the banner too.
- Add a baker. `jobs` and `signs` each need one more entry, and the `if` in `on_start` has to ask for the new place as well.
- Let coins buy something. At a fourth place, take 50 coins if the player has them, and colour the player gold with `player:tint(color.rgb(1, 0.8, 0))`. The colour goes away when the mode ends, so save that they bought it, and colour them again in `players.joined`.

## What went wrong

| What you see | What it means |
|---|---|
| Coins start from 0 each time | `player.data.is_saved` is false for this player, or you opened another world |
| A change in a table is gone | The `set` after the change is missing. See [Change a table](#change-a-table) |
| `player.data:set("coins") got nil: check the value first, or use player.data:remove("coins")` | The value is `nil`, often because of a typing mistake in the name of a variable. The old value is still there |
| `storage.set("best"): a player can't be saved` | Save something about the player, for example `player.name`, or use their `player.data` |
| `call it with ':' like player.data:get(key)` | `player.data` needs a `:` before `get`, `set` and `remove` |
| `call it with '.' like storage.get(...)` | `storage` needs a `.` |
| The mode doesn't start, and the host reads `place the farm, the harbour and the market first, with cmd place` | One of the three places is missing for this map. Go there and type its command |
| No signs | Nobody is near, somebody stands on the spot, or the host hasn't allowed the permission. `ws errors` and the log tell you which |
| `town's saved data isn't loaded yet; try again in a few seconds` | You typed `ws data` right after the world was opened. Type it again |

Next: [A whole game: Tag](lua-mode-tag.md)
