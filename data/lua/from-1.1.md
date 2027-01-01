# Update a script pack from 1.1 to 1.2

WobblyScript 1.2.0 changed the names and forms of many script calls. A pack written for 1.0 or 1.1 doesn't run on it: the game lists it as refused and leaves it out. This page is for you if you wrote such a pack, or changed one.

**If you only play with the pack,** look for a newer version of it, in CWAN or where you got it. There's nothing to repair in your game, and no other pack is affected.

<!-- picture: lua12-from-refused | still | The console after ws list, with a pack made for 1.1 shown as Refused and its reason readable. Take it with the final 1.2.0: the wording of the reason is being changed. -->

## What to do

1. Make a copy of the pack's folder, so that you can look at the old version.
2. Change `wobblyscript.json`, as [below](#change-wobblyscriptjson).
3. Go through the script with [the tables](#old-and-new-names), and change each old name that you find. The search of your text editor helps: look for `events.`, `timer.`, `notify.`, `log.`, `settings.get`, `wait(` and `:valid(`.
4. Load the world again and type `ws list` in the console (F6). When the script still uses one of these old names, the pack doesn't start. The reason stands beside it, with the file, the line and what to write now. It names the first one, and the log lists up to 20.
5. Read [What works differently](#what-works-differently). Most of those changes give no error.
6. Play it through to the end, and type `ws errors`. Two kinds of old lines don't keep the pack from starting, and are an error only when they run: old names after a player, an area or a thing, such as `player:valid()`, and calls that take something else now, such as `areas.circle` with loose numbers. The log warns about the first kind when the pack loads. For most of both, the error tells you what to write.

The folder is the same as before: `CWAN/scripts/<id>` in the folder of the game you play with mods. [Make the folder](../../../lua-first-script.md#make-the-folder) shows the way there for Steam and PC Game Pass.

## Change wobblyscript.json

The line `"wobblyscript": "1.2"` marks a pack as made for 1.2. Change it together with the script, because it only says what the script needs and converts nothing.

| In 1.1 | In 1.2 |
|---|---|
| `"wobblyscript": "1.1"` or `"1.0"` | `"wobblyscript": "1.2"` |
| `"grants": [ ... ]` | `"permissions": [ ... ]` |
| the permission `"spawn"` | `"world.spawn"` |
| the permission `"players.rename"` | Take it out. No call ever used it |
| `"entry": { ... }` | Take the line out. The script is always `server/main.lua` |
| a setting's `id` such as `round-time` | `round_time`: small letters, digits and `_`, beginning with a letter |
| `"modes"` | the same. The name of a mode now stands only here |

`players.control` and `world.weather` keep their names. The host has to tick `players.control` again, because it allows more than it did in 1.1. Raise `version` too, so that players can tell the new pack from the old one.

Older versions of WobblyScript refuse a pack that says `"1.2"`. Players then read that they need WobblyScript 1.2 or newer.

## One script before and after

Whoever reaches the flag turns gold for five seconds. This is the pack for 1.1:

```json
{
  "id": "flag",
  "name": "To the flag",
  "version": "1.0.0",
  "wobblyscript": "1.1",
  "grants": [ "spawn" ],
  "modes": [ { "id": "flag", "name": "To the flag" } ]
}
```

```lua
modes.register{ id = "flag", name = "To the flag", on_start = function()
  world.spawn("flag", 300, 32, -11, { fixed = true })
  local goal = areas.circle(300, -11, 3)
  events.on("area_entered", function(area, player)
    if area ~= goal then return end
    notify.banner(nil, player.name .. " is at the flag!")
    player:tint(1, 0.8, 0)
    timer.after(5, function() player:tint(nil) end)
  end)
end }
```

And this is the same game for 1.2:

```json
{
  "id": "flag",
  "name": "To the flag",
  "version": "2.0.0",
  "wobblyscript": "1.2",
  "permissions": [ "world.spawn" ],
  "modes": [ { "id": "flag", "name": "To the flag" } ]
}
```

```lua
modes.register{ on_start = function()
  local place = position.new(300, 32, -11)
  world.spawn("flag", place, { anchored = true })
  areas.circle(place, 3).entered:connect(function(player)
    players.banner(player.name .. " is at the flag!")
    player:tint(color.rgb(1, 0.8, 0))
    task.wait(5)
    player:tint(nil)
  end)
end }
```

Three things made it shorter. The place is one value that both calls take. The area has its own event, so the script doesn't have to ask which area it was. And a handler can wait, so there is no function inside a function.

**What friends without mods see** hasn't changed: the flag, the banner and the gold player.

## Old and new names

What isn't in these tables has kept its name and its form.

### Script, modes and commands

| 1.1 | 1.2 |
|---|---|
| `addons.register{ id = ..., start = function() ... end }` | Gone. Put the code at the top of `main.lua`. It runs when the pack loads |
| `modes.register{ id = ..., name = ..., on_start = ... }` | Without `name`. With a single mode in `wobblyscript.json`, you can leave out `id` too |
| `commands.register{ name = "go", ... }` | `commands.register{ id = "go", ... }` |
| `log.info(...)` | `print(...)` |
| `log.warn(...)`, `log.error(...)` | `warn(...)` |
| `time.real()`, `time.game()` | `time.now()` |
| `settings.get("minutes")` | `settings.minutes` |
| `use("some.module", 1)` | `use("some.module")`. The number stays in `wobblyscript.json` |
| `use("log", 1)` and other names of WobblyScript's own | Gone. They are there without `use` |

### Waiting and timers

| 1.1 | 1.2 |
|---|---|
| `wait(2)` | `task.wait(2)` |
| `timer.after(2, fn)` | `task.delay(2, fn)` |
| `timer.every(2, fn)` | `task.every(2, fn)` |
| `timer.cancel(token)` | `t:cancel()`, where `t` is what `task.delay` or `task.every` gave you |

### Events

| 1.1 | 1.2 |
|---|---|
| `events.on("player_joined", fn)` | `players.joined:connect(fn)` |
| `events.on("player_left", fn)` | `players.left:connect(fn)` |
| `events.on("player_died", fn)` | `players.died:connect(fn)` |
| `events.on("player_respawned", fn)` | `players.respawned:connect(fn)` |
| `events.on("player_seated", fn)` | `players.seated:connect(fn)` |
| `events.on("player_unseated", fn)` | `players.unseated:connect(fn)` |
| `events.on("area_entered", function(area, player) ... end)` | `area.entered:connect(function(player) ... end)`, for each area |
| `events.on("area_left", function(area, player) ... end)` | `area.left:connect(function(player) ... end)` |
| `events.on("object_gone", function(object, why) ... end)` | `object.gone:connect(function(why) ... end)` |
| `events.on("world_unloading", fn)` | Gone. Saving and cleaning up happen without your help |
| `events.on("some.module.event", fn)` | `module.event:connect(fn)`, where `module` is what `use` gave you |
| `events.off(token)` | `connection:disconnect()`, where `connection` is what `connect` gave you |

### Players

| 1.1 | 1.2 |
|---|---|
| `notify.banner(nil, "Go!")` | `players.banner("Go!")` |
| `notify.banner(player, "Go!")` | `player:banner("Go!")` |
| `local x, y, z = player:position()` | `player.position`, one value with `.x`, `.y` and `.z`. It's now the feet. The middle of the body is `player.body_position` |
| `player:valid()` | `player.is_valid` |
| `player.is_local` | `player.is_on_host_pc` |
| `player:has_perm("...")` | `player:has_permission("...")` |
| `player:teleport(x, y, z, { yaw = 90, done = fn })` | `player:teleport(position.new(x, y, z, 90), { done = fn })` |
| `player:respawn{ x = 1, y = 2, z = 3 }` | `player:respawn(position.new(1, 2, 3))` |
| `player:tint(1, 0.8, 0)` | `player:tint(color.rgb(1, 0.8, 0))`, or a colour with a name, such as `color.red` |
| `player:outfit(false)`, `player:outfit(true)` | `player:hide_outfit()`, `player:show_outfit()` |
| `player:free_spots(4)` gives tables with `x`, `y`, `z` | The same call gives positions, which you can hand to other calls as they are |

### Areas, things and the world

| 1.1 | 1.2 |
|---|---|
| `areas.circle(x, z, radius)` | `areas.circle(position.new(x, y, z), radius)` |
| `areas.circle(x, z, radius, { y = 30, height = 5 })` | `areas.circle(position.new(x, 30, z), radius, { height = 5 })` |
| `areas.box(x, y, z, sx, sy, sz, { yaw = 45 })` | `areas.box(position.new(x, y, z, 45), sx, sy, sz)`. The position is now the middle of the **floor**, and was the middle of the box |
| `area:valid()` | `area.is_valid` |
| `world.spawn("flag", x, y, z, { yaw = 90, fixed = true })` | `world.spawn("flag", position.new(x, y, z, 90), { anchored = true })` |
| `world.spawnables("car")` | `world.kinds("car")` |
| `object:valid()` | `object.is_valid` |
| `object:position()`, `object:yaw()` | `object.position`, `object.position.yaw` |
| `object:move(x, y, z)` | `object:teleport(position.new(x, y, z))` |
| `object:fix()`, `object:loosen()` | `object:anchor()`, `object:release()` |
| `world.hour()`, `world.weather()` | `world.hour`, `world.weather`, without brackets |
| `world.set_hour(20, { restore = true })` | `world.set_hour(20)`. In a mode it goes back by itself |
| `world.set_hour(20)`, meant to stay | `world.set_hour(20, { keep = true })` |
| `world.set_weather(...)` with `restore` or meant to stay | the same two changes |

### Calls from Host Tools

This part is only for packs that use Host Tools. With WobblyScript 1.2, they need Host Tools 0.4.0 or newer. From that version on, it has one module, `hosttools`, in place of `hosttools.info`, `hosttools.emotes`, `hosttools.kick` and `hosttools.ban`. In `wobblyscript.json`, that is `"uses": { "hosttools": 1 }`, and in the script `local hosttools = use("hosttools")`.

In this table, `info`, `emotes`, `kick` and `ban` stand for the old modules, as `use` gave them to you:

| 0.3.0 | 0.4.0 |
|---|---|
| `info.active()`, `info.max_players()` | `hosttools.is_active`, `hosttools.max_players`, without brackets |
| `info.is_staff(player)`, `info.is_guest(player)`, `info.same_pc(player)`, `info.pc(player)`, `info.platform(player)` | The same names after `hosttools.` |
| `info.on_host_pc(player)` | `player.is_on_host_pc` |
| `info.player_count()` | `#players.all()` |
| `info.leaving(player)` | Gone. `hosttools.can_kick(player)` answers it |
| `info.version`, `info.is_banned`, `info.ban_count`, `info.cheats_allowed`, `emotes.keys` | Gone |
| `emotes.thumbs_up()`, `emotes.thumbs_down()` | `hosttools.thumbs_up`, `hosttools.thumbs_down`, without brackets |
| `kick.kick(...)`, `kick.can(...)` | `hosttools.kick(...)`, `hosttools.can_kick(...)` |
| `ban.ban(...)`, `ban.can(...)` | `hosttools.ban(...)`, `hosttools.can_ban(...)` |
| the event `hosttools.emotes.played` | `hosttools.emoted:connect(fn)` |
| the events `hosttools.info.kicked`, `hosttools.info.banned` | `hosttools.kicked:connect(fn)`, `hosttools.banned:connect(fn)` |

<!-- WAITS: Host Tools 0.4.0. The table follows its changelog at 219a7d9. If Host Tools isn't out with WobblyScript 1.2.0, take this section out. -->

## What works differently

Most of these changes give no error, so look for them in your script.

**`players.joined` also runs for everyone who is there already.** In 1.1 many scripts went through `players.all()` first and connected `player_joined` after it. In 1.2 that greets each player twice. Take the loop out.

**Somebody who is still loading isn't counted yet.** `players.joined` runs when they have appeared in the world, and `players.all()` leaves them out until then. If your script waits for a joining player's position or for their loading picture to go away, take that wait out.

**`players.died` runs for more deaths.** After some of them the new body is there at once, for example when somebody falls out of the map. 1.1 reported only `player_respawned` then. Now `players.died` runs first, and `players.respawned` right after it. Check scripts that count deaths.

**Positions are at the feet.** `player:position()` was the body, which is higher. When you compare heights or put something above a player, look at the numbers again. `player:teleport(player.position)` now leaves a player where they stand.

**A box stands on its position.** An `areas.box` with the old middle would hang half its height too high. Take half the height off `y`.

**The hour and the weather go back when a mode ends.** In 1.1 you had to ask for that. A change that was made outside a mode still stays.

**Every handler can wait.** `task.wait` works in `on_start`, in handlers, in timers and in commands. You need `task.spawn` only when something should go on beside the rest. It doesn't work in `on_stop` or at the top of a file that you load with `require`.

**A mode can say no.** When `on_start` gives back `false, "you need two players"`, the mode doesn't start, and the host reads the reason.

**`modes.stop("Red wins")` ends the running mode.** A banner that you show right before it still appears.

**A wrong name is an error.** In 1.1, `player.nmae` was `nil`, and the script went on. In 1.2 it is an error that suggests the right name. The same is true for a kind of thing or a weather that doesn't exist.

**An error doesn't stop the pack.** It ends the function it happened in. A handler or timer that fails five times in a row is switched off, and the rest goes on.

**The reasons read differently.** Calls still give back `false` or `nil` and a text when something can't be done. Many texts are new. If your script compares them, as in `why == "busy"`, look at each one. It's better to ask for the thing itself, for example `player.is_valid`.

**`player.name` is safe in a banner.** WobblyScript takes out `<` and `>`, so your script doesn't have to.

**`players.find` wants a clear name.** When two players have the same name, it gives back `nil` and says so.

**`object:remove()` gives nothing back.** In 1.1 it gave `true`.

## What's new in 1.2

You can update a pack without any of these.

- `player.data` and `storage` keep values for the next time: [A game that remembers its players](../../../lua-saving.md).
- `player:drive` puts a player into a vehicle, `player:set_camera` shows them a place, and `player:anchor` holds them where they are.
- `players.teleport` moves many players at once.
- `player:distance_to(...)` measures metres, and `position:offset(...)` gives a place beside another. [Places and areas](../../../lua-places.md) shows both.
- `world.map` is the map you are on.
- `area.object_entered` runs when a thing that your pack spawned comes into an area.
- Number boards show a whole number in the world.
- With `respawn = true`, `world.spawn` brings a thing back when the game takes it away.
- `players.status(...)` keeps a line of text on the screen.
- `modes.start` starts a game mode, and `modes.ended` runs when one is over: [One game after the other](../../../lua-vehicles-and-camera.md#one-game-after-the-other).
- Settings can be a number with a slider: [Let the host choose a number](../../../lua-first-script.md#let-the-host-choose-a-number).

## What went wrong

| What you see | What it means |
|---|---|
| `Refused` in `ws list`, and the text says that the pack was made for 1.1 | `"wobblyscript"` in `wobblyscript.json` is still the old number |
| `"grants" is called "permissions" since 1.2` | The list has a new name |
| `the permission "spawn" is called "world.spawn" since 1.2` | The permission has a new name too |
| `events.on is gone since 1.2, use area.entered:connect(fn) (and 2 more, see the log)` in `ws list` | The script still has names from 1.1. The file and the line stand in front, and the log has the others |
| `the name stands in wobblyscript.json, not here` | Take `name` out of `modes.register` |
| `use player:tint(color.rgb(1, 0.8, 0))` | A colour is one value now. The text shows the new line |
| `areas.circle: y is part of the position` | Take `y` out of the curly brackets, and use it in `position.new` |
| `players has no member 'join', did you mean 'joined'?` | A name that 1.2 doesn't have. The text suggests the nearest one |
| Everybody is greeted twice | A loop over `players.all()` stands beside `players.joined` |

If something still doesn't work: [When a Lua script doesn't work](../../../lua-testing.md). Back to [Lua scripts](../../../lua-scripts.md).
