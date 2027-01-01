---
title: Players and teams in Lua
---

# Players and teams in Lua

You want two teams, red and blue, and a score. This page makes a game where a team gets a point each time somebody of the other team dies. The first team with 5 points wins.

It needs a mode. In `wobblyscript.json`, put this line in place of the one with `modes`: `"modes": [ { "id": "teams", "name": "Red and blue" } ]`. If another line follows it, it needs a comma at its end. If that file is new to you, read [Your first Lua script](lua-first-script.md) first.

## The whole game

```lua
local red, blue

local function new_team(name, paint)
  return { name = name, color = paint, players = {}, points = 0 }
end

local function team_of(player)
  for _, member in ipairs(red.players) do
    if member == player then return red, blue end
  end
  return blue, red
end

modes.register{ on_start = function()
  red, blue = new_team("Red", color.red), new_team("Blue", color.blue)

  players.joined:connect(function(player)
    local team = blue
    if #red.players <= #blue.players then team = red end
    table.insert(team.players, player)
    player:hide_outfit()
    player:tint(team.color)
    player:banner("You are in team " .. team.name)
  end)

  players.left:connect(function(player)
    local team = team_of(player)
    for number, member in ipairs(team.players) do
      if member == player then
        table.remove(team.players, number)
        break
      end
    end
  end)

  players.died:connect(function(player)
    local team, other = team_of(player)
    other.points = other.points + 1
    players.banner("Red " .. red.points .. " : " .. blue.points .. " Blue")
  end)

  while red.points < 5 and blue.points < 5 do
    task.wait(1)
  end
  local winner = blue
  if red.points > blue.points then winner = red end
  players.banner(winner.name .. " wins!")
  modes.stop(winner.name .. " wins")
end }
```

<!-- picture: lua12-players-teams | still | Four characters without outfits, two red and two blue, with the banner "Red 2 : 1 Blue". If only two players are at hand: one of each. -->

`new_team` and `team_of` are functions with a name. What stands between `function` and `end` doesn't run where it's written. It runs each time the script uses the name, and `return` says what comes back from it. [Two teams](#two-teams) goes through both.

Load the world again and start the game with `mode teams` in the console (F6). Alone you can try it too: you are the whole red team, and each time you die, Blue gets a point.

## One player

A **player** in a script stands for one person in the game. You read things about them with a `.`, and no brackets:

| Name | What it is |
|---|---|
| `player.name` | Their name. Two players can have the same one |
| `player.id` | Different for each player. Use it as the key in your own tables |
| `player.position` | Where they are: the point between their feet. [Places and areas](lua-places.md) is about this |
| `player.body_position` | The middle of their body. [Feet and body](lua-places.md#feet-and-body) shows when to use which |
| `player.is_host` | Whether they are the host |
| `player.is_on_host_pc` | Whether they play on the host's PC. That is the host, and in split screen also the second player. For friends who joined from their own PC it is `false` |
| `player.is_dead`, `player.is_knocked_out` | Whether they are dead or knocked out |
| `player.is_seated`, `player.is_in_water` | Whether they sit in something, or are in water |
| `player.is_valid` | Whether they are still in the game |

All of this works for friends without mods too, because the host's PC does the reading.

You make things happen with a `:`, as in `player:banner("Hi")`. `player:anchor()` holds somebody in place, and [Hold players at the start](lua-places.md#hold-players-at-the-start) shows how.

**Sometimes the game can't say.** Then the answer is `nil`, which means "nothing there". `if player.is_dead then` treats `nil` like no. To ask for a clear no, write `if player.is_dead == false then`.

**When somebody leaves and joins again,** they come back as a new player with a new `id`. If your script kept the old `player`, that one no longer stands for anybody in the game: its `is_valid` is false, and most of what you read from it is `nil`. You can still read the `name` and the `id`. What you tell them to do, such as `player:banner(...)`, does nothing and answers `false, "player left"`. `player.data` goes on working. It holds what your pack remembers about a person for the next time, and [A game that remembers its players](lua-saving.md) shows how to use it.

## All players

`players.all()` gives a list of everyone who is there at that moment. Somebody who is still loading isn't in it yet. `#` in front of a list is how many there are:

```lua
local alive = 0
for _, player in ipairs(players.all()) do
  if player.is_dead == false then
    alive = alive + 1
  end
end
print(alive .. " of " .. #players.all() .. " players are alive")
```

Ask for the list again when you need it. A list that you kept doesn't change when somebody joins or leaves.

## Colours and outfits

```lua
player:hide_outfit()
player:tint(team.color)
```

`tint` colours a player's body. Clothes keep their own colours and can cover most of it, so the script takes the outfit off first. The player's saved outfit isn't changed.

The colours with a name are `red`, `orange`, `yellow`, `green`, `cyan`, `blue`, `purple`, `pink`, `brown`, `white`, `gray` and `black`, written as `color.red`. Others you mix from red, green and blue, each from 0 to 1: `color.rgb(0.5, 1, 0)` is a yellowish green.

To undo it during the game, write `player:tint(nil)` and `player:show_outfit()`. A value goes back with `nil`. A switch has an opposite: `hide_outfit` and `show_outfit`. The end of a mode undoes both, so the script above has no line for it.

## Two teams

WobblyScript has no teams of its own, because every game needs them a little different. In Lua a team is a table that you make:

```lua
local function new_team(name, paint)
  return { name = name, color = paint, players = {}, points = 0 }
end
```

`new_team("Red", color.red)` gives you a table with a name, a colour, an empty list of players and no points.

The handler of `players.joined` puts each player into the smaller team. `#red.players` is how many are in the red one, and `table.insert` adds the player at the end of a list. `players.joined` runs for everyone who is there, and then for each player who joins, so a friend who comes later gets a team as well, as soon as they have appeared in the world.

`team_of` looks for a player in the red list. `member == player` asks whether the two are the same. (`==` compares, and a single `=` gives a name its value.) If they aren't in the list, they must be blue. It gives back two things, the player's team and the other one, and `local team, other = team_of(player)` takes both.

The handler of `players.left` takes somebody who left out of their team. `table.remove` takes out the entry with that number, and `break` ends the `for`, because the player is found. Without this handler the team would still count them, and the next player could go to the wrong side.

The `while` loop goes round as long as both teams have fewer than 5 points. It looks once a second. After it, the script shows who won and ends the mode. Banners are shown one after the other, about 4 seconds each, so "wins!" can come a few seconds after the last score. It appears although the mode has ended by then. At most three banners can wait. When many players die within a few seconds, the oldest waiting score is left out to make room for the newest. So "wins!" is shown, at most about 12 seconds later.

Both teams are made inside `on_start`, so each round starts at 0 : 0. The line `local red, blue` at the top only makes the names, so that all functions can use them.

## What friends without mods see

| Call | What they see |
|---|---|
| `player:tint(...)` | The colour, on everybody and on themselves |
| `player:hide_outfit()`, `player:show_outfit()` | The clothes coming off and going back on |
| `players.banner(...)` | The banner |
| `player:banner(...)` | The banner, if it's meant for them |
| `players.status(...)`, `player:status(...)` | A banner each time the text changes. Only players with ModdingToolkit have the [line that stays](lua-vehicles-and-camera.md#keep-the-lap-on-the-screen) |

They're in a team and score like everybody else. They have no console, so don't make your game wait for a typed command.

## Try three changes

- Play to 3 points. The number 5 stands in one line, two times.
- Give the loser of a point three seconds of yellow: `player:tint(color.yellow)`, `task.wait(3)`, then the team's colour again.
- Tell each team apart in the banner: `player:banner` for the one who died, `players.banner` for the score.

## What went wrong

| What you see | What it means |
|---|---|
| `color has no member 'rde', did you mean 'red'?` | A typing mistake in a colour |
| `use player:tint(color.rgb(0, 1, 0))` | The older way, with three numbers in `tint`. The text shows the new one |
| `player has no member 'bannr'` | A typing mistake after `player.` or `player:` |
| `attempt to index a nil value (reading 'players')` | The script used `red` or `blue` before `on_start` had filled them |
| `false` and `player left` | The player left while your script waited. Often you can ignore it. If it matters, ask `if player.is_valid then` after a wait |
| A player isn't coloured | Their outfit covers it. Take it off with `player:hide_outfit()` |

Next: [Places and areas in Lua](lua-places.md). A longer game that also changes players' colours is in [A whole game: Tag](lua-mode-tag.md).
