# Script calls: WobblyScript 1.1.0

## core 1

What every pack can call with WobblyScript alone. Only the host's PC runs packs. A call marked `host` changes nothing that anyone sees. A player handle prints as `player#<id>`, and two handles of the same player are equal with `==`. Player methods are called with `:`. A call with a `needs` line wants that permission: the manifest lists it in `grants` and the host ticks it once on their PC. Without both the pack still loads, the call fails with `not allowed` and the log says which of the two is missing. An area handle prints as `area#<n>`, counted per pack, and `==` tells two areas apart. Area methods are called with `:`, and reading a name an area doesn't have is an error. An object handle, one spawned thing, prints as `object#<n>`, counted per pack, and `==` tells two apart. Object methods are called with `:`, and reading a name an object doesn't have is an error. The examples are the inside of an add-on's `start` or a mode's `on_start`, unless they register something themselves: most calls can't be used while the pack loads. An example that calls `world.spawn` needs the `spawn` permission, whichever entry it stands under. Places are measured from a player, because things only spawn near one.

### log.info(...: any)
- since: 1.0.0
- works for: host

Writes a line to the game's log on the host's PC.

The values are joined with spaces. A line is cut at 500 characters. Works while the pack loads.

#### Example

```lua
local count = #players.all()
log.info("players here:", count)
```

### log.warn(...: any)
- since: 1.0.0
- works for: host

Writes a warning line to the game's log on the host's PC.

Works while the pack loads.

#### Example

```lua
if #players.all() == 0 then
  log.warn("nobody is here")
end
```

### log.error(...: any)
- since: 1.0.0
- works for: host

Writes an error line to the game's log on the host's PC.

Works while the pack loads. It doesn't stop the pack and doesn't count as an error of the pack.

#### Example

```lua
if #players.all() == 0 then
  log.error("the world has no players")
end
```

### time.real() -> number
- since: 1.0.0
- works for: host

Seconds of the clock since the game started.

Works while the pack loads.

#### Example

```lua
local started = time.real()
timer.after(2, function()
  log.info("seconds passed:", time.real() - started)
end)
```

### time.game() -> number
- since: 1.0.0
- works for: host

Seconds of the game's own time, which runs on while the pause menu is open.

It differs from `time.real()` only when a mod slows time or a frame takes very long.

Works while the pack loads.

#### Example

```lua
local started = time.game()
timer.after(2, function()
  log.info("game seconds passed:", time.game() - started)
end)
```

### addons.register(def: {id: string, name?: string, start: function()})
- since: 1.0.0
- works for: host

Adds an add-on: `start` runs once the pack has loaded, and what it made lasts as long as the pack runs.

Only while the pack loads. `id` is 1 to 64 characters of a-z, 0-9, `_`, `.` and `-`, starting with a letter or digit. `name` is what the host reads, 1 to 64 characters; without it the id is shown. At most 16 per pack.

#### Example

```lua
addons.register{
  id = "greeter",
  name = "Greeter",
  start = function() log.info("greeter is on") end,
}
```

### modes.register(def: {id: string, name?: string, on_start: function(), on_stop?: function()})
- since: 1.0.0
- works for: host

Adds a game mode: `on_start` runs when the host switches it on, `on_stop` when it ends.

Only while the pack loads. The mode's timers, event handlers, tasks, colours and outfits end with it. The manifest lists the mode too. At most 16 per pack. The mode runs for every player; only the host's first player can switch it.

Show at most one banner in `on_stop`: one that has to wait is dropped with the mode.

#### Example

```lua
modes.register{
  id = "round",
  name = "Round",
  on_start = function() notify.banner(nil, "The round starts") end,
  on_stop = function() log.info("round over") end,
}
```

### events.on(name: string, fn: function(...: any)) -> number
- since: 1.0.0
- works for: host

Calls `fn` each time the event happens, and returns a token for `events.off`.

`name` is one of the events below, or `<module>.<event>` for a module your manifest lists in `uses` or `optional`. An unknown name is an error. At most 64 handlers per pack.

#### Example

```lua
events.on("player_joined", function(p)
  log.info(p.name .. " joined")
end)
```

### events.off(token: number)
- since: 1.0.0
- works for: host

Removes the handler that `events.on` returned this token for.

#### Example

```lua
local token
token = events.on("player_joined", function(p)
  log.info("first to arrive: " .. p.name)
  events.off(token)
end)
```

### timer.after(seconds: number, fn: function()) -> number
- since: 1.0.0
- works for: host

Runs `fn` once after that many seconds, and returns a token for `timer.cancel`.

A negative time counts as 0. There's no fixed number of timers. A pack gets about 2 ms of each frame for everything it runs, so what doesn't fit waits for the next frame. Only a script that makes timers without end is stopped, at 10,000 waiting in one pack.

They keep running while the pause menu is open.

#### Example

```lua
log.info("starting in 5")
timer.after(5, function() notify.banner(nil, "Go!") end)
```

### timer.every(seconds: number, fn: function()) -> number
- since: 1.0.0
- works for: host

Runs `fn` again and again, that many seconds apart, and returns a token for `timer.cancel`.

It keeps running while the pause menu is open.

As with `timer.after`, there's no fixed number of them; a callback that doesn't fit in the pack's 2 ms of a frame runs in a later one.

#### Example

```lua
local seconds = 0
timer.every(1, function()
  seconds = seconds + 1
  log.info("seconds:", seconds)
end)
```

### timer.cancel(token: number)
- since: 1.0.0
- works for: host

Stops the timer with this token.

#### Example

```lua
local left, ticker = 3, nil
ticker = timer.every(1, function()
  left = left - 1
  if left == 0 then timer.cancel(ticker) end
end)
```

### players.all() -> table
- since: 1.0.0
- works for: everyone

A list of every player in the world, the host's own players first, then by id.

Players without mods are in the list like anyone else.

#### Example

```lua
for _, p in ipairs(players.all()) do
  log.info(p.id, p.name)
end
```

### players.find(id_or_name: string) -> player?
- since: 1.0.0
- works for: everyone

The player with this id, or else with this name; nil when there is none.

The id is tried first. Names are compared without regard to capitals, and the first match wins, so prefer ids.

A player can have a name that looks like an id. If you already have the player, keep it and ask `player:valid()` instead of looking it up again.

#### Example

```lua
local sam = players.find("Sam")
if sam then log.info(sam.name .. " has id " .. sam.id) end
```

### areas.circle(x: number, z: number, radius: number, options?: {y?: number, height?: number}) -> area?, string?
- since: 1.1.0
- works for: everyone

Makes a round area on the map and returns it, or nil and why.

A player is inside when their flat distance to (`x`, `z`) is at most `radius` and, with `y`, their height is from `y` to `y + height` (4 without `height`; `height` without `y` is an error). The area is only numbers on the host: nobody sees it, so mark it with something in the world. It goes away without events when your mode or add-on ends. `radius` is 0.5 to 2000 and `height` 0.5 to 4000; at most 128 areas per pack. Not during load. Why it can fail: `not the host`, `stopped`, `bad position`, `bad size`, `too many`.

#### Example

```lua
local x, y, z = players.all()[1]:position()
if not x then return end
local ring, why = areas.circle(x, z, 10)
if ring then
  log.info("players inside: " .. #ring:players())
else
  log.warn("no ring: " .. why)
end
```

### areas.box(x: number, y: number, z: number, sx: number, sy: number, sz: number, options?: {yaw?: number}) -> area?, string?
- since: 1.1.0
- works for: everyone

Makes a box-shaped area around the middle point and returns it, or nil and why.

`sx`, `sy` and `sz` are its full sizes, 0.5 to 4000 each, and `yaw` turns it about the vertical, in degrees. It behaves as `areas.circle` otherwise and counts among the same 128 per pack. Not during load. Why it can fail: `not the host`, `stopped`, `bad position`, `bad size`, `too many`.

#### Example

```lua
local x, y, z = players.all()[1]:position()
if not x then return end
local room, why = areas.box(x, y, z, 8, 4, 8, { yaw = 45 })
if not room then log.warn("no room: " .. why) end
```

### world.spawn(kind: string, x: number, y: number, z: number, options?: {yaw?: number, fixed?: boolean, done?: function(object: object, ok: boolean, why?: string)}) -> object?, string?
- since: 1.1.0
- works for: everyone
- needs: spawn

Puts a prop or a vehicle into the world and returns its handle at once, or nil and why.

`kind` is one of the kinds on the Kinds you can spawn page of this manual, or from `world.spawnables()`; `yaw` turns the thing about the vertical, in degrees. The handle isn't valid until the game has put the thing down: `done(object, ok, why)` says when. A prop is put down and let loose, so physics has it. With `fixed = true` it stays where it is and can't be pushed or dragged. A vehicle is always let settle.

A place where somebody stands is refused with `blocked`, so leave some room around players. The examples spawn about 3 m away from one.

Spawning only works where a map square is loaded, which means near some player. On the island, a place outside the grid of map squares always counts as loaded, and a thing put there never goes with a square. In a world that isn't the island and has no such grid, every spawn answers `failed` (read from the code, not run in a game). A loose prop spawned in water answers ok and is `lost` a moment later; a fixed one stays. A fixed thing is `lost` once every player has left its square. A `taxi` lets its driver start the game's taxi job from the seat, a `garbage_truck` may be picked up by a running garbage job, and the five potions and two wands act on players.

A thing belongs to the mode or add-on that spawned it and is removed when that ends. A vehicle someone sits in stays until they get out, and counts against the limits for all packs until then. After every pack has stopped while the world stays (`ws reload`, an offline game going online), it goes the same way but no longer counts. Limits: 150 things per pack and 300 over all packs, of which 32 and 48 vehicles, on the way ones included; 8 per joined player among those made in their `cmd`; 32 spawns at once, then 10 a second. The game's own spawn pools aren't used, so the Sandbox's limit doesn't apply and these are the only limits. A pack's limit of things includes its vehicles. Not during load.

Why it can fail: `not allowed`, `not the host`, `stopped`, `unavailable`, `unknown thing`, `not in this game version`, `bad position`, `vehicles can't be fixed`, `too many`, `busy` (with `done`, while too much of yours is waiting), `too fast`. `done` says `blocked` (a player or a vehicle is in the way, or loose things there have no room above; the thing is removed) or `failed`. Walls, ground and fixed things never block: a spawn inside a wall or under the ground answers ok, a loose prop is pushed out or falls and is `lost`, a fixed one stays inside it. A spawn that `done` reports as `blocked` or `failed` raises no `object_gone`; one you remove before it arrived raises `removed`.

What a spawned thing makes by itself isn't your pack's: spells from a `spell_book` and ice creams from an `ice_cream_truck` aren't counted and aren't removed with it. `done` isn't called when the call returned nil, when you removed the thing before it arrived, or after your mode or add-on ended.

#### Example

```lua
local x, y, z = players.all()[1]:position()
if not x then return end
-- 3 m from the player, so that the ball has room
local ball, why = world.spawn("beach_ball", x + 3, y + 1, z, {
  done = function(ball, ok, why)
    log.info(ok and "there it is: " .. tostring(ball) or "no ball: " .. why)
  end,
})
if not ball then log.warn("no ball: " .. why) end
```

### world.spawnables(filter?: string) -> table
- since: 1.1.0
- works for: host

Lists what can be spawned on this game version, sorted by kind.

Each row is `{kind =, is_vehicle =, group =, label =}`: `kind` is what `world.spawn` takes, and `is_vehicle` is true for a vehicle, false for a prop. With `filter`, only kinds that contain that text. Not during load.

#### Example

```lua
for _, row in ipairs(world.spawnables("ball")) do
  log.info(row.kind, row.label)
end
```

### world.objects() -> object[]
- since: 1.1.0
- works for: host

Lists the things your pack spawned that are in the world now, oldest first.

Another pack's things are never in it, and one still on the way isn't yet. Not during load.

#### Example

```lua
local x, y, z = players.all()[1]:position()
if not x then return end
world.spawn("flag", x + 3, y, z)
timer.after(1, function()
  for _, thing in ipairs(world.objects()) do log.info(thing.kind) end
end)
```

### world.hour() -> number?
- since: 1.1.0
- works for: host

The hour of the game's day, from 0 up to 24, or nil where there's no clock.

6 is sunrise in the game's terms, 18 the evening. The clock goes on by itself. Not during load.

#### Example

```lua
local hour = world.hour()
if hour and hour >= 18 then log.info("it's evening") end
```

### world.set_hour(hour: number, options?: {restore?: boolean}) -> boolean, string?
- since: 1.1.0
- works for: everyone
- needs: world.weather

Sets the hour of the game's day for everybody; returns true, or false and why.

`hour` is from 0 up to, not including, 24. The game keeps it in the world's save like its own clock.

Turning the clock back never starts a new day. A new day starts as it does in the game: when the clock passes midnight, by itself or because you set an hour from 0:00 to 6:00 while it was earlier in the day, or when everybody sleeps, which the game allows from 18:00. A new day resets daily missions and completes "come back tomorrow" mission steps for everybody.

There is no limit on how often a script starts a new day: the host allows or refuses it with the `world.weather` permission.

With `restore = true` your mode or add-on puts back the hour from just before its first such change when it ends, whoever changed it in between. Putting it back is never refused by the wait between changes and doesn't count as one. It starts a new day if it takes the clock past midnight. Without it nothing is put back.

One change a second per pack. A change another mod refuses counts as one. Not during load. Why it can fail: `not allowed`, `not the host`, `stopped`, `bad hour`, `unavailable`, `too soon`, `refused` (the game's clock didn't take it, as when another mod holds the time).

#### Example

```lua
local ok, why = world.set_hour(12, { restore = true })
if not ok then log.warn("the hour stays: " .. why) end
```

### world.weather() -> string?
- since: 1.1.0
- works for: host

The id of the weather now, or nil where there's none to read.

Not during load.

#### Example

```lua
local now = world.weather()
log.info("weather now:", now or "none")
```

### world.weathers() -> table
- since: 1.1.0
- works for: host

Lists the ids of this game version's weathers, in the game's order.

The ids come from the game's own names, so look one up here instead of guessing it. Empty where there's no weather. Not during load.

#### Example

```lua
for _, id in ipairs(world.weathers()) do
  log.info(id)
end
```

### world.set_weather(id: string, options?: {restore?: boolean}) -> boolean, string?
- since: 1.1.0
- works for: everyone
- needs: world.weather

Changes the weather for everybody; returns true, or false and why.

`id` is one from `world.weathers()`. The game keeps it in the world's save like its own weather, and goes on changing the weather by itself later.

With `restore = true` your mode or add-on puts back the weather from just before its first such change when it ends, whoever changed it in between; without it nothing is put back.

One change a second per pack. A change another mod refuses counts as one. Not during load. Why it can fail: `not allowed`, `not the host`, `stopped`, `unavailable`, `unknown weather`, `too soon`, `refused` (another mod holds the weather). On PC Game Pass a weather held by HostTools answers true and is put back within half a second.

#### Example

```lua
local ids = world.weathers()
if #ids > 0 then
  local ok, why = world.set_weather(ids[#ids], { restore = true })
  if not ok then log.warn("no change: " .. why) end
end
```

### settings.get(id: string) -> boolean | string
- since: 1.0.0
- works for: host

The host's value of one of the settings your manifest declares: a boolean for a toggle, a string for a choice.

Works while the pack loads. An id the manifest doesn't have is an error.

#### Example

```lua
-- "gather" is a toggle your manifest declares
if settings.get("gather") then
  log.info("bring everyone over")
end
```

### notify.banner(target: player | nil, text: string, options?: {replace: string}) -> boolean, string?
- since: 1.0.0
- works for: everyone

Shows the game's own banner to one player, or to everyone when `target` is nil; returns true, or false and why.

The text is cut at 200 characters. A banner shows for about 3 seconds, one at a time: at most one every 4 s to everyone and one every 4 s to each player. The same text to the same target is refused for 10 s. With `replace`, a banner of yours still waiting under that key (1 to 32 characters) is replaced, and the text may repeat. Why it can fail: `not the host`, `player left`, `duplicate`, `queue full`. A banner to one joined player is read from the code, not tested yet; a banner to everyone is tested.

Banners read rich text: take `<` and `>` out of a player's name before you put it in one, with `local name = string.gsub(player.name, "[<>%c]", "")`.

#### Example

```lua
notify.banner(nil, "The round starts soon", { replace = "round" })
local sam = players.find("Sam")
if sam then notify.banner(sam, "You go first") end
```

### use(name: string, major: number) -> table?, string?
- since: 1.0.0
- works for: host

Gives you a module another mod offers, or nil and why.

The manifest must list that name and major under `uses`, or under `optional` when the pack can do without it (`"wobblyscript": "1.1"` or newer). An optional module the host didn't allow gives nil and why. Works while the pack loads. The core modules on this page are there under their names with major 1 as well. What a module's calls do for players without mods is on that mod's own page.

#### Example

```lua
-- the manifest lists "hosttools.kick": 1 under "optional"
local kick, why = use("hosttools.kick", 1)
if not kick then log.info("no kick here: " .. why) end
```

### require(path: string) -> any
- since: 1.0.0
- works for: host

Runs another file of your pack once and gives you what it returned (true if it returned nothing).

Write the path without `.lua`, as in `require("shared/util")`. Works while the pack loads. Files can require each other 8 deep; a cycle is an error. The entry file can't be required.

#### Example

```lua
-- shared/util.lua returns { greet = function(name) return "Hi " .. name end }
local util = require("shared/util")
log.info(util.greet("Sam"))
```

### task.spawn(fn: function())
- since: 1.0.0
- works for: host

Queues a function that may pause itself with `wait`.

A task counts among the 16 coroutines a pack may have alive, also while it sleeps.

#### Example

```lua
task.spawn(function()
  for i = 3, 1, -1 do
    log.info("starting in", i)
    wait(1)
  end
  notify.banner(nil, "Go!")
end)
```

### wait(seconds: number)
- since: 1.0.0
- works for: host

Pauses the task for that many seconds.

Only in a task's own function. Anywhere else it is an error. The wait keeps running while the pause menu is open.

#### Example

```lua
task.spawn(function()
  log.info("waiting")
  wait(2)
  log.info("two seconds later")
end)
```

### commands.register(def: {name: string, help?: string, who?: string, mode?: string, run: function(player: player, args: table)})
- since: 1.0.0
- works for: modded-only

Adds a console command, typed as `cmd <name> [words]`.

Only while the pack loads. The name is up to 32 characters of a-z, 0-9, `_` and `-`, starting with a letter or digit; `help` is cut at 200. Players without mods have no console, so they can't type it; a player needs ModdingToolkit for that. `who` is `"host"` (the default, the host's first player) or `"everyone"`. With `mode`, it only works while that mode of your pack is on. `run` gets who typed it and the words, up to 16 of 200 characters. At most 32 per pack.

#### Example

```lua
commands.register{
  name = "hello",
  who = "everyone",
  run = function(player, args)
    local name = string.gsub(player.name, "[<>%c]", "") -- banners draw rich text
    notify.banner(player, "Hello, " .. name)
  end,
}
```

### event player_joined(player: player)
- since: 1.0.0
- works for: everyone

A player came into the world.

It fires for players without mods too. It can name someone you already have from `players.all()`.

#### Example

```lua
events.on("player_joined", function(p)
  local name = string.gsub(p.name, "[<>%c]", "") -- banners draw rich text
  notify.banner(nil, "Welcome, " .. name)
end)
```

### event player_left(player: player)
- since: 1.0.0
- works for: everyone

A player left the world.

The handle still gives `id`, `name`, `is_local` and `is_host` as last seen.

#### Example

```lua
events.on("player_left", function(p)
  log.info(p.name .. " left")
end)
```

### event player_died(player: player)
- since: 1.1.0
- works for: everyone

A player died.

The host looks about four times a second at 60 frames a second, so a death and a respawn that both fit between two looks raise no event. A player seen for the first time raises none, so a joining player doesn't. A pack with too much waiting misses it.

#### Example

```lua
events.on("player_died", function(p)
  local name = string.gsub(p.name, "[<>%c]", "") -- banners draw rich text
  notify.banner(nil, name .. " is out")
end)
```

### event player_respawned(player: player)
- since: 1.1.0
- works for: everyone

A player has a new body, after a death or a `player:respawn`.

A player seen for the first time raises none. `player:teleport` doesn't raise it (the body stays the same). A pack with too much waiting misses it.

#### Example

```lua
events.on("player_respawned", function(p)
  notify.banner(p, "Welcome back")
end)
```

### event player_seated(player: player)
- since: 1.1.0
- works for: everyone

A player sat down in a seat, a vehicle's included.

A player seen for the first time raises none, also when they are already seated. A pack with too much waiting misses it.

#### Example

```lua
events.on("player_seated", function(p)
  log.info(p.name .. " sat down")
end)
```

### event player_unseated(player: player)
- since: 1.1.0
- works for: everyone

A player got up from a seat.

A player who leaves while seated raises only `player_left`. A pack with too much waiting misses it.

#### Example

```lua
events.on("player_unseated", function(p)
  log.info(p.name .. " got up")
end)
```

### event area_entered(area: area, player: player)
- since: 1.1.0
- works for: everyone

A player came into one of your pack's areas.

The host looks ten times a second. A player inside when the area is made counts on the first look, so areas made in `on_start` tell you who starts inside. A player is inside only with a body and not dead. A pack with too much waiting misses events, for example when many players enter many areas at once; `area:players()` is always right. It never comes before the player's `player_joined`.

#### Example

```lua
local ring
events.on("area_entered", function(area, p)
  if area == ring then notify.banner(p, "You're in the ring") end
end)
local x, y, z = players.all()[1]:position()
if not x then return end
ring = areas.circle(x, z, 10)
```

### event area_left(area: area, player: player)
- since: 1.1.0
- works for: everyone

A player left one of your pack's areas, died in it, or left the game in it.

The handle of a player who left still gives `id` and `name`. Removing the area raises nothing. A pack with too much waiting misses events. When a player leaves the game, it comes before `player_left`.

#### Example

```lua
local ring
events.on("area_left", function(area, p)
  if area == ring then notify.banner(p, "You left the ring") end
end)
local x, y, z = players.all()[1]:position()
if not x then return end
ring = areas.circle(x, z, 10)
```

### event object_gone(object: object, why: string)
- since: 1.1.0
- works for: host

Something your pack spawned is gone.

`why` is `removed` (your own `object:remove()`), `stopped` (the mode or add-on that spawned it ended; only handlers of your other scopes hear it) or `lost` (the game took it: its map square unloaded, it broke, it fell in water, a wand ate it). Only your pack's things raise it. A pack with too much waiting misses events. The game is looked at ten times a second, so `lost` can be that late.

#### Example

```lua
events.on("object_gone", function(object, why)
  log.info(object.kind .. " is gone: " .. why)
end)
local x, y, z = players.all()[1]:position()
if not x then return end
local flag = world.spawn("flag", x + 3, y, z)
if flag then timer.after(1, function() flag:remove() end) end
```

### event world_unloading()
- since: 1.0.0
- works for: host

The world is about to close; the handler runs at once and can't pause.

#### Example

```lua
events.on("world_unloading", function()
  log.info("the world is closing")
end)
```

### player.id -> string
- since: 1.0.0
- works for: everyone

The player's id in this session, as a string.

Use it as the key of your own tables. `"0"` is a player too.

#### Example

```lua
local scores = {}
for _, p in ipairs(players.all()) do scores[p.id] = 0 end
```

### player.name -> string
- since: 1.0.0
- works for: everyone

The player's name.

Names can repeat.

#### Example

```lua
local names = {}
for _, p in ipairs(players.all()) do names[#names + 1] = p.name end
log.info(table.concat(names, ", "))
```

### player.is_local -> boolean
- since: 1.0.0
- works for: everyone

Whether the player plays on the host's PC, split-screen guests included.

#### Example

```lua
for _, p in ipairs(players.all()) do
  if p.is_local then log.info(p.name .. " plays on the host's PC") end
end
```

### player.is_host -> boolean
- since: 1.0.0
- works for: everyone

True for the host's first player only.

#### Example

```lua
for _, p in ipairs(players.all()) do
  if p.is_host then notify.banner(p, "You're the host") end
end
```

### player.is_dead -> boolean?
- since: 1.0.0
- works for: everyone

Whether the player is dead; nil when the game can't say or the player left.

#### Example

```lua
local alive = 0
for _, p in ipairs(players.all()) do
  if p.is_dead == false then alive = alive + 1 end
end
log.info("alive:", alive)
```

### player.is_knocked_out -> boolean?
- since: 1.0.0
- works for: everyone

Whether the player is knocked out; nil when the game can't say or the player left.

Read from the code for a joined player; tested for the host's own players only.

#### Example

```lua
for _, p in ipairs(players.all()) do
  if p.is_knocked_out then log.info(p.name .. " is knocked out") end
end
```

### player.is_seated -> boolean?
- since: 1.0.0
- works for: everyone

Whether the player sits in a seat, a vehicle's included; nil when the game can't say or the player left.

#### Example

```lua
for _, p in ipairs(players.all()) do
  if p.is_seated then log.info(p.name .. " is in a seat") end
end
```

### player.is_in_water -> boolean?
- since: 1.0.0
- works for: everyone

Whether the player is in water; nil when the game can't say or the player left.

Read from the code for a joined player; tested for the host's own players only.

#### Example

```lua
for _, p in ipairs(players.all()) do
  if p.is_in_water then log.info(p.name .. " is swimming") end
end
```

### player:valid() -> boolean
- since: 1.0.0
- works for: everyone

Whether the player is still in the world.

#### Example

```lua
local p = players.all()[1]
timer.after(10, function()
  if p:valid() then log.info(p.name .. " is still here") end
end)
```

### player:position() -> number?, number?, number?
- since: 1.0.0
- works for: everyone

The x, y and z of the player's body, or nil when they have none right now.

In metres; y is up. This is the body, and `player:teleport` takes the feet, so the two heights differ.

#### Example

```lua
local x, y, z = players.all()[1]:position()
if x then log.info("at", x, y, z) end
```

### player:has_perm(name: string) -> boolean
- since: 1.0.0
- works for: host

True only when the player definitely has that capability under the host's rules.

A pack can ask about 32 different names. For a player who left it is false.

#### Example

```lua
for _, p in ipairs(players.all()) do
  if p:has_perm("mymod.admin.manage") then log.info(p.name .. " may") end
end
```

### player:teleport(x: number, y: number, z: number, options?: {yaw?: number, done?: function(player: player, ok: boolean, why?: string)}) -> boolean, string?
- since: 1.0.0
- works for: everyone

Moves the player's feet to that place; returns true, or false and why.

`yaw` is in degrees. `done` is called when the game has answered; it isn't called when the call itself returned false. One move at a time per player, 16 per pack. A player without mods is moved too; their PC loads the new place a little slower. Why it can fail: `bad position`, `not the host`, `player left`, `busy`, `unavailable`. `bad position` means a coordinate beyond 1990 either way, or one that isn't a number. What `done` can report: `no character`, `dead`, `in a cutscene`, `still seated`, `busy`, `player left`, `not in a world`, `not arrived`, `unavailable`, `failed`.

#### Example

```lua
local x, y, z = players.all()[1]:position()
if not x then return end
local p = players.all()[1]
local sent, why = p:teleport(x + 5, y + 1, z, {
  done = function(p, ok, why)
    if not ok then log.warn("not moved: " .. why) end
  end,
})
if not sent then log.warn("no move: " .. why) end
```

### player:free_spots(count: number) -> table?, string?
- since: 1.0.0
- works for: host

Up to `count` free, level places near the player, each `{x=, y=, z=}`; or nil and why when it can't look.

`count` is a whole number from 1 to 16. An empty list means there is no room. 4 searches at once per pack, then one a second. It doesn't see water. Why it can fail: `player left`, `dead`, `no position`, `seated`, `in water`, `too soon`, `unavailable`.

#### Example

```lua
local spots = players.all()[1]:free_spots(4)
if spots and spots[1] then log.info("room at", spots[1].x, spots[1].z) end
```

### player:tint(r?: number, g?: number, b?: number) -> boolean, string?
- since: 1.0.0
- works for: everyone

Colours the player's body until `tint(nil)` or the end of your mode or add-on; returns true, or false and why.

`r`, `g` and `b` run from 0 to 1. Give all three, or none to take the colour back; one or two is an error. Values outside 0 to 1 are cut to that range. Every player sees it, on their own body too. Why it can fail: `not the host`, `stopped`, `player left`, `unavailable`.

#### Example

```lua
local p = players.all()[1]
p:tint(0, 1, 0)
timer.after(5, function() p:tint() end)
```

### player:outfit(wear: boolean) -> boolean, string?
- since: 1.0.0
- works for: everyone

`false` takes off the player's outfit and keeps it off; `true` gives it back; returns true, or false and why.

The end of your mode or add-on also gives their saved outfit back. The saved outfit is never changed. Every player sees the clothes come off and back. Why it can fail: `not the host`, `stopped`, `player left`, `unavailable`.

#### Example

```lua
local p = players.all()[1]
p:outfit(false)
timer.after(5, function() p:outfit(true) end)
```

### player:respawn(options?: {x?: number, y?: number, z?: number, yaw?: number, done?: function(player: player, ok: boolean, why?: string)}) -> boolean, string?
- since: 1.1.0
- works for: everyone
- needs: players.control

Respawns the player, at the game's own spot or at `x`, `y`, `z`; returns true, or false and why.

Give all of `x`, `y` and `z` or none of them; `yaw`, in degrees, only counts with them. `done` is called when the game has answered; it isn't called when the call itself returned false, or after your mode or add-on ended. One move at a time per player, teleports included, 16 per pack, and one respawn a second per player per pack. Not during load. A dead player can't be respawned this way (`done` says `dead`); wait for `player_respawned`. A seated player is taken out of the seat first. Why it can fail: `not allowed`, `not the host`, `player left`, `bad position`, `busy`, `too soon`, `unavailable`. What `done` can report: `respawn not allowed` (a job, a mission, sleep, or a mode without respawns), `no character`, `dead`, `in a cutscene`, `still seated`, `busy`, `player left`, `not in a world`, `not arrived`, `unavailable`, `failed`.

#### Example

```lua
local x, y, z = players.all()[1]:position()
if not x then return end
local p = players.all()[1]
if not p.is_dead then
  local ok, why = p:respawn({ x = x + 5, y = y + 1, z = z })
  if not ok then log.warn("no respawn: " .. why) end
end
```

### player:shake(seconds: number, strength: number) -> boolean, string?
- since: 1.1.0
- works for: everyone
- needs: players.control

Shakes the player's camera for a moment; returns true, or false and why.

`seconds` is kept between 0.1 and 5 and `strength` between 0 and 0.5. It ends by itself and shakes don't add up. Not during load. Why it can fail: `not allowed`, `not the host`, `player left`, `too soon`, `unavailable`.

#### Example

```lua
local p = players.all()[1]
local ok, why = p:shake(1, 0.2)
if not ok then log.warn("no shake: " .. why) end
```

### area:contains(target: player | object) -> boolean
- since: 1.1.0
- works for: everyone

Whether this player or spawned thing is inside the area right now.

A thing counts by where it is. False for a dead player, one without a body or who left, for a thing that isn't valid, and for a removed area. Not during load.

#### Example

```lua
local x, y, z = players.all()[1]:position()
if not x then return end
local ring = areas.circle(x, z, 10)
for _, p in ipairs(players.all()) do
  if ring:contains(p) then log.info(p.name .. " starts inside") end
end
```

### area:players() -> player[]
- since: 1.1.0
- works for: everyone

A list of the players inside the area right now, in the order of `players.all()`.

It is worked out when you call it, not taken from the last look. A removed area has nobody. Not during load.

#### Example

```lua
local x, y, z = players.all()[1]:position()
if not x then return end
local ring = areas.circle(x, z, 10)
timer.every(1, function()
  log.info("in the ring: " .. #ring:players())
end)
```

### area:remove()
- since: 1.1.0
- works for: host

Removes the area, without any events.

Calling it again does nothing. Events already waiting when you remove it still arrive. Not during load.

#### Example

```lua
local x, y, z = players.all()[1]:position()
if not x then return end
local ring = areas.circle(x, z, 10)
timer.after(30, function() ring:remove() end)
```

### area:valid() -> boolean
- since: 1.1.0
- works for: host

Whether the area still exists.

False after `area:remove()` and after the mode or add-on that made it ended. Not during load.

#### Example

```lua
local x, y, z = players.all()[1]:position()
if not x then return end
local ring = areas.circle(x, z, 10)
ring:remove()
log.info("still there:", ring:valid())
```

### object.kind -> string
- since: 1.1.0
- works for: host

What the thing is: the kind `world.spawn` made it from.

It stays readable after the thing is gone.

#### Example

```lua
local x, y, z = players.all()[1]:position()
if not x then return end
local cart = world.spawn("golf_cart", x + 4, y + 1, z)
if cart then log.info("made a " .. cart.kind) end
```

### object.is_vehicle -> boolean
- since: 1.1.0
- works for: host

True for a vehicle, false for a prop.

It stays readable after the thing is gone.

#### Example

```lua
local x, y, z = players.all()[1]:position()
if not x then return end
local cart = world.spawn("golf_cart", x + 4, y + 1, z)
if cart and cart.is_vehicle then log.info("you can drive it") end
```

### object:valid() -> boolean
- since: 1.1.0
- works for: host

Whether the thing is in the world now.

False until `done` reported ok, and after it's gone. Two handles of one thing are equal with `==`; a handle prints as `object#<n>`, counted per pack. Not during load.

#### Example

```lua
local x, y, z = players.all()[1]:position()
if not x then return end
world.spawn("flag", x + 3, y, z, { done = function(flag, ok)
  if ok then log.info("valid:", flag:valid()) end
end })
```

### object:position() -> number?, number?, number?
- since: 1.1.0
- works for: host

Where the thing is now, or nil when it isn't valid.

For up to a tenth of a second after the game took a thing it answers nil while `valid()` still says true. Not during load.

#### Example

```lua
local x, y, z = players.all()[1]:position()
if not x then return end
world.spawn("flag", x + 3, y, z, { done = function(flag, ok)
  if ok then log.info("at", flag:position()) end
end })
```

### object:yaw() -> number?
- since: 1.1.0
- works for: host

The thing's turn about the vertical in degrees, or nil when it isn't valid.

The answer is from 0 up to 360. A prop that has tumbled gives its heading only. For up to a tenth of a second after the game took a thing it answers nil while `valid()` still says true. Not during load.

#### Example

```lua
local x, y, z = players.all()[1]:position()
if not x then return end
world.spawn("flag", x + 3, y, z, { yaw = 90, done = function(flag, ok)
  if ok then log.info("turned", flag:yaw()) end
end })
```

### object:move(x: number, y: number, z: number, options?: {yaw?: number}) -> boolean, string?
- since: 1.1.0
- works for: everyone
- needs: spawn

Picks the thing up and puts it down at another place; returns true, or false and why.

A loose prop is loose again afterwards. At most 16 moves a second per pack. A vehicle is made anew at the new place (damage, a hitched trailer and what lay on it don't come along), and moving one counts as a spawn. Not during load. Why it can fail: `not allowed`, `stopped`, `gone`, `busy` (not put down yet, only just appeared, the game is replacing it, or a vehicle someone sits in), `bad position`, `too fast`, `blocked` (it stays where it was; also when no map square is loaded at the new place), `failed`.

#### Example

```lua
local x, y, z = players.all()[1]:position()
if not x then return end
world.spawn("beach_ball", x + 3, y + 1, z, { done = function(thing, ok)
  if not ok then return end
  timer.after(1, function()
    local done, why = thing:move(x + 6, y + 1, z)
    if not done then log.warn("it stays: " .. why) end
  end)
end })
```

### object:fix() -> boolean, string?
- since: 1.1.0
- works for: everyone
- needs: spawn

Holds a prop where it is, so that it can't be pushed or dragged.

True also when it is fixed already. Not during load. Why it can fail: `not allowed`, `gone`, `not for vehicles`, `busy`, `failed`.

#### Example

```lua
local x, y, z = players.all()[1]:position()
if not x then return end
world.spawn("beach_ball", x + 3, y + 1, z, { done = function(thing, ok)
  if not ok then return end
  timer.after(1, function()
    local done, why = thing:fix()
    if not done then log.warn("it stays: " .. why) end
  end)
end })
```

### object:loosen() -> boolean, string?
- since: 1.1.0
- works for: everyone
- needs: spawn

Lets a fixed prop go, so that physics has it again.

True also when it is loose already. Not during load. Why it can fail: `not allowed`, `gone`, `not for vehicles`, `busy`, `failed`.

#### Example

```lua
local x, y, z = players.all()[1]:position()
if not x then return end
world.spawn("flag", x + 3, y, z, { fixed = true, done = function(thing, ok)
  if not ok then return end
  timer.after(1, function()
    local done, why = thing:loosen()
    if not done then log.warn("it stays: " .. why) end
  end)
end })
```

### object:remove() -> boolean, string?
- since: 1.1.0
- works for: everyone

Takes the thing out of the world and returns true.

True also when it is gone already. It needs no permission. A vehicle someone sits in can't be deleted yet: the handle stops being valid at once and the vehicle goes when the seat is empty. Not during load.

#### Example

```lua
local x, y, z = players.all()[1]:position()
if not x then return end
local cart = world.spawn("golf_cart", x + 4, y + 1, z)
if cart then
  timer.after(30, function() cart:remove() end)
end
```
