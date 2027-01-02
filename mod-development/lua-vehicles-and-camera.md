---
title: "Vehicles and the camera: a race"
---

# Vehicles and the camera: a race

On this page you build a race. Each player gets a go-kart at a start place of their own, nobody can drive before "Go!", and the host chooses the number of laps. At the end the camera shows everyone the winner.

You need to know [areas](lua-places.md#areas) and how [holding players](lua-places.md#hold-players-at-the-start) works. For the flags, read [A ball, two goals and a score](lua-things-and-goals.md) first.

**What vanilla players see** (players without any mods): they sit in their go-kart, are held and let go, and see the banners, the flags and the winner in the camera like everybody else. They need nothing installed.

<figure class="cwan-preview"><img src="previews/l03-race-start.jpg" alt="Three red go-karts side by side on a village street, each with a player at the wheel." width="960" height="540" loading="lazy"><figcaption>Each go-kart stands 6 metres from the next one.</figcaption></figure>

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

The kinds are the vehicles in `ws spawnables`, for example `golf_cart` or `speed_boat`. [Vehicle names for Lua scripts](lua-vehicle-names.md) lists them all. A boat needs a place on the water.

Vanilla players see the vehicle and can drive it. That has been tried with a joined player, on land, on water and in the air.

**Change without stopping.** From WobblyScript 1.3.0, `player:drive(kind, place, { keep_speed = true })` swaps the vehicle of a player who is driving one from your pack, at the speed they had. [The call's page](reference/wobblyscript/lua.md#player:drive) says when it can't.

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

## Hold them until "Go!"

`player:anchor()` without a place holds a player where they are. In a vehicle it holds the vehicle too. `player:release()` lets them go. Vanilla players are held in the same way.

The script holds each player in `done`, as soon as the game says that they sit. If it waited for all of them first, the first one could already drive off.

## The whole race

The start is on a street in the Village, north of the one from [Places and areas](lua-places.md). The route goes north, turns at the second flag, and comes back. This is all of `race/server/main.lua`:

```lua
local start = position.new(276, 29.4, 48, 0)
local checkpoints = {
  position.new(280, 26.85, 92),
  position.new(276, 27.43, 144),
  position.new(286, 28.76, 60),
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
  players.banner("Go! North to the second flag, and back")
  for _, racer in pairs(racers) do
    racer.player:release()
    racer.player:status("Lap 1 of " .. settings.laps)
  end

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

**What we tried:** three players on two PCs, the second PC vanilla. All of them sat in their go-karts about a second after the start and were held there, and both PCs showed the winner at the end. We haven't checked yet when "Go!" appears on the second PC. A test program put the go-karts at the checkpoints. Nobody has driven the whole way in a real race yet.

`racers` holds an entry for each driver, under the player's `id`: the player, the checkpoint they need next, and their laps. `pairs` goes through a table with keys like these, as `ipairs` does through a list. Who got no go-kart has no entry, so the checkpoints ignore them.

Who joins during the race isn't in `racers`, so they watch until the next one.

## How do checkpoints work?

`racer.next` is the number of the checkpoint that a player has to reach next. Any other one is ignored. So nobody can turn round halfway or drive through the last checkpoint three times. The last one ends a lap, and the count begins again at 1.

A circle has no top and no bottom, so hills and jumps don't matter. An area also notices a vehicle that goes through quickly.

The flags are for the players, because nobody sees an area. Each one stands 5 metres east of its checkpoint. The height in `checkpoints`, the second number, is that of the ground under the flag. For the checkpoint itself it makes no difference. The game loads only the parts of the map near the players, and a flag can't arrive in the other parts. With [`respawn = true`](lua-things-and-goals.md#let-the-game-bring-it-back) each flag waits until somebody is near. When everybody has driven away from it, the game can take it out, and it comes back the same way.

From WobblyScript 1.3.0, [`world.light_column`](reference/wobblyscript/lua.md#world.light_column) can show the next checkpoint with one of the game's columns of light, and `column:ding(player)` plays the game's checkpoint sound.

The race doesn't check whether somebody is still in their go-kart. A player who gets out can go on by foot. If you don't want that, add `or not player.is_seated` to the line with `racer.next ~= number`.

## Keep the lap on the screen

A banner is gone after a few seconds. `player:status(text)` keeps a line of text at the top of one player's screen until you change it, and `players.status(text)` does that for everyone. `player:status(nil)` takes the line away. The end of the mode does that too.

The line stays only for players who have ModdingToolkit, such as the host. Vanilla players get a banner each time the text changes. When two of them share a PC in split screen, a text for everyone comes as one banner. So use it for something that changes now and then, like a lap or a score. For a clock, don't set the text every second: from WobblyScript 1.3.0, the option `ends_at` or `started_at` makes the line count by itself.

## Move the camera, and give it back

| Call | What the player sees |
|---|---|
| `player:set_camera("fixed", from, at)` | The camera stands at `from` and looks at `at` |
| `player:set_camera("player", other)` | The camera follows another player |
| `player:set_camera("player")` | Their own camera again |

Each call is for one player. To show something to everyone, go through `players.all()`. Vanilla players get the picture too, which has been tried with a joined player.

`at:forward(8)` is 8 metres in front of the winner, in the direction they face. Together with `:offset(0, 3, 0)` the camera stands 3 metres higher and looks back at them.

<figure class="cwan-preview"><img src="previews/l04-race-winner.jpg" alt="A player in a go-kart seen from the front, a flag at the side of the street and two empty go-karts behind." width="960" height="540" loading="lazy"><figcaption>What everyone sees at the end: the camera stands in front of the winner.</figcaption></figure>

- `from` and `at` have to be at least 0.1 metres apart.
- A pack can use at most 5 different fixed places in a second. More are refused with `too fast`. The same place for all players counts once.
- When the mode ends, everyone has their own camera again, also when your script never gave it back.
- A player can still walk or drive while the camera is elsewhere. Hold them with `player:anchor()` if they shouldn't.

## What happens to the vehicles?

A pack can have 32 vehicles at once. When the mode ends, empty ones are removed. A player who still sits in one keeps it until they get out.

## One game after the other

`modes.stop` ends the race, and then the host has to start the next game. A small pack of its own can do that. This one goes back and forth between the race and the [football game](lua-things-and-goals.md).

Make a new folder `evening` in `CWAN/scripts`, with a folder `server` in it. This is `evening/wobblyscript.json`. It has no mode, because the script runs beside the games:

```json
{
  "id": "evening",
  "name": "Game evening",
  "version": "0.1.0",
  "wobblyscript": "1.2",
  "permissions": [ "modes.start" ]
}
```

And this is `evening/server/main.lua`:

```lua
local next_game = {
  ["race:race"] = "football:football",
  ["football:football"] = "race:race",
}

modes.ended:connect(function(mode, how)
  local following = next_game[mode.id]
  if how ~= "finished" or not following then return end

  players.banner("The next game begins in 10 seconds")
  task.wait(10)
  for _, other in ipairs(modes.all()) do
    if other.is_running then return end
  end
  local ok, why = modes.start(following)
  if not ok then print("No next game: " .. why) end
end)
```

Switch on all three packs under **Mods** in the pause menu, and tick their permissions. The one for **Game evening** says "start and end game modes, also those of other packs". Load the world again, and start the first game with `mode race`.

- `modes.ended` runs when a mode of any pack is over. `mode.id` is the `id` of the pack and the one of the mode, with a colon between them. Because of the colon, the names in the table stand in square brackets and quotes.
- `how` is `"finished"` when the game ended itself with `modes.stop`. When the host ends it with `mode none`, it's `"stopped"`, and the script leaves it at that.
- `modes.all()` is the list of all modes. The script looks through it for one that is running, in case the host has started a game in those 10 seconds.
- `modes.start` starts a mode, and would end one that is running. It answers `false` and a reason when it can't.

Vanilla players see the banner, and then the next game. Starting a mode from a script has been tried in the game, with a joined vanilla player.

## Try three changes

- Race with `golf_cart` instead of `go_kart`.
- Let the players without a go-kart watch a driver. After "Go!", go through `players.all()`, and call `player:set_camera("player", driver)` for everyone who isn't in `racers`. For `driver`, take the `player` of any entry in `racers`.
- Add a checkpoint. Drive there, type `pos` in the console, and put the place into the list at the right position. For the height, go to where the flag will stand, 5 metres east, and type `pos` again. The rest of the script stays the same.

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
