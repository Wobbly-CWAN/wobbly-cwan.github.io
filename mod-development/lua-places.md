---
title: Places and areas in Lua
---

# Places and areas in Lua

You want to hide a treasure somewhere on the island and tell each player how far away they are. For that a script needs to know where things are, how far apart they are, and who is inside an area.

The game below needs a mode. In `wobblyscript.json`, put this line in place of the one with `modes`: `"modes": [ { "id": "treasure", "name": "Treasure hunt" } ]`. If another line follows it, it needs a comma at its end.

## Find the numbers of a place

[!INCLUDE [](includes/places-island.md)]

To find the numbers of a place, go there and type `pos` in the console (F6). Or press F3: the debug screen shows your position, and F3 held with C copies it. You get a line like `tp 300.0 32.0 -11.0`. The three numbers are `x`, `y` and `z`.

<!-- preview: g08-debug-screen.jpg -->

<!-- picture: lua12-places-pos | still | The console after typing pos, with the line "tp 300.0 32.0 -11.0" (any place) readable, the player's character standing at the street where a new game starts. -->

### Space has its own zero

[!INCLUDE [](includes/places-space.md)]

### Which map is the script on?

A place you wrote down on the island is wrong in Space, and the other way round. `world.map` tells a script which map it's on:

| `world.map` | The map |
|---|---|
| `"island"` | The island |
| `"space"` | Space |
| `"arcade_lobby"`, `"arcade"` | The arcade's lobby, and a game in the arcade |
| `"other"` | A map that this version of WobblyScript doesn't know |

**One place for each map.** Put the places into a table, with the names of the maps as keys. A map that isn't in the table gives `nil`, and then the mode refuses to start: `not` turns no into yes, so `if not meeting_point then` asks whether the place is missing. The mode for this script is `"modes": [ { "id": "meet", "name": "Meeting point" } ]`:

```lua
local places = {
  island = position.new(300, 32, -11),
  space = position.new(-758, -168, 641),
}

modes.register{ on_start = function()
  local meeting_point = places[world.map]
  if not meeting_point then
    return false, "this game has no place on this map"
  end
  for _, player in ipairs(players.all()) do
    player:teleport(meeting_point)
  end
end }
```

`return false` with a text stops the mode before it begins, and the host reads the text. For a game that works on one map only, the check is one line: `if world.map ~= "island" then return false, "this game is for the island" end`. `~=` means "is not".

Put the check at the top of `on_start`, before the first `task.wait`. After a wait the mode is already running, and `return false` does nothing.

**When the host travels to another map,** every pack stops and starts again there. So `world.map` never changes while your script runs. A mode that was running isn't started again, and the players stay in the game. This has been tried between the island and Space, with a joined player.

Friends without mods are on the same map as the host, so all of this is right for them too.

## The treasure hunt

Choose a place, and put its numbers into line 1:

```lua
local treasure = position.new(300, 32, -11)

modes.register{ on_start = function()
  players.banner("A treasure is hidden on the island!")

  local spot = areas.circle(treasure, 3)
  spot.entered:connect(function(player)
    players.banner(player.name .. " found the treasure")
    modes.stop("The treasure is found")
  end)

  while true do
    task.wait(10)
    for _, player in ipairs(players.all()) do
      if player.position then
        local metres = player:distance_to(treasure)
        player:banner(math.floor(metres) .. " metres to go")
      end
    end
  end
end }
```

Load the world again and start it with `mode treasure` in the console. Every 10 seconds each player sees their own distance. The first one within 3 metres of the place finds it.

`while true do` goes round until the mode ends. The `task.wait(10)` in it gives the game its turn. `areas.circle` makes the place that the script watches, and [Areas](#areas) below explains it.

<!-- picture: lua12-places-treasure | clip, 8 s | A player runs, the banner "48 metres to go", cut, "12 metres to go", cut, "(name) found the treasure". -->

## Positions

`position.new(300, 32, -11)` makes a position out of three numbers. `player.position` gives you the one where a player stands, at their feet. You can read its numbers, for example `player.position.y` for how high someone is.

You can't change a position. You make a new one from it:

```lua
local treasure = position.new(300, 32, -11)
local above = treasure:offset(0, 20, 0)
print(treasure, above)
```

`offset(0, 20, 0)` is the same place 20 metres higher. The numbers are added to `x`, `y` and `z`.

`player:teleport(above)` moves a player there. It takes the same point that `player.position` gives, the feet. So a place you read from one player fits for another.

A position can also hold a direction, called `yaw`, in degrees. `player.position` has one, the way the player faces. `position.new(300, 32, -11)` has none, so a player who is teleported there goes on facing the same way as before. To turn them, give the direction as a fourth number: `position.new(300, 32, -11, 90)`.

**Sometimes a player has no position.** Someone who has died can be without a body until they are back, and then `player.position` is `nil`. That's why the script asks `if player.position then` first.

## Distance

`player:distance_to(treasure)` is the number of metres between the two, in a straight line, height included. It takes a position or another player: `player:distance_to(friend)`.

When one of them has no position, the answer is `math.huge`, a number larger than any other. So "is anyone nearer than 5 metres?" is a plain no for somebody without a position. Only when you show the number, as above, do you have to ask for the position first.

`math.floor` cuts off what comes after the point, so that players read "48 metres" and not "48.2371 metres".

## Areas

An **area** is a part of the world that a script watches. Nobody sees it. There are two shapes:

| Call | Shape |
|---|---|
| `areas.circle(place, 3)` | Round, with `place` in the middle, 3 metres to each side. It has no top and no bottom |
| `areas.circle(place, 3, { height = 5 })` | The same, from the height of `place` to 5 metres above it |
| `areas.box(place, 40, 10, 20)` | A box, 40 metres wide, 10 high and 20 deep. `place` is the middle of its floor |

An area works for all players, also for friends without mods. It tells you who comes and goes, and who is there:

- `area.entered:connect(...)` runs when a player goes in, and `area.left:connect(...)` when one goes out.
- `area:players()` is the list of players inside at this moment.
- `area:contains(player)` answers yes or no for one player.

An area can also notice things, such as a ball in a goal. It looks at the centre of a thing, so the box has to reach up to there. [A ball, two goals and a score](lua-things-and-goals.md) shows how.

An area made in a mode is gone when the mode ends.

The ground isn't flat everywhere. Make a box start a little below the ground and give it some height, so that everyone who stands there is inside. The script [Keep players in a field](#keep-players-in-a-field) does that.

## Feet and body

A script can ask for two points of a player:

- `player.position` is the point between their feet. `player:teleport` and `player:distance_to` use the feet too.
- `player.body_position` is the middle of their body.

<figure class="dia">
<svg viewBox="66 225 324 152" role="img" aria-label="A player standing on the ground. player.position and player:teleport both mean the point between the feet. player.body_position is the middle of the body, and areas look there.">
<path class="l" d="M72 345H384"/>
<rect class="p" x="85" y="312" width="14" height="33"/><rect class="p" x="111" y="312" width="14" height="33"/>
<rect class="p" x="75" y="235" width="60" height="90" rx="30"/>
<circle class="e" cx="95" cy="262" r="4"/><circle class="e" cx="115" cy="262" r="4"/>
<path class="n" d="M105 288L135 273M111 341.9L125 334.5"/><path class="l" d="M135 273L168 256M105 345L111 341.9M125 334.5L168 312"/>
<circle class="e" cx="105" cy="288" r="5"/><circle class="a" cx="105" cy="345" r="5"/>
<text x="174" y="237">Middle of the body</text><text class="m" style="font-size:13px" x="174" y="254">player.body_position</text><text class="s" style="font-size:13.5px" x="174" y="272">Areas look here</text>
<text x="174" y="300">Feet</text><text class="m" style="font-size:13px" x="174" y="317">player.position</text><text class="m" style="font-size:13px" x="174" y="333">player:teleport(...)</text>
<text class="s" style="font-size:13.5px" x="72" y="370">The ground</text>
</svg>
<figcaption>A player's position is the point between their feet. Areas look at the middle of the body.</figcaption>
</figure>

An area counts players by the middle of their body. To ask about the feet, use `area:contains(player.position)`. For somebody who stands right at the edge, the two answers can be different. For the edge of a football field this doesn't matter. For a low platform it does: an area that ends at knee height never finds anyone who stands in it.

Use `body_position` to find out how near two bodies are, for example whether one player touches another: `player.body_position:distance_to(friend.body_position)`. [Tag](lua-mode-tag.md) does it this way. Like `position`, it's `nil` for a player without a body.

Don't teleport a player to a `body_position`. The feet would go where the middle of the body was, so the player would arrive above the ground.

## Keep players in a field

This second script brings back anyone who leaves the field. Put the numbers of your own place into line 1 again. The mode is `"modes": [ { "id": "field", "name": "Stay in the field" } ]`.

```lua
local middle = position.new(300, 32, -11)

modes.register{ on_start = function()
  local field = areas.box(middle:offset(0, -5, 0), 60, 40, 60)

  for _, player in ipairs(players.all()) do
    player:teleport(middle)
  end

  task.wait(3)
  field.left:connect(function(player)
    player:banner("Stay in the field!")
    player:teleport(middle)
  end)
end }
```

The box begins 5 metres below the middle and is 40 metres high. The script waits 3 seconds before it listens to `left`, so that everybody has arrived.

`left` also runs for a player who dies in the area or leaves the game in it. For somebody who left, `teleport` does nothing and answers `false` and a reason. For somebody who is dead, the game refuses the move. After some deaths the new body is there at once, and then they are moved. The script goes on in all these cases.

## Hold players at the start

A race is fair when nobody can run before the "Go!". `player:anchor(place)` moves a player to a place, puts them on their feet and holds them there. `player:release()` lets them go.

Holding players needs the host's permission, so this mode has a line with `permissions` in `wobblyscript.json`:

```json
{
  "id": "hello",
  "name": "Hello",
  "version": "0.3.0",
  "wobblyscript": "1.2",
  "permissions": [ "players.control" ],
  "modes": [ { "id": "start", "name": "Ready, go" } ]
}
```

The host gets a tick box for it beside the pack: **Allow Hello: move, hold and respawn players, put them in vehicles, and change their view**. The PC remembers the answer. In line 1 of the script, use a flat and open place, because the players stand in a row, 2 metres apart.

```lua
local start = position.new(300, 32, -11)

modes.register{ on_start = function()
  for number, player in ipairs(players.all()) do
    player:anchor(start:offset(number * 2, 0, 0))
  end
  players.banner("Get ready!")
  task.wait(5)

  for _, player in ipairs(players.all()) do
    player:release()
  end
  players.banner("Go!")
end }
```

<!-- picture: lua12-places-hold | clip, 8 s | Two characters stand in a row with the banner "Get ready!", then "Go!" and both run off. -->

Friends without mods are moved, held and let go like everybody else.

- `number` counts the players: 1, 2, 3. The script uses it to give each one a spot of their own.
- Without a place, `player:anchor()` holds a player where they stand.
- A held player who dies comes back to the place and is still held.
- When the mode ends, everyone it held is free again, also when the script never got to `release`.

Holding has no time limit of its own. If a mode holds somebody for a minute, the host gets a message about it.

## What went wrong

| What you see | What it means |
|---|---|
| `a position like player.position or position.new(x, y, z)` | The call wants one position and got loose numbers. Write `player:teleport(position.new(300, 32, -11))` |
| `a position can't be changed, use pos:offset(x, y, z) or position.new(x, y, z, yaw)` | `player.position.y = 30` doesn't move anybody. Make a new position and use `player:teleport`. You can leave out `yaw`, the direction |
| `attempt to index a nil value (reading 'offset')` | The player has no position at the moment. Ask `if player.position then` first |
| `areas.circle: radius is 0.5 to 2000, got 0.1` | The size is too small or too large. The text shows the limits |
| `player.anchor needs "players.control" in the manifest's "permissions"` in the log, and nobody is held | The line with `permissions` is missing in `wobblyscript.json`, which the log calls the manifest |
| `player.anchor needs "players.control": the host hasn't allowed "players.control"` in the log, and nobody is held | The tick beside the pack is missing |
| `this game has no place on this map` | Your own text from `return false`. The mode doesn't know a place on this map |
| Nothing happens in the area | The numbers belong to another place, or a box sits too high. Go there and type `pos` again |
| A player lands inside something or falls | The place itself is the point for the feet. Read it with `pos` where someone can stand |

Next: [A ball, two goals and a score](lua-things-and-goals.md)
