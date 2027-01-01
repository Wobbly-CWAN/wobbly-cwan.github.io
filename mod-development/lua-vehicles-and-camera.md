---
title: "Vehicles and the camera: a race"
---

# Vehicles and the camera: a race

On this page you build a race. Each player gets a go-kart at a start place of their own, nobody can drive before "Go!", and the host chooses the number of laps. At the end the camera shows everyone the winner.

You need to know [areas](lua-places.md#areas) and how [holding players](lua-places.md#hold-players-at-the-start) works. For the flags, read [A ball, two goals and a score](lua-things-and-goals.md) first.

**What friends without mods see:** they sit in their go-kart, are held and let go, and see the banners, the flags and the winner in the camera like everybody else. They need nothing installed.

<!-- picture: lua12-race-play | clip, 10 s | Two go-karts next to each other at the start, "Go!", both drive off past a flag; then the winner's picture from the front. -->

## The pack

Make a new folder `race` in `CWAN/scripts`, with a folder `server` in it. This is `race/wobblyscript.json`:

```json
{
  "id": "race",
  "name": "Village race",
  "version": "0.1.0",
  "wobblyscript": "1.2",
  "permissions": [ "world.spawn", "players.control" ],
  "settings": [
    { "id": "laps", "name": "Laps", "type": "number", "min": 1, "max": 10, "step": 1, "default": 2 }
  ],
  "modes": [ { "id": "race", "name": "Village race" } ]
}
```

There are two permissions, because putting a player into a vehicle needs both: `world.spawn` for the vehicle, and `players.control` for the player. The camera and holding players need `players.control` as well. The host gets a tick box for each of the two beside the pack, and has to tick both.

## Let the host choose the laps

The line with `settings` gives the host a slider from 1 to 10 that begins at 2. [Let the host choose a number](lua-first-script.md#let-the-host-choose-a-number) explains its parts and where the host finds it.

In the script, `settings.laps` is a number, so you can compare it and calculate with it as it is. A `choice` gives you text instead, as [Tag](lua-mode-tag.md#settings-for-the-host) shows.

## Put a player into a vehicle

```lua
local ok, why = player:drive("go_kart", place)
```

This asks the game for a new go-kart at the place, with the player at the wheel. It works from far away, on foot or from another vehicle. A vehicle that they got from your pack before is removed. If you leave out the place, the vehicle appears where the player is.

The kinds are the vehicles in `ws spawnables`, for example `golf_cart` or `speed_boat`. A boat needs a place on the water.

Friends without mods see the vehicle and can drive it. That has been tried with a joined player, on land, on water and in the air.

**A direction for the place.** A place can have a direction as its fourth number, and the vehicle faces that way. 0 is north and 90 is east. From such a place, `start:right(6)` is 6 metres to the right, `start:forward(8)` is 8 metres ahead, and `start:forward(-8)` is 8 metres behind. The direction stays the same.

**A place for each player.** When several players get the same place, the game puts them beside each other and then in rows behind. It may leave larger gaps than you expect. For a fair start, give each player a place of their own, as `start_place` does below. It counts from `start`, so the whole grid turns when you change the direction there.

## When do they sit in it?

`player:drive` answers at once, but the player isn't in the vehicle yet. `true` means that the game has accepted the order. The map may still have to load at the place, and the vehicle has to arrive.

To hear how it ended, give `drive` a function called `done`, as with `world.spawn`:

```lua
local accepted, why = player:drive("go_kart", place, {
  done = function(player, ok, why)
    if ok then
      player:banner("Hold on tight!")
    else
      print(player.name .. " has no go-kart: " .. why)
    end
  end,
})
if not accepted then print("Refused: " .. why) end
```

`ok` is `true` when they sit at the wheel. If it's `false`, `why` is the reason, for example `blocked` when something stands at the place, or `player left`. The game tries for up to 15 seconds, and loading the map isn't counted in that time.

## What if somebody never gets a seat?

A player can leave, or have their place blocked. A script that waits for everyone to sit would then wait for ever, and one player would stop the game for all.

The race counts answers instead. `waiting` goes up by one for each accepted order, and down by one each time `done` runs, with a good answer or a bad one. At 0 the race can begin. Who has a go-kart takes part, and the others get a banner and watch. If nobody has one, the mode ends.

`done` in `player:drive` is new and hasn't been tried in a game yet.

## Hold them until "Go!"

`player:anchor()` without a place holds a player where they are. In a vehicle it holds the vehicle too. `player:release()` lets them go. Friends without mods are held in the same way.

The script holds each player in `done`, as soon as the game says that they sit. If it waited for all of them first, the first one could already drive off.

## The whole race

The start is on the flat ground in the Village where the [football field](lua-things-and-goals.md#the-whole-game) is. The route goes north, turns at the second flag, and comes back. This is all of `race/server/main.lua`:

```lua
local start = position.new(276, 29.4, 48, 0)
local checkpoints = {
  position.new(280, 27.8, 92),
  position.new(276, 27.6, 144),
  position.new(286, 29.1, 60),
}

-- Four beside each other, 6 metres apart. The next row is 8 metres behind.
local function start_place(number)
  local column = (number - 1) % 4
  local row = math.floor((number - 1) / 4)
  return start:right(column * 6):forward(row * -8)
end

modes.register{ on_start = function()
  if world.map ~= "island" then return false, "this race is for the island" end

  local racers = {}
  local waiting = 0
  local running = false
  local winner

  local function no_kart(player, why)
    print(player.name .. " can't drive: " .. why)
    player:banner("No go-kart this time. You can watch the race")
  end

  -- 1. Everyone gets a go-kart, and is held in it.
  for number, player in ipairs(players.all()) do
    local accepted, why = player:drive("go_kart", start_place(number), {
      done = function(player, ok, why)
        waiting = waiting - 1
        if ok then
          player:anchor()
          racers[player.id] = { player = player, next = 1, laps = 0 }
        else
          no_kart(player, why)
        end
      end,
    })
    if accepted then
      waiting = waiting + 1
    else
      no_kart(player, why)
    end
  end
  players.banner("Get ready! Laps: " .. settings.laps)

  -- 2. Wait until the game has answered for everyone.
  while waiting > 0 do task.wait(0.2) end

  -- 3. The checkpoints, in their order, each with a flag beside it.
  for number, place in ipairs(checkpoints) do
    world.spawn("flag", place:offset(5, 0, 0), { anchored = true, respawn = true })
    areas.circle(place, 10).entered:connect(function(player)
      local racer = racers[player.id]
      if not running or not racer or racer.next ~= number then return end
      if number < #checkpoints then
        racer.next = number + 1
        return
      end
      racer.next = 1
      racer.laps = racer.laps + 1
      if racer.laps >= settings.laps then
        running = false
        winner = player
      else
        player:status("Lap " .. racer.laps + 1 .. " of " .. settings.laps)
      end
    end)
  end

  -- 4. Go!
  task.wait(3)
  running = true
  for _, racer in pairs(racers) do
    racer.player:release()
    racer.player:status("Lap 1 of " .. settings.laps)
  end
  players.banner("Go! North to the second flag, and back")

  while not winner do
    local left = 0
    for _, racer in pairs(racers) do
      if racer.player.is_valid then left = left + 1 end
    end
    if left == 0 then
      players.banner("Nobody is left in the race")
      modes.stop("Nobody is left in the race")
      return
    end
    task.wait(0.5)
  end

  -- 5. Show the winner to everyone.
  players.banner(winner.name .. " wins the race!")
  winner:anchor()
  local at = winner.position
  if at then
    local from = at:forward(8):offset(0, 3, 0)
    for _, player in ipairs(players.all()) do
      player:set_camera("fixed", from, at:offset(0, 1, 0))
    end
  end
  task.wait(8)
  for _, player in ipairs(players.all()) do
    player:set_camera("player")
  end
  modes.stop(winner.name .. " wins the race")
end }
```

Switch **Village race** on under **Mods** in the pause menu, tick both permissions, and load the world again. Start it with `mode race` in the console (F6). You can drive it alone.

`racers` holds an entry for each driver, under the player's `id`: the player, the checkpoint they need next, and their laps. `pairs` goes through a table with keys like these, as `ipairs` does through a list. Who got no go-kart has no entry, so the checkpoints ignore them.

Who joins during the race isn't in `racers`, so they watch until the next one.

## How do checkpoints work?

`racer.next` is the number of the checkpoint that a player has to reach next. Any other one is ignored. So nobody can turn round halfway or drive through the last checkpoint three times. The last one ends a lap, and the count begins again at 1.

A circle has no top and no bottom, so hills and jumps don't matter. An area also notices a vehicle that goes through quickly.

The flags are for the players, because nobody sees an area. The game loads only the parts of the map near the players, and a flag can't arrive in the other parts. With [`respawn = true`](lua-things-and-goals.md#let-the-game-bring-it-back) each flag waits until somebody is near. When everybody has driven away from it, the game can take it out, and it comes back the same way.

The race doesn't check whether somebody is still in their go-kart. A player who gets out can go on by foot. If you don't want that, add `or not player.is_seated` to the line with `racer.next ~= number`.

## Keep the lap on the screen

A banner is gone after a few seconds. `player:status(text)` keeps a line of text at the top of one player's screen until you change it, and `players.status(text)` does that for everyone. `player:status(nil)` takes the line away. The end of the mode does that too.

The line stays only for players who have ModdingToolkit, such as the host. Friends without mods get a banner each time the text changes. So use it for something that changes now and then, like a lap or a score, and not for a clock that counts every second. This comes from the code and hasn't been tried in a game yet.

## Move the camera, and give it back

| Call | What the player sees |
|---|---|
| `player:set_camera("fixed", from, at)` | The camera stands at `from` and looks at `at` |
| `player:set_camera("player", other)` | The camera follows another player |
| `player:set_camera("player")` | Their own camera again |

Each call is for one player. To show something to everyone, go through `players.all()`. Friends without mods get the picture too, which has been tried with a joined player.

`at:forward(8)` is 8 metres in front of the winner, in the direction they face. Together with `:offset(0, 3, 0)` the camera stands 3 metres higher and looks back at them.

- `from` and `at` have to be at least 0.1 metres apart.
- A pack can use at most 5 different fixed places in a second. More are refused with `too fast`. The same place for all players counts once.
- When the mode ends, everyone has their own camera again, also when your script never gave it back.
- A player can still walk or drive while the camera is elsewhere. Hold them with `player:anchor()` if they shouldn't.

## What happens to the vehicles?

A pack can have 32 vehicles at once. When the mode ends, empty ones are removed. A player who still sits in one keeps it until they get out.

## Try three changes

- Race with `golf_cart` instead of `go_kart`.
- Let the players without a go-kart watch a driver. After "Go!", go through `players.all()`, and call `player:set_camera("player", driver)` for everyone who isn't in `racers`. For `driver`, take the `player` of any entry in `racers`.
- Add a checkpoint. Drive there, type `pos` in the console, and put the place into the list at the right position. The rest of the script stays the same.

## What went wrong

| What you see | What it means |
|---|---|
| `not allowed` | One of the two permissions is missing in `wobblyscript.json`, or the host hasn't allowed it |
| `"flag" can't be driven` and more text | The kind isn't a vehicle |
| `true`, but the player isn't in the vehicle | Look at `why` in `done`, or in the log. `blocked` means that something stands at the place, `failed` that the time was over |
| Players are far from their place | Several players got the same place, or it was partly blocked |
| `the mode is "fixed" or "player"` | The first word in `set_camera` is something else |
| `"fixed" needs from and at` | One of the two places is missing |
| `this position has no direction; use :facing(degrees) first` | `forward` and `right` need a direction. A place from `position.new` with three numbers has none |
| Somebody gets no go-kart | The reason is in the log. Choose flat, open ground for the start |

Next: [A game that remembers its players](lua-saving.md)
