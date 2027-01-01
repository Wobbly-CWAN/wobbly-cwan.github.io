---
title: "Doors, lamps and buttons: a clubhouse"
---

# Doors, lamps and buttons: a clubhouse

You put a door and a lamp of your own at a place on the island, and it becomes a clubhouse. When somebody comes near, its door opens and the lamp turns green. When everybody is gone, the door shuts and the lamp turns red.

You need WobblyScript 1.2.0, and [Build Mode](../mods/buildmode/) 0.4.0 or newer, which brings Map Overlay with it. Both only on the host's PC.

<!-- picture: lua12-clubhouse | clip, 8 s | The clubhouse from outside, on flat ground: Brick Walls from the Build window (group House walls, not Build Mode's own Wall), with a Posh Gate in the gap between two of them. A character walks up and the gate opens; the character walks away and it shuts. If a lamp can hang there, show it going from red to green and back. On the host's PC. -->

## Build the clubhouse

1. In the game, press **Tab** or **F2** and pick **Build mode**. Your character stays where it is while you fly.
2. Choose a flat place, and give the clubhouse walls that your friends can see too, with one way in. There are three ways to get them:
   - **The game's House walls.** Open the Build window with **Tab** or **C** and look for the group **House walls**. Friends without mods see all ten of them, and the walls stop them too: **Brick Wall**, **Brick Wall Corner**, **Brick Wall with Door**, **Brick Wall with Window**, **Yellow Outline Wall**, **Yellow Outline Corner**, **Yellow Outline Wall with Door**, **Yellow Outline Wall with Window**, **Yellow Outline Wood Frame** and **Wood Frame Wall**. This needs Build Mode 0.4.0.
   - **The game's fences** from the Build window, such as **Wire Fence** or **Hard Hat Fence**, put up as walls.
   - **A place that's part of the island,** such as a house or a yard that was there before you built anything.

   Don't use Build Mode's own parts here: **Floor**, **Ramp**, **Wall**, **Fence** and the roof parts. Friends without mods don't see them, but they can stand on the floors, ramps and roofs, and bump into the walls. That's also why the ground should be flat: your friends wouldn't see a floor that you build over a slope.
3. Pick a door in the Build window and put it into the way in. It has to be one of the doors in the list below, because a script can't open every door. **Posh Gate** is one that your friends see too. It's large, about 9 metres wide and higher than the walls, so leave a gap as long as two House walls for it. Any other door needs a gap that fits its own size. The doorway in **Brick Wall with Door** is 2.1 metres wide and 2.8 metres high, and the one in **Yellow Outline Wall with Door** is 1.6 metres wide and 2.6 metres high.
   <!-- WAITS: the clubhouse run. Which door from the list fits a gap between House walls, or the doorway of a wall with Door, and whether one of the three ceiling lamps can hang there; check the door beside a row of Hard Hat Fence too. -->
4. If the place has a ceiling, put one of the three ceiling lamps under it: **Dome Lamp**, **Round Lamp** or **Long Lamp**. A script can change the light of these three. Without a ceiling, leave the lamp out. [Try three changes](#try-three-changes) says what to do in the script then.

Build before your friends join. Build Mode doesn't open while somebody on another PC is in your game.

**Doors a script can open:** Automatic Doors, Hospital Doors, Iron Doors, Orange, Red and Yellow Gravity Door, Posh Gate, Posh Gate 2, White, Red, Blue and Yellow Garage, Double Garage, Fire Station Door, Force Field Door and Sewer Trapdoor. The ordinary house and shop doors on hinges aren't among them. Some of these doors open by themselves for anyone who comes near. While a script sets such a door, only the script opens it.

**What friends without mods see.** This table is for friends who join without any mods:

| What | What they get |
|---|---|
| Houses, yards and walls that are part of the island | They see them |
| The game's ten **House walls** | They see them, and get through only where there's a doorway |
| The game's fences, gates, foam blocks, ordinary vehicles, and nearly all furniture | They see them |
| Doors | They see most house, shop and garage doors. For the other doors in the list above, ask a friend what they see before you build on it |
| **Pull Lever**, **Hot Engine Button** and **Cold Engine Button** | They see them |
| **Fallen Lever** and **Monkey Banana Button** | They don't see them |
| Build Mode's own parts: **Floor**, **Ramp**, **Wall** (also with a door or window) and the roof parts | They don't see them, but they stand on them and bump into them |
| Build Mode's own **Fence** | They don't see it |
| Ceiling lamps, and the colour of their light | They don't see them. Only the host's PC shows them |
| Markers, rings and start places | They don't see them |

The game has many more things than this table, and friends don't see all of them. We tried the House walls, the foam blocks, and Build Mode's floors, ramps and walls with a second PC that had no mods. The other rows come from the code of the game and the mods. The whole clubhouse hasn't been tried with a friend without mods yet.
<!-- WAITS: the clubhouse run with a joined player: the door in its place between House walls, the door moving. The walls themselves are done (two PCs, 2027-01-01). Then change the two sentences on what hasn't been tried. -->

Whether they see a script open and shut the door has to be tried as well. The clubhouse works without the lamp, because the door shows the same thing. Do it that way in your own game: a lamp can be an extra, but nobody should have to see it to play.

## Give the door and the lamp a name

A script finds a thing by the name you give it.

1. Point at the door and press **F**. This opens its Change window.
2. Give it the name `Clubhouse door`.
3. Do the same with the lamp, and name it `Clubhouse lamp`.
4. Leave Build Mode with a right click.

Capitals don't matter. Give each name to one thing only, so that the script knows which one you mean.

<!-- picture: lua12-clubhouse-name | still | Build Mode with the Change window of the door open and the name "Clubhouse door" typed in; the outlined door visible behind it. -->

## Tell the pack about Map Overlay

The calls for placed things come from Map Overlay, not from WobblyScript itself. So `wobblyscript.json` has two more lines, `uses` and `permissions`. Make a new folder `clubhouse` in `CWAN/scripts`, with a folder `server` in it. This is `clubhouse/wobblyscript.json`:

```json
{
  "id": "clubhouse",
  "name": "Clubhouse",
  "version": "0.1.0",
  "wobblyscript": "1.2",
  "uses": { "mapoverlay.things": 1 },
  "permissions": [ "mapoverlay.things" ],
  "modes": [ { "id": "open", "name": "Clubhouse" } ]
}
```

`uses` says which calls the pack needs, and `permissions` what it asks the host for. The host gets a tick box for it beside the pack: **Allow Clubhouse: Switch doors and lights you built**. Without the tick the pack doesn't start.

## The script

This is all of `clubhouse/server/main.lua`:

```lua
local things = use("mapoverlay.things")
local clubhouse = things.need("Clubhouse door")
local door = clubhouse.door
local light = things.need("Clubhouse lamp").light

local function somebody_is_near()
  for _, player in ipairs(players.all()) do
    if player:distance_to(clubhouse) < 5 then return true end
  end
  return false
end

modes.register{ on_start = function()
  light.brightness = 1.5
  while true do
    if somebody_is_near() then
      door.is_open = true
      light.color = color.green
    else
      door.is_open = false
      light.color = color.red
    end
    task.wait(0.5)
  end
end }
```

Switch **Clubhouse** on under **Mods** in the pause menu, tick its permission, and load the world again. Start it with `mode open` in the console (F6), and walk up to the door.

## Find a thing by its name

`use("mapoverlay.things")` gives you Map Overlay's calls, and the script keeps them under the name `things`.

`things.need("Clubhouse door")` gives you the thing with that name. If there is none, the script stops with an error that says so. Here the line stands at the top of `main.lua`, so the pack doesn't start, and `ws list` shows why. `need` is the right call when your game can't work without the thing.

There can be more than one thing with the same name, such as ten lamps. `need` gives one thing or stops with an error, `named` gives a list. `find` is `need` for things that may be missing.

```lua
local lamp, why = things.find("Garden lamp")
if lamp then
  lamp.light.color = color.blue
else
  print(why)
end
```

## A thing has parts

A thing can have a door, a light, or something else that a script can use. You name the part first, and then what you want from it:

| What you write | What it is |
|---|---|
| `clubhouse.door.is_open` | Whether the door was last told to be open: `true` or `false`. The door itself can still be moving, or wait for somebody who stands in it |
| `lamp.light.color` | The colour of the light |
| `lamp.light.brightness` | How bright it is, from 0 to 2. 1 is how a lamp comes |

You read these and you set them, both with the same name. `door.is_open = true` opens the door, and `false` shuts it. There is no `door:open()`.

The script asks the same question twice a second, and sets the same values again and again. Setting a door to open when it's open already changes nothing.

A door doesn't shut on somebody who stands in it. It waits until they're gone.

## Let somebody press a button

Build Mode has step-on buttons, a lever and laser beams. A script can listen to them. Use the ones that your friends see too: **Hot Engine Button** or **Cold Engine Button** to step on, and **Pull Lever**. **Fallen Lever** isn't shown to friends without mods.

Put down a **Hot Engine Button**, give it the name `Clubhouse button`, and add these lines to the script, above `modes.register`:

```lua
local button = things.need("Clubhouse button").button

button.pressed:connect(function(player)
  if not player then return end
  players.banner(player.name .. " rings at the clubhouse")
end)
```

`pressed` runs once for each press. **`player` can be `nil`,** because the game can't always say who it was. That happens when two people stand on the button. So ask `if not player then return end` before you use the name.

A lever and a laser beam never know who it was. Put down a **Pull Lever**, name it `Clubhouse lever`, and write their function without the player:

```lua
local lever = things.need("Clubhouse lever").button

lever.pressed:connect(function()
  players.banner("Somebody pulled the lever")
end)
```

To find out who pulled a lever, put an [area](lua-places.md#areas) around it and ask who is inside.

There is also `released`. It runs when a step-on button or a laser beam is free again. It never runs for a lever.

The banners reach everyone, also friends without mods.

A button that you put down can connect itself to a door nearby. Check this in its Change window: if the button and your script both move the same door, they work against each other.
<!-- WAITS: buttons, levers and lasers are read from Map Overlay's docs/script-calls.md; not run, also not pressed by a joined player. Check the last paragraph with map-edit. -->

## What goes back

When the mode ends, the door and the lamp go back to how you built them. Nothing that a script does is saved into your map.

While somebody is in Build Mode, everything looks the way it was built. The script's values come back afterwards.

If a player opens or shuts the door by hand, their choice counts, until the script sets the door again. This script does that after half a second.

## Try three changes

- Turn the lamp off when nobody is there: set its brightness to 0 in the `else` part, and back to 1.5 in the other.
- Leave out the lamp: take out the four lines with `light`. To show a banner when the door opens, ask `if not door.is_open then` before you open it, or the banner is sent twice a second.
- Open the door only for the host: ask `player.is_host and` before the distance.

## What went wrong

| What you see | What it means |
|---|---|
| `no thing called Clubhouse dor, did you mean Clubhouse door?` | The name in the script and the name in the Change window are different, or this world has another map. The names belong to one world |
| `2 things are called Clubhouse door` | Two things have that name. Give one of them another |
| `The last part that wasn't there: door on "Clubhouse door"` | A script can't open this door. Take one from [the list](#build-the-clubhouse) |
| `"Clubhouse lamp" has no door. It has: light` | The part belongs to another thing. The text shows which parts this one has |
| `door has no member 'open'` | There is no `door:open()`. Write `door.is_open = true` |
| `light.brightness: 0 to 2, got 5` | The number is too large |
| `needs mapoverlay.things 1, which isn't installed` in `ws list` | Map Overlay is missing in this copy of the game. Install Build Mode |
| `needs your OK: Switch doors and lights you built` in `ws list` | The host hasn't allowed "Switch doors and lights you built" yet |
| `uses mapoverlay.things but doesn't ask for mapoverlay.things` | The line with `permissions` is missing in `wobblyscript.json` |
| `mapoverlay.things isn't in this pack's "uses"` | The line with `uses` is missing in `wobblyscript.json` |
| `attempt to index a nil value (reading 'name')` | `player` was `nil` in a button's function. Ask `if not player then return end` first |
| The door opens and shuts all the time | Someone stands near the edge of the 5 metres. Open at less than 5, and shut only at more than 6 |

Next: [When a Lua script doesn't work](lua-testing.md)
