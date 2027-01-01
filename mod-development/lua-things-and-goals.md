---
title: A ball, two goals and a score
---

# A ball, two goals and a score

On this page you build a small football game. The script puts a ball into the world, watches two goals, counts on number boards and brings the ball back after each goal. The first team with 3 goals wins.

You need a mode and one permission. If `modes.register` or `areas.box` is new to you, read [Your first Lua script](lua-first-script.md) and [Places and areas](lua-places.md) first.

**What friends without mods see:** the ball, the flags, the boards, the colours and the banners. The script runs on the host's PC, and they need nothing installed to play.

<figure class="cwan-preview"><img src="previews/l01-football-field.jpg" alt="A snowy yard with a red and a blue player in front. Behind them a beach ball lies between two goals marked with flags, and two number boards both show 0." width="960" height="490" loading="lazy"><figcaption>The field from the south: a goal at each side, the ball in the middle, and the boards at the far edge.</figcaption></figure>

## Put a ball into the world

`world.spawn` puts a thing into the world while the game runs. The host has to allow it, so the pack asks for the permission `world.spawn`.

Make a new folder `football` in `CWAN/scripts`, beside `hello`, with a folder `server` in it. This is `football/wobblyscript.json`:

```json
{
  "id": "football",
  "name": "Small football",
  "version": "0.1.0",
  "wobblyscript": "1.2",
  "permissions": [ "world.spawn" ],
  "modes": [ { "id": "football", "name": "Small football" } ]
}
```

Load the world, and switch **Small football** on under **Mods** in the pause menu. Beside it is a tick box: **Allow Small football: spawn props and vehicles (some, like potions, affect players)**. Tick it too. The PC remembers the answer. Without the tick, `world.spawn` gives `nil` and `not allowed`.

This script puts a beach ball 3 metres from the first player, when the world loads. Save it as `football/server/main.lua`, and load the world again:

```lua
task.wait(5)
local player = players.all()[1]
if player and player.position then
  local ball, why = world.spawn("beach_ball", player.position:offset(3, 1, 0), {
    done = function(object, ok, reason)
      if ok then
        print("The ball is there")
      else
        print("No ball: " .. reason)
      end
    end,
  })
  if not ball then print("Refused: " .. why) end
end
```

`players.all()[1]` is the first player in the list. What stands after `else` runs when the answer to the `if` above it is no. The log also says that no `modes.register` is for the mode in `wobblyscript.json`. That's right for now, because the mode comes with the whole game below.

`world.spawn` takes three things in its brackets. The first is the **kind** of thing. Type `ws spawnables` in the console (F6) for the names in your version of the game, or `ws spawnables ball` for the ones with "ball" in them. A vehicle is spawned the same way, and [Vehicle names for Lua scripts](lua-vehicle-names.md) lists their names. The second is the place, and the third is a table with options:

| Option | What it does |
|---|---|
| `anchored = true` | The thing stays where it is, and nobody can push it. Good for flags. Vehicles can't be anchored |
| `respawn = true` | The thing comes back to its place when the game takes it away. If it can't appear yet, it waits |
| `done = function(object, ok, why)` | Runs when the thing has arrived, or when it couldn't |

## Why does the ball arrive later?

The script gets an object from `world.spawn` at once, but the game needs a moment to put the thing down. Until then `ball.is_valid` is `false` and `ball.position` is `nil`.

There are two ways to go on. Put what depends on the ball into `done`, or ask `if ball.is_valid then` each time you use it. The football game does the second, because it looks at the ball once a second anyway.

There are also two kinds of "no". If the call itself is refused, there is no object: you get `nil` and the reason. If the game tries and fails, `done` runs with `ok` set to `false`. The most common reason there is `blocked`: a player or a vehicle is in the way.

**Somebody has to be near.** The game loads only the parts of the map that have players near them. A thing can't arrive in the other parts.

## Let the game bring it back

With `respawn = true` your script doesn't have to look after a thing:

- When somebody stands at the place, or that part of the map isn't loaded, the thing waits and tries again every second. If something has been in the way for 10 seconds, the log says so once, and from then on it tries every 10 seconds.
- When the game takes it away, for example in deep water or because everybody went far away, it comes back to the place where you spawned it.
- It stays the same object, so the name `ball` in your script goes on working. While it's away, `ball.is_valid` is `false`.

`done` then runs once, when the thing arrives for the first time. The call itself can still be refused, for example without the host's permission, so look at the second value, `why`. The football game uses `respawn` for the ball, the flags and the boards.

In our test, a ball and a board that were taken away came back after about a second, the board with the same number.

## Put the ball back

`ball:teleport(place)` moves the ball. `ball.position` tells you where it is, and you can't set it.

A teleport can be refused too. It answers `false` and a reason, for example when a player stands at the place or somebody has the ball in their hands. A script that asks only once would then leave the ball where it is. The football game keeps a note, `kickoff`, and tries again each second until the ball has moved.

Friends without mods see the ball at its new place.

## Notice the ball in a goal

An area reports things as well as players. A goal is a box, and `object_entered` runs when something comes into it:

```lua
    local goal = areas.box(middle:offset(team.side * 11, -BALL / 2, 0), 2, 3 * BALL, 6)
    goal.object_entered:connect(function(object, by)
      if object ~= ball or kickoff then return end
      kickoff = true
    end)
```

These are the first lines of what happens at a goal, and [the whole game](#the-whole-game) has the rest. The box is 2 metres wide (along `x`) and 6 deep (along `z`). Nobody sees an area, so the script puts a flag at each side of a goal.

**How high does the box have to be?** An area looks at one point of a thing: its centre. The beach ball is about 1.7 metres across, so when it lies on the ground, its centre is 0.85 metres up. A box that ends below that point never finds the ball, even when half of the ball is in it.

So the script takes the height from the ball. `BALL` is the ball's size, 1.7. The box starts half a ball below the ground, in case the ground dips a little, and is three balls high. A lying ball is well inside, and so is one that somebody holds up in front of them. That one doesn't count yet: a thing in somebody's hands counts once they let go of it.

`object_entered` tells you only about things that **your own pack** spawned. A ball that somebody brought from elsewhere doesn't count, and vehicles don't either. `goal.object_left:connect(...)` is the opposite, and its function gets only the object.

Some cases that are good to know:

| What happens | What the area reports |
|---|---|
| The ball rolls or flies in | `object_entered` |
| It flies through so fast that it's in front of the area at one check and behind it at the next | `object_entered`, then `object_left` |
| A script teleports the ball into the goal | `object_entered` |
| A script teleports it from one side to the other | Nothing |
| A player carries the ball in | Nothing yet. `object_entered` runs once they let go of it inside |
| A player carries the ball in and out again without letting go | Nothing |
| The ball lies inside, and somebody picks it up and carries it out | `object_left`, at the moment it leaves the area |
| The ball is removed while it's inside | No `object_left`. `ball.gone` runs instead |
| The ball has `respawn = true` and disappears while it's inside | Nothing. If it comes back inside the area, `object_entered` runs again |
| The ball was inside before you connected the function | Nothing, until it goes out and comes in again |

We tried a rolling ball, a fast one, a teleported one and a carried one in the game. The one who carried it had joined from another PC without mods: the goal counted when they let go, and not before. The other rows come from the code.

## Who scored?

The function gets a second value, `by`: the player who held the thing within the last 10 seconds. It's `nil` when nobody did, and that happens often. A ball that is pushed with the body or bumped by a car was never held, so the game can't say who moved it.

That's why the script never uses `by` without asking first:

```lua
      if by then text = text .. " Last held by " .. by.name end
```

It also decides the point by the goal, and not by the player. The ball in Blue's goal is a point for Red, whoever brought it there. Own goals are right without an extra rule.

## Show the score on a board

The game has boards with a number on them. You spawn one like a ball, and set its number with `=`:

```lua
board.number = 3
```

**Which way does it face?** A board shows its number on one side only. Without a direction that side faces north. In the football game the boards stand at the north edge of the field, so the players would see only their backs. `place:facing(180)` is the same place with a direction, and 180 is south:

```lua
spawn_fixed("number_board_red", middle:offset(-6, 0, 13):facing(180))
```

0 is north, 90 is east and 270 is west. `spawn_fixed` is a function of the whole game below.

There are four: `number_board_red`, `number_board_blue`, `number_board_green` and `number_board_yellow`. The number has to be whole. A board shows numbers from -128 to 127, and stays at the end of that range when the script sets more. You can set the number before the board has arrived. It appears as soon as the board is there, and a board with `respawn = true` keeps its number when it comes back.

<figure class="cwan-preview"><img src="previews/l02-number-boards.jpg" alt="Two number boards side by side in front of a building. The red one shows 1 and the blue one shows 0." width="960" height="540" loading="lazy"><figcaption>Red leads by 1 to 0.</figcaption></figure>

Friends without mods see the board and its number. A board is a thing like the others and needs the same permission.

## The whole game

The field lies in the yard behind the Village's train station, about 250 metres north of the street from [Places and areas](lua-places.md). The script takes the players there. The field is 30 metres long, from west to east, and 22 metres wide.

For a field of your own, change line 1. Choose level ground: on a street that drops only 1 metre in 20, the ball rolled 10 metres away in 7 seconds. To check a place, type `pos` in the middle and at each corner. The second number is the height, and it should be nearly the same everywhere. Look for fences and hedges too, above all in the goals.

```lua
local middle = position.new(236, 21.24, 237)
local BALL = 1.7    -- how many metres the ball is across
local GOALS_TO_WIN = 3

local function spawn_fixed(kind, place)
  local object, why = world.spawn(kind, place, { anchored = true, respawn = true })
  if not object then print("no " .. kind .. ": " .. why) end
  return object
end

modes.register{ on_start = function()
  if world.map ~= "island" then return false, "this game is for the island" end

  -- The ball's centre, a little higher than when it lies on the ground.
  local ball_start = middle:offset(0, BALL / 2 + 0.1, 0)
  local ball, why = world.spawn("beach_ball", ball_start, { respawn = true })
  if not ball then return false, "no ball: " .. why end

  local field = areas.box(middle:offset(0, -4, 0), 30, 20, 22)
  local teams = {
    { name = "Red", color = color.red, side = -1, points = 0, board_kind = "number_board_red" },
    { name = "Blue", color = color.blue, side = 1, points = 0, board_kind = "number_board_blue" },
  }
  local kickoff = false
  local joined = 0

  -- Every second player is blue.
  players.joined:connect(function(player)
    joined = joined + 1
    local team = teams[1]
    if joined % 2 == 0 then team = teams[2] end
    player:hide_outfit()
    player:tint(team.color)
    player:teleport(middle:offset(team.side * 6, 1, (joined % 5) * 2 - 4))
    player:banner("You are " .. team.name .. ". Keep the ball out of the goal behind you")
  end)

  for number, team in ipairs(teams) do
    spawn_fixed("flag", middle:offset(team.side * 10, 0, -3))
    spawn_fixed("flag", middle:offset(team.side * 10, 0, 3))
    team.board = spawn_fixed(team.board_kind, middle:offset(team.side * 6, 0, 13):facing(180))

    local goal = areas.box(middle:offset(team.side * 11, -BALL / 2, 0), 2, 3 * BALL, 6)
    goal.object_entered:connect(function(object, by)
      if object ~= ball or kickoff then return end
      kickoff = true
      local scorers = teams[3 - number]
      scorers.points = scorers.points + 1
      if scorers.board then scorers.board.number = scorers.points end
      local text = "Goal for " .. scorers.name .. "! " .. teams[1].points .. " : " .. teams[2].points
      if by then text = text .. " Last held by " .. by.name end
      players.banner(text)
    end)
  end

  while teams[1].points < GOALS_TO_WIN and teams[2].points < GOALS_TO_WIN do
    if ball.is_valid and (kickoff or not field:contains(ball)) then
      kickoff = not ball:teleport(ball_start)
    end
    task.wait(1)
  end

  local winner = teams[1]
  if teams[2].points > teams[1].points then winner = teams[2] end
  players.banner(winner.name .. " wins!")
  modes.stop(winner.name .. " wins")
end }
```

Load the world again and start it with `mode football` in the console (F6). Two players are enough for a match. Alone you are Red, and you can push the ball into both goals to see the counting.

**What we tried on this field:** two PCs, the second one without mods. The ball lay still in the middle, its player carried it into the goal for a point, and the match ended at the third goal. Our test program put the ball in for the other two. Pushing the ball in was tried only on an earlier field, where it counted.

## How do the parts work together?

**Notes in the script.** What stands after `--` is a note for whoever reads the script. The game skips it. A name in capitals, such as `GOALS_TO_WIN`, is a habit of many scripts for a value that never changes while the game runs.

**The height of the ball.** The place of a ball is its centre, and not the point where it touches the ground. `ball_start` is half a ball above the ground and 10 centimetres more, so the ball isn't put into the ground and hardly drops.

**Teams.** `teams` is a list with two tables. `side` is -1 for the west and 1 for the east, so one line can place things for both teams. `teams[3 - number]` is the other team: 3 - 1 is 2, and 3 - 2 is 1.

**Who plays where.** `joined` counts the players. `joined % 2` is what is left over when you divide by 2, so it's 0 for every second player. In the line with `player:teleport`, `(joined % 5) * 2 - 4` gives a number from -4 to 4, so that the players of a team arrive beside each other and not on one spot.

**Refusing a map.** The numbers in line 1 belong to the island. On another map the first line of `on_start` refuses to start, and the host reads the reason. The same happens when the ball is refused, for example because the host hasn't allowed `world.spawn`. [Places and areas](lua-places.md#which-map-is-the-script-on) says more about this.

**Which thing is it?** The flags and boards come from this pack too. `~=` means "is not": when the object isn't the ball, `return` ends the function, and nobody scores.

**One goal at a time.** After a goal, `kickoff` is `true` until the ball is back. In that time the ball can roll out of the goal and in again, and it isn't counted a second time. `ball:teleport` answers `true` when it has worked, and `not` turns that into `false`. So `kickoff` stays `true` until the ball has really moved.

**A ball that is lost.** When the ball disappears, `respawn = true` brings it back to the middle. When it only rolls off the field, the last loop notices that and teleports it. The loop asks `ball.is_valid` first, because a ball that is away can't be moved.

## When a thing is gone

`ball:remove()` takes a thing out of the world. `gone` runs for each way a thing can go, and gives you the reason as a word:

| Word | What happened |
|---|---|
| `removed` | Your script removed it |
| `stopped` | The mode or the pack that spawned it ended |
| `lost` | The game took it away. With `respawn = true` it comes back, and `gone` doesn't run for this |
| `replaced` | It was a vehicle, and `player:drive` gave its driver another one |

You don't have to tidy up. Everything a mode spawned is removed when the mode ends, whether your script or the host ended it.

## How many things can I spawn?

A pack can have 150 things in the world at once, and all packs together 300. It can spawn 32 at once, and after that 10 a second. Over the limit, `world.spawn` gives `nil` and `too many at once`, or `nil` and `too soon`.

## Try three changes

- Play to 5 goals: change `GOALS_TO_WIN`.
- Use another ball. `football_large` is about 3.9 metres across and heavy. Change the kind in `world.spawn`, and `BALL` to 3.9. The goals and the start height follow from that number.
- Play for two minutes and not to 3 goals: write `local finish = time.now() + 120` above the last `while`, and make that line `while time.now() < finish do`. `time.now()` is a clock that counts seconds. Then decide what happens when both have the same score.

## What went wrong

| What you see | What it means |
|---|---|
| `not allowed` | The line with `permissions` is missing in `wobblyscript.json`, or the host hasn't allowed it |
| `no kind 'beachball'` and more text | The name of the kind is wrong. `ws spawnables ball` lists the right ones |
| The ball doesn't appear | Somebody stands in the middle, or nobody is near the field. Step aside and wait up to 10 seconds. In the log, `something is in its place` means the first of the two |
| The ball goes through a goal and nothing happens | The ball's centre is above or below the box, `BALL` doesn't fit the ball, or the ball isn't one that your script spawned |
| A friend sees the same thing twice | This is a known limit. It can happen when everybody has left the place, somebody comes back within a few seconds, and the script spawns something there at once. Waiting a few seconds before `world.spawn` makes it less likely. The second copy is gone when that friend leaves the game and joins again |
| The ball rolls away from the middle | The ground isn't level. Check the heights with `pos` |
| A board shows no number from the field | You see its back. Turn it with `:facing(...)` |
| `attempt to index a nil value (reading 'name')` | `by` was `nil`. Ask `if by then` first |
| `board.number: a whole number, got 2.5` and more text | Use `math.floor` on the number first |
| `beach_ball has no number` and more text | Only the four number boards have a `number` |

Next: [Vehicles and the camera: a race](lua-vehicles-and-camera.md)
