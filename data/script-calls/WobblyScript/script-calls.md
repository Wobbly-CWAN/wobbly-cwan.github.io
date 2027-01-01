# Script calls: WobblyScript 1.2.0

Format: 2

## core 1

These are the calls every pack can use with WobblyScript alone. Only the host needs WobblyScript. Friends can join without any mods.

A pack is a folder with your script, `server/main.lua`, and a manifest, the file `wobblyscript.json`, which holds the pack's name, its permissions and its game modes. A game mode is a part of the pack that the host starts and stops, such as a race. [Writing a pack](../README.md#writing-a-pack) shows both files. While you work on a pack, `ws reload` in the console (F6) starts the packs again with your changes; it needs [dev mode](../README.md#dev-mode).

Some calls to start with, by kind of game:

- Race: `player:drive` and `player:anchor` for the start, `areas.box` with `area.entered` for checkpoints and the finish, `time.now` for the times.
- Football: `world.spawn` for the ball, `area.object_entered` for the goals, `object.number` for the score.
- Tag: `player:distance_to` to see who is close enough, `player:tint` to show who is "it".
- Hide and seek: `player:anchor` while the others hide, `area:players` for the place to play in, `players.status` for who is left.
- Roleplaying: `player.data` for each person's job and points, `area.entered` for shops and houses, `player:banner` for messages.

Calls that a player without mods notices differently say so in their last paragraph. Calls marked `works for: modkit-only` reach only players who have ModdingToolkit.

Many calls return true when they worked. When they didn't, they return false (or nil) and why, as a short text that you can print or show. A mistake in the script, such as a wrong kind of value, is an error instead.

What a game mode makes or changes goes back when the mode ends: timers, connections, colours, spawned things and so on. This counts for a command that works only in that mode too. What your pack makes or changes outside a mode stays until the pack stops. Saved values stay.

A call with a `needs` line wants that permission. Your manifest lists it under `permissions`, and the host ticks it once on their PC. Without both, the pack still loads, the call answers `not allowed`, and the host's log file says which of the two is missing.

An event is something that can happen, such as `players.joined`. When it happens, it is raised: the functions you connected to it run.

Call the methods of a value with `:`, as in `player:banner("Hi")`. Read its facts with `.`, as in `player.name`. Each example can be the whole of `server/main.lua`, with the manifest lines its text asks for.

### print(...: any)
- since: 1.2.0
- works for: host

Writes a line to the game's log file on the host's PC.

The values are joined with spaces, and your pack's id stands in front. The host also reads the line in the console (F6). Use it to see what your script does.

Limits: a line is cut at 500 characters. A pack can write 100 lines at once, then 20 a second; lines over that are dropped.

#### Example

```lua
local count = #players.all()
print("players here:", count)
```

### warn(...: any)
- since: 1.2.0
- works for: host

Writes a warning line to the game's log file on the host's PC.

It works like `print`, and the line stands out as a warning. It doesn't stop your pack.

Limits: the same as for `print`, and both count together.

#### Example

```lua
if #players.all() < 2 then
  warn("this game needs two players")
end
```

### use(name: string) -> table?, string?
- since: 1.2.0
- works for: host

Gives you the module another mod offers, or nil and why.

The manifest must name the module under `uses`, or under `optional` when your pack can do without it. The version number stands there too, so the call takes the name only. Core libraries such as `players` are there already, and asking for one is an error. So is a name that the manifest doesn't list.

What the module's calls do for players without mods is on that mod's own page.

Why it can fail: `hosttools isn't installed`, `hosttools needs the permission … in permissions`, `…: not allowed by the host`. These carry the name of the module or its permission.

#### Example

```lua
-- the manifest lists "hosttools": 1 under "optional"
local hosttools, why = use("hosttools")
if not hosttools then
  print("playing without Host Tools:", why)
end
```

### require(path: string) -> any
- since: 1.0.0
- works for: host

Runs another file of your pack once and gives you what it returned.

Write the path without `.lua`, as in `require("shared/util")`. A file that returns nothing gives `true`. Asking again gives the same value without running the file again. The entry file can't be required, and a required file can't wait at its top.

Limits: files can require each other 8 deep. A circle of files that require each other is an error.

#### Example

```lua
-- shared/util.lua returns { greet = function(name) return "Hi " .. name end }
local util = require("shared/util")
print(util.greet("Sam"))
```

### time.now() -> number
- since: 1.2.0
- works for: host

Returns the time in seconds, which goes on while the game is paused.

Only the difference between two calls means something. Use it to measure how long something took.

#### Example

```lua
local started = time.now()
task.delay(2, function()
  print("seconds passed:", time.now() - started)
end)
```

### modes.register(def: {on_start: function(), on_stop?: function(), id?: string})
- since: 1.2.0
- works for: host

Gives a game mode of your manifest its functions: `on_start` when it begins, `on_stop` when it ends.

Call it at the top of `main.lua`, before the first `task.wait`. The manifest's `modes` list holds each mode's id and name. Leave out `id` when the manifest has one mode. An `id` the manifest doesn't have is an error, and so is any other key.

`on_start` can refuse to start with `return false, "why"`, before its first wait. The mode runs for every player, and only the host's first player or a script can switch it. After a change of map, packs start again, but a running mode doesn't.

Limits: 16 modes per pack.

#### Example

```lua
-- the manifest lists one mode
modes.register{
  on_start = function()
    if world.map ~= "island" then return false, "this one needs the island" end
    players.banner("The round starts")
  end,
  on_stop = function() print("round over") end,
}
```

### modes.all() -> table
- since: 1.2.0
- works for: host

Returns every game mode of the packs that run, as a new list sorted by name.

Each entry is `{id =, name =, pack =, is_running =}`. `id` is the pack's id and the mode's with a colon between them, such as `race:race`. `name` is what the host reads, `pack` is the pack's id, and `is_running` is true for the mode that runs now. No permission is needed. Other packs may not be there while your script loads, so the call is an error then. Use it in a function that runs later.

#### Example

```lua
task.delay(1, function()
  for _, mode in ipairs(modes.all()) do print(mode.id, mode.name, mode.is_running) end
end)
```

### modes.start(id: string) -> boolean, string?
- since: 1.2.0
- works for: everyone
- needs: modes.start

Ends the game mode that runs and starts this one; returns true, or false and why.

`id` is an id as `modes.all` gives it, or the short one: first a mode of your own pack, else one that only one pack has. `true` means that the start is noted. The mode is switched on a moment later, and `modes.ended` says if it didn't start. Your function goes on until it ends or waits, and if your own mode is the one running, it ends like any other.

While a start asked by another pack waits, yours is refused. Your own pack may ask again and change which mode it wants. When the host picks a mode or "None", a start that waits is dropped. The permission is needed for your own modes too, since starting one ends another pack's game. Not while the script loads.

The started mode has only the permissions of its own pack. The host reads who started it in the feed, and the "Game mode" setting follows.

Limits: starts by scripts are at least 2 seconds apart, over all packs; a later one waits.

Players without mods: it's the same as when the host switches a mode. There's no message of its own, so say in `on_start` what begins.

Why it can fail: `not allowed`, `not the host`, `the mode or script has ended`, `still busy, try again in a moment`, `that game mode is running already`, `unknown game mode race`, or a text that says more than one pack has that id.

#### Example

```lua
modes.ended:connect(function(mode)
  print(mode.name .. " is over")
  local ok, why = modes.start("race:race")
  if not ok then print(why) end
end)
```

### modes.stop(text?: string) -> boolean, string?
- since: 1.2.0
- works for: everyone

Ends your pack's running game mode; returns true, or false and why.

The mode ends once the function that called this ends or waits, so the lines after the call still run. Then `on_stop` runs and what the mode changed goes back. The host reads `text` after the mode's name, such as "Race ended: Sam wins". When you call it twice, the first text counts. You can call it from `on_start`, from events, timers and commands of your pack. In `on_stop` it answers false.

Limits: `text` is cut at 300 characters.

Players without mods: they see the mode end. `text` is for the host, so show a banner if everyone should know who won.

Why it can fail: `no game mode of this pack is running`.

#### Example

```lua
-- the manifest lists one mode
modes.register{ on_start = function()
  task.wait(60)
  players.banner("Time is up")
  modes.stop("time is up")
end }
```

### event modes.ended(mode: table, how: string, why?: string)
- since: 1.2.0
- works for: host

A game mode has ended, or didn't start, whether the host or a script started it.

It is raised for the modes of every pack. `mode` is an entry as in `modes.all`, with `is_running` false. `how` says what happened:

| `how` | When | `why` |
|---|---|---|
| `"finished"` | the mode called `modes.stop` | its text, or nil |
| `"refused"` | `on_start` answered false, or the mode isn't there and no other mode runs | the reason |
| `"failed"` | an error in `on_start`, or its pack was stopped for a fault | the reason |
| `"switched"` | the host or a script chose another mode | nil |
| `"stopped"` | the host chose "None" | nil |

It comes after the mode has been undone. So a mode doesn't hear its own end if it connected inside itself; connect at the top of the file. Nothing is raised when the whole session ends, the map changes or the packs are reloaded. For a mode that no pack has, `name` is its id.

#### Example

```lua
modes.ended:connect(function(mode, how, why)
  if how == "failed" then print(mode.name .. " failed: " .. why) end
end)
```

### players.all() -> player[]
- since: 1.2.0
- works for: everyone

Returns every player in the world, as a new list.

Somebody who is still loading isn't in it yet. The host's own players come first, then the others by id.

Players without mods: they are in the list like everyone else.

#### Example

```lua
for _, player in ipairs(players.all()) do
  print(player.id, player.name)
end
```

### players.find(id_or_name: string) -> player?, string?
- since: 1.2.0
- works for: everyone

Returns the player with this id or name, or nil and why.

The id is tried first. Names are compared without regard to capitals. When two players have the name, you get nil and why, so ask by id then. If you already have the player, keep it and check `player.is_valid` instead of looking them up again.

Players without mods: they are found like everyone else.

Why it can fail: `no player called Sam`, `2 players are called Sam`. The texts carry the name you asked for.

#### Example

```lua
local sam, why = players.find("Sam")
if sam then
  sam:banner("Found you")
else
  print(why)
end
```

### players.banner(text: string, options?: {replace?: string}) -> boolean, string?
- since: 1.2.0
- works for: everyone

Shows the game's own banner to everyone; returns true, or false and why.

A banner shows for about 3 seconds. One that comes too soon waits for its turn. With `replace`, a banner of yours that still waits under the same key gets the new text, and the text may repeat. The text can hold colour tags, as `color.text` makes them. A mode's waiting banners are still shown after it ends, and a banner in `on_stop` is shown too.

For one player, use `player:banner`.

When 3 banners wait already, your pack's oldest waiting one is dropped to make room, and the call still returns true. So don't send many at once.

Limits: 200 characters, not counting colour tags; longer text is cut. A banner that is over 200 characters with its colour tags is shown without colours. Over 1,000 bytes with the tags is an error. One banner every 4 seconds, and 3 can wait. The same text again within 10 seconds is refused. `replace` is 1 to 32 characters.

Players without mods: they see the banner.

Why it can fail: `not the host`, `that banner was just shown`, `too many banners are waiting`.

#### Example

```lua
local ok, why = players.banner("The round starts soon", { replace = "round" })
if not ok then print("no banner: " .. why) end
```

### players.status(text: string | nil) -> boolean, string?
- since: 1.2.0
- works for: everyone-less

Keeps a line of text on every player's screen, or takes it away with nil; returns true, or false and why.

Players with ModdingToolkit see a line at the top of the screen that stays until you change it. The line is shown without colours. A player's own line, set with `player:status`, shows instead of this one. When several packs set a line, the newest shows. Another mod that writes in the same place, such as Map Overlay, replaces your line until you change it. Your line goes away when your mode or pack ends.

Put things here that change now and then, such as the score. For a clock, change the text at a few moments ("1 minute left"), not every second.

Limits: 200 characters, not counting colour tags, and 1,000 bytes with them. Longer text is an error, not cut as in a banner. Line breaks become spaces. An empty text is an error.

Players without mods: they see the new text as a banner for 3 seconds each time it changes, and nothing in between. If the text changes faster than banners can be shown, they see the newest one. A player who has only now joined gets their first banner about a second after they appear. With split screen, the players on that PC see it once.

Why it can fail: `not the host`.

#### Example

```lua
players.status("Red 2, Blue 1")
task.delay(30, function()
  players.status(nil)
end)
```

### players.teleport(places: position[], who?: player[]) -> boolean, string?
- since: 1.2.0
- works for: everyone

Moves everyone, or the players in `who`, to the places; returns true, or false and why.

`places` is a list of positions or spawned things. Players take the places in turn. When there are more players than places, the next ones go beside a place. A place without a direction leaves a player facing the way they did. Players who have left are skipped. A player who is listed twice moves once. An empty list of places is an error.

`true` means the moves were asked for; players arrive a moment later. When one move is refused, you get false and why, and the other players are still moved. A place that can't be used is skipped as long as another one is left.

Limits: 64 moves of your pack can wait at once.

Players without mods: they are moved too. Their PC loads the new place a little slower.

Why it can fail: `no position`, `position out of range`, `not the host`, `too many at once`, `not available right now`.

#### Example

```lua
local start = position.new(300, 32, -11)
players.teleport({ start, start:offset(4, 0, 0) })
```

### event players.joined(player: player)
- since: 1.2.0
- works for: everyone

A player has appeared in the world: everyone who is there already, and then each one who joins.

Somebody who joins is loading first, often for 7 to 15 seconds. The event comes when they have their body and can see the world, so you can move them and send banners right away. If the game shows no sign of that, as for somebody who has no body, it comes after 45 seconds. It runs once for each player, not again after they die. The host's first player counts from the start, also while the host's world is still loading. An event of another mod, such as a Map Overlay area, can name a player before this one runs for them: `player.is_valid` is false until then, and calls that act on them answer `player left`.

So one connection is enough for all players. The handler runs once your function pauses or ends. A connection made with `once` runs for the first player only.

Players without mods: it runs for them too.

#### Example

```lua
players.joined:connect(function(player)
  player:banner("Welcome, " .. player.name)
end)
```

### event players.left(player: player)
- since: 1.2.0
- works for: everyone

A player has left the game.

You can still read `player.id` and `player.name`, and use `player.data`. `player.is_valid` is false.

Somebody who leaves while still loading was never counted: neither event runs.

Players without mods: it runs for them too.

#### Example

```lua
players.left:connect(function(player)
  print(player.name .. " left")
end)
```

### event players.died(player: player)
- since: 1.2.0
- works for: everyone

A player has died.

After some deaths, like falling out of the map, the new body is there at once: `players.respawned` then comes right after this, and `is_dead` is already false.

Players without mods: it runs for them too.

#### Example

```lua
players.died:connect(function(player)
  players.banner(player.name .. " is out")
end)
```

### event players.respawned(player: player)
- since: 1.2.0
- works for: everyone

A player has a new body: after they died, after a respawn from the menu, or when a door or a job moves them.

Players without mods: it runs for them too.

#### Example

```lua
players.respawned:connect(function(player)
  player:banner("Welcome back")
end)
```

### event players.seated(player: player)
- since: 1.2.0
- works for: everyone

A player has sat down, such as in a vehicle.

Players without mods: it runs for them too.

#### Example

```lua
players.seated:connect(function(player)
  print(player.name .. " sat down")
end)
```

### event players.unseated(player: player)
- since: 1.2.0
- works for: everyone

A player has got up from their seat.

Moving from seat to seat with `player:drive` doesn't count.

Players without mods: it runs for them too.

#### Example

```lua
players.unseated:connect(function(player)
  print(player.name .. " got up")
end)
```

### class player
- since: 1.0.0

One player in the world, from the time they appear until they leave.

A player prints as `player#<id>`, and `==` tells two players apart. Reading a name a player doesn't have is an error. After they leave, `id`, `name`, `is_host` and `is_on_host_pc` can still be read. `is_valid` is false, and `position`, `body_position` and the `is_` states are nil. Calls that act on them answer `player left`.

A player who joins again is a new player to your script. To remember something about a person, use `player.data`.

### player.id -> string
- since: 1.0.0
- works for: everyone

The player's number in this game, as text.

It changes each time they join. Use it to tell players apart now, and `player.data` to remember them.

Players without mods: they have one like everyone else.

#### Example

```lua
local scores = {}
players.joined:connect(function(player)
  scores[player.id] = 0
end)
```

### player.name -> string
- since: 1.0.0
- works for: everyone

The player's name.

The characters `<` and `>` and control characters are taken out, so a name can't change how a banner looks. A name with nothing left is `Player`.

Players without mods: their name is read like any other.

#### Example

```lua
for _, player in ipairs(players.all()) do
  print(player.name)
end
```

### player.is_host -> boolean
- since: 1.0.0
- works for: everyone

True for the host's first player.

Players without mods: it is false for them, since they joined the game.

#### Example

```lua
players.joined:connect(function(player)
  if player.is_host then player:banner("You are the host") end
end)
```

### player.is_on_host_pc -> boolean
- since: 1.2.0
- works for: everyone

True for a player who plays on the host's PC, split-screen players included.

Players without mods: it is false for them.

#### Example

```lua
for _, player in ipairs(players.all()) do
  if not player.is_on_host_pc then player:banner("Hello from the host") end
end
```

### player.is_valid -> boolean
- since: 1.2.0
- works for: everyone

True while the player is in the world.

Check it when you kept a player for later.

Players without mods: it works the same for them.

#### Example

```lua
local first = players.all()[1]
task.delay(10, function()
  if first.is_valid then first:banner("Still here?") end
end)
```

### player.is_dead -> boolean?
- since: 1.0.0
- works for: everyone

True while the player is dead; nil when the game can't say or they left.

Players without mods: it is read for them too.

#### Example

```lua
for _, player in ipairs(players.all()) do
  if player.is_dead then print(player.name .. " is dead") end
end
```

### player.is_knocked_out -> boolean?
- since: 1.0.0
- works for: everyone

True while the player is knocked out; nil when the game can't say or they left.

Players without mods: it is read for them too.

#### Example

```lua
task.every(5, function()
  for _, player in ipairs(players.all()) do
    if player.is_knocked_out then print(player.name .. " is knocked out") end
  end
end)
```

### player.is_seated -> boolean?
- since: 1.0.0
- works for: everyone

True while the player sits, such as in a vehicle; nil when the game can't say or they left.

Players without mods: it is read for them too.

#### Example

```lua
for _, player in ipairs(players.all()) do
  if not player.is_seated then player:banner("Find a seat") end
end
```

### player.is_in_water -> boolean?
- since: 1.0.0
- works for: everyone

True while the player is in water; nil when the game can't say or they left.

Players without mods: it is read for them too.

#### Example

```lua
task.every(2, function()
  for _, player in ipairs(players.all()) do
    if player.is_in_water then player:banner("You're all wet") end
  end
end)
```

### player.position -> position?
- since: 1.2.0
- works for: everyone

Where the player's feet are and the way they face; nil when they have no body.

It is a new value each time you read it. It doesn't change when the player walks on.

Players without mods: it is read for them too.

#### Example

```lua
local player = players.all()[1]
local here = player.position
if here then print("you stand at", here) end
```

### player.body_position -> position?
- since: 1.2.0
- works for: everyone

Where the middle of the player's body is; nil when they have no body.

It has no direction. Areas count players by this point.

Players without mods: it is read for them too.

#### Example

```lua
local player = players.all()[1]
local middle = player.body_position
if middle then print("height of your middle:", middle.y) end
```

### player.data -> player_data
- since: 1.2.0
- works for: host

The values your pack keeps about this person.

It still works after the player left. See `player_data:get` and `player_data:set`.

#### Example

```lua
players.joined:connect(function(player)
  local wins = player.data:get("wins", 0)
  player:banner("Your wins so far: " .. wins)
end)
```

### player:banner(text: string, options?: {replace?: string}) -> boolean, string?
- since: 1.2.0
- works for: everyone

Shows the game's own banner to this player; returns true, or false and why.

It works like `players.banner`, for one player. With split screen, everyone on that player's PC sees it.

Limits: as for `players.banner`. Each player has their own queue.

Players without mods: they see the banner.

Why it can fail: `not the host`, `player left`, `that banner was just shown`, `too many banners are waiting`.

#### Example

```lua
players.joined:connect(function(player)
  local ok, why = player:banner("You go first")
  if not ok then print(why) end
end)
```

### player:status(text: string | nil) -> boolean, string?
- since: 1.2.0
- works for: everyone-less

Keeps a line of text on this player's screen, or takes it away with nil; returns true, or false and why.

It works like `players.status`, for one player. Their own line shows instead of the line for everyone until you set it to nil.

Limits: 200 characters, not counting colour tags, and 1,000 bytes with them. Longer text is an error, and so is an empty one.

Players without mods: they see a banner each time the text changes.

Why it can fail: `not the host`, `player left`.

#### Example

```lua
players.joined:connect(function(player)
  player:status("Find the flag")
end)
```

### player:teleport(place: position, options?: {done?: function(player: player, ok: boolean, why?: string)}) -> boolean, string?
- since: 1.2.0
- works for: everyone

Moves the player's feet to that position; returns true, or false and why.

If the position has a direction, the player turns that way. `true` means the move was asked for. `done` runs when the game has answered; it isn't called when the call itself returned false. What `done` can report includes `no character`, `dead`, `in a cutscene`, `still seated`, `not in a world`, `not arrived`, `player left` and `a newer move took its place`.

A player is moved once at a time. When another mod is moving them, your move waits for up to 15 seconds.

Limits: 8 moves can wait for one player, and 64 for your pack. A new teleport replaces one of yours that still waits for the same player.

Players without mods: they are moved too. Their PC loads the new place a little slower.

Why it can fail: `no position`, `position out of range`, `not the host`, `player left`, `too many at once`, `still busy, try again in a moment`, `not available right now`.

#### Example

```lua
commands.register{ id = "home", run = function(player)
  local ok, why = player:teleport(position.new(300, 32, -11))
  if not ok then return false, why end
end }
```

### player:respawn(place?: position, options?: {done?: function(player: player, ok: boolean, why?: string)}) -> boolean, string?
- since: 1.2.0
- works for: everyone
- needs: players.control

Gives the player a new body, at the position or where the game puts them; returns true, or false and why.

Without a position, the game chooses where they appear. `done` runs when the game has answered. It can also report `respawn not allowed`.

Limits: once a second per player.

Players without mods: they respawn like everyone else.

Why it can fail: `not allowed`, `not the host`, `player left`, `no position`, `position out of range`, `too soon`, `too many at once`, `still busy, try again in a moment`, `not available right now`.

#### Example

```lua
commands.register{ id = "restart", run = function(player)
  local ok, why = player:respawn(position.new(300, 32, -11))
  if not ok then return false, why end
end }
```

### player:anchor(place?: position) -> boolean, string?
- since: 1.2.0
- works for: everyone
- needs: players.control

Holds the player so that they can't walk off; returns true, or false and why.

With a position, they are moved there first. With no position, or nil, they are held where they are once they stand still. After 5 seconds at most, the hold takes the place where the player is then, even if they are still moving. A player in a vehicle is held together with the vehicle. If something pushes them away, they are brought back a moment later. If they end up more than 15 metres away, that becomes their new place. The hold ends with your mode, or with `player:release`.

After a minute, the host reads in the feed that your pack still holds players.

Players without mods: they are held the same way.

Why it can fail: `not allowed`, `not the host`, `player left`, `position out of range`, `the mode or script has ended`, `too many at once`, `seated`, `not available right now`.

#### Example

```lua
players.joined:connect(function(player)
  local ok, why = player:anchor()
  if not ok then print("not held: " .. why) end
  task.delay(3, function() player:release() end)
end)
```

### player:release() -> boolean, string?
- since: 1.2.0
- works for: everyone

Ends your pack's hold on the player; returns true, or false and why.

It returns true also when your pack didn't hold them. Another pack's hold stays.

Players without mods: they can walk again.

Why it can fail: `not the host`, `player left`.

#### Example

```lua
commands.register{ id = "free", run = function(player)
  local ok, why = player:release()
  if not ok then return false, why end
end }
```

### player:drive(kind: string, place?: position, options?: {done?: function(player: player, ok: boolean, why?: string)}) -> boolean, string?
- since: 1.2.0
- works for: everyone
- needs: players.control, world.spawn

Makes a vehicle and puts the player at its wheel; returns true, or false and why.

`kind` is a vehicle from [Kinds you can spawn](spawn-ids.md), such as `"golf_cart"`. Another kind is an error. Without a position, the vehicle appears where the player is. The place can also be a spawned thing; if that thing is gone, you get `no position`. With several players sent to one place, the vehicles stand beside each other. To a place far away it can take some seconds, and a dead player gets the vehicle once they have a body again.

A player has one vehicle of your pack from this call: the earlier one goes. So does a vehicle from `world.spawn` that they are driving at that moment. The vehicle counts as something your pack spawned, and goes when your mode ends. Someone who sits in it keeps it until they get out.

`done` runs when the player sits, or with false and the reason, such as `blocked`, `gone` or `seat taken`.

Limits: the vehicle counts toward your pack's 32 vehicles and 150 things, and toward 48 and 300 for all packs.

Players without mods: they are put into the vehicle and can drive it.

Why it can fail: `not allowed`, `not the host`, `player left`, `the mode or script has ended`, `not in this game version`, `no position`, `position out of range`, `too many at once`, `still busy, try again in a moment`, `not available right now`.

#### Example

```lua
commands.register{ id = "cart", run = function(player)
  local ok, why = player:drive("golf_cart")
  if not ok then return false, why end
end }
```

### player:set_camera(mode: string, a?: position | object | player, b?: position | object) -> boolean, string?
- since: 1.2.0
- works for: everyone
- needs: players.control

Changes where the player looks from; returns true, or false and why.

`set_camera("fixed", from, at)` puts the camera at `from`, looking at `at`. Each can be a position or a spawned thing. `set_camera("player", other)` makes the camera follow another player. `set_camera("player")` without one gives the player their own view back.

After a respawn, or after getting in or out of a seat, your view is set again. It ends with your mode. When several packs set a view, the newest shows.

Limits: `from` and `at` must be at least 0.1 metres apart. A pack can use 5 different places a second.

Players without mods: their view changes the same way.

Why it can fail: `not allowed`, `not the host`, `player left`, `no position`, `position out of range`, `the mode or script has ended`, `too fast`, `not available right now`.

#### Example

```lua
commands.register{ id = "overview", run = function(player)
  local spot = position.new(300, 32, -11)
  player:set_camera("fixed", spot:offset(0, 20, -20), spot)
  task.delay(5, function() player:set_camera("player") end)
end }
```

### player:free_spots(count: number) -> table?, string?
- since: 1.2.0
- works for: host

Returns a list of free positions near the player, or nil and why.

`count` is a whole number from 1 to 16. The list can be shorter than you asked for, or empty, when there isn't room. The positions have no direction. Use them to put players or things beside someone.

Limits: 16 positions. A pack can search 4 times in a row, then once a second.

Why it can fail: `player left`, `dead`, `no position`, `seated`, `in water`, `too soon`, `not available right now`.

#### Example

```lua
local player = players.all()[1]
local spots, why = player:free_spots(3)
if not spots then
  print("no room: " .. why)
else
  print("free positions found:", #spots)
end
```

### player:tint(color: color | nil) -> boolean, string?
- since: 1.2.0
- works for: everyone

Colours the player's body, or takes your colour away with nil; returns true, or false and why.

Use a colour such as `color.red`, or make one with `color.rgb`. Your colour goes when your mode ends.

Players without mods: they see the colours too.

Why it can fail: `not the host`, `player left`, `the mode or script has ended`, `not available right now`.

#### Example

```lua
players.joined:connect(function(player)
  player:tint(color.blue)
  task.delay(10, function() player:tint(nil) end)
end)
```

### player:hide_outfit() -> boolean, string?
- since: 1.2.0
- works for: everyone

Takes the player's clothes off for now; returns true, or false and why.

Their saved outfit doesn't change. The clothes come back with `player:show_outfit`, or when your mode ends.

Players without mods: they see the clothes come off.

Why it can fail: `not the host`, `player left`, `the mode or script has ended`, `not available right now`.

#### Example

```lua
players.joined:connect(function(player)
  local ok, why = player:hide_outfit()
  if not ok then print(why) end
  task.delay(10, function() player:show_outfit() end)
end)
```

### player:show_outfit() -> boolean, string?
- since: 1.2.0
- works for: everyone

Gives the player their clothes back; returns true, or false and why.

It ends what `player:hide_outfit` did in your mode or script. If another mode or pack hid the outfit too, it stays hidden until that one ends.

Players without mods: they see the clothes go back on.

Why it can fail: `not the host`, `player left`, `the mode or script has ended`, `not available right now`.

#### Example

```lua
commands.register{ id = "dress", run = function(player)
  local ok, why = player:show_outfit()
  if not ok then return false, why end
end }
```

### player:shake(seconds: number, strength: number) -> boolean, string?
- since: 1.1.0
- works for: everyone
- needs: players.control

Shakes the player's camera for a moment; returns true, or false and why.

It ends by itself, and shakes don't add up.

Limits: `seconds` is kept between 0.1 and 5, and `strength` between 0 and 0.5.

Players without mods: their camera shakes too.

Why it can fail: `not allowed`, `not the host`, `player left`, `not available right now`.

#### Example

```lua
players.died:connect(function()
  for _, player in ipairs(players.all()) do
    local ok, why = player:shake(1, 0.2)
    if not ok then print("no shake: " .. why) end
  end
end)
```

### player:has_permission(name: string) -> boolean
- since: 1.2.0
- works for: host

True only when the host has given this player that permission.

These are the permissions a player has under the host's rules, not the ones your pack asks for. The name is 1 to 64 characters of a-z, 0-9, `_`, `.` and `-`. For a player who left it is false.

Limits: a pack can ask about 32 different names; further new ones are false.

#### Example

```lua
for _, player in ipairs(players.all()) do
  if player:has_permission("mymod.admin.manage") then print(player.name .. " may") end
end
```

### player:distance_to(target: position | player | object) -> number
- since: 1.2.0
- works for: everyone

Returns how far the player's feet are from the target, in metres.

When the player or the target has no place, for example because it's gone, the answer is `math.huge`.

Players without mods: it works the same for them.

#### Example

```lua
local spot = position.new(300, 32, -11)
for _, player in ipairs(players.all()) do
  if player:distance_to(spot) < 10 then player:banner("You're close") end
end
```

### event player.died()
- since: 1.2.0
- works for: everyone

This player has died.

After some deaths, like falling out of the map, the new body is there at once: `player.respawned` then comes right after this, and `is_dead` is already false.

Players without mods: it runs for them too.

#### Example

```lua
players.joined:connect(function(player)
  player.died:connect(function() print(player.name .. " died") end)
end)
```

### event player.left()
- since: 1.2.0
- works for: everyone

This player has left the game.

Players without mods: it runs for them too.

#### Example

```lua
players.joined:connect(function(player)
  player.left:once(function() print(player.name .. " is gone") end)
end)
```

### event player.respawned()
- since: 1.2.0
- works for: everyone

This player has a new body: after they died, after a respawn from the menu, or when a door or a job moves them.

Players without mods: it runs for them too.

#### Example

```lua
players.joined:connect(function(player)
  player.respawned:connect(function() player:banner("Try again") end)
end)
```

### event player.seated()
- since: 1.2.0
- works for: everyone

This player has sat down.

Players without mods: it runs for them too.

#### Example

```lua
players.joined:connect(function(player)
  player.seated:connect(function() print(player.name .. " sat down") end)
end)
```

### event player.unseated()
- since: 1.2.0
- works for: everyone

This player has got up from their seat.

Players without mods: it runs for them too.

#### Example

```lua
players.joined:connect(function(player)
  player.unseated:connect(function() print(player.name .. " got up") end)
end)
```

### class player_data
- since: 1.2.0

The values your pack keeps about one person, saved with the world on the host's PC.

You get it from `player.data`. It belongs to the person, not to one visit: when they come back, their values are there. Each player on a split screen has their own. A value can be text, a number, true or false, a table, a position or a colour.

The host's saved file for your pack doesn't hold names. It keeps a code made from the account, and the day the person was last there, so it does say who has played in the world. For a joined player this works only when the game gives the host their Steam or Epic account. Anyone else, such as a player who joined by IP address, isn't recognised when they come back, and in the arcade nothing is saved. Those values last until the pack stops; `ws reload` clears them. `player_data.is_saved` tells you which it is. Saving for a joined player with such an account hasn't been tried in a game yet.

### player_data:get(name: string, default?: any) -> any
- since: 1.2.0
- works for: host

Returns the value saved under `name`, or `default` when there is none.

Without `default` you get nil. You get a copy: changing a table you got doesn't save it, so call `set` again.

#### Example

```lua
players.joined:connect(function(player)
  local visits = player.data:get("visits", 0) + 1
  player.data:set("visits", visits)
  player:banner("Visit number " .. visits)
end)
```

### player_data:set(name: string, value: any) -> boolean, string?
- since: 1.2.0
- works for: host

Saves a value under `name`; returns true, or false and why.

Setting nil is an error; use `player.data:remove`. A value that can't be saved, such as a function, is an error too.

Limits: `name` is 1 to 100 characters. About 262,000 characters for one person, 8 million for your whole pack in a world. Tables can be 8 deep. At 80 percent the host gets a warning.

Why it can fail: `too much data`.

#### Example

```lua
players.joined:connect(function(player)
  local ok, why = player.data:set("seen", true)
  if not ok then print("not saved: " .. why) end
end)
```

### player_data:remove(name: string) -> boolean
- since: 1.2.0
- works for: host

Deletes the value under `name`; returns true if there was one.

#### Example

```lua
commands.register{ id = "forget", run = function(player)
  player.data:remove("visits")
end }
```

### player_data.is_saved -> boolean
- since: 1.2.0
- works for: host

True when this person's values are kept after the world is closed.

For a joined player it is true only when the game gives the host their Steam or Epic account, so it is false for a player who joined by IP address. In the arcade it is false for everybody.

#### Example

```lua
players.joined:connect(function(player)
  if not player.data.is_saved then player:banner("Your score won't be saved") end
end)
```

### areas.circle(place: position, radius: number, options?: {height?: number}) -> area?, string?
- since: 1.2.0
- works for: everyone

Makes a round area around a place and returns it, or nil and why.

`place` is the middle of the circle. Without `height` the area reaches from far below to far above. With `height` it starts at the height of `place` and goes that far up.

An area is invisible. It only tells your script who and what is inside, so spawn something there if players should see where it is. An area made in a mode goes away when the mode ends.

An area counts a player by the middle of their body. To ask about the feet, use `area:contains(player.position)`.

A `radius` or `height` outside its limits is an error.

Limits: `radius` is 0.5 to 2,000 metres and `height` 0.5 to 4,000. 128 areas per pack, circles and boxes together.

Players without mods: they see nothing of the area itself, and it counts them like everyone else.

Why it can fail: `not the host`, `no position`, `position out of range`, `too many at once`, `the mode or script has ended`.

#### Example

```lua
local ring, why = areas.circle(position.new(300, 32, -11), 8)
if not ring then warn("no ring: " .. why) return end
players.banner("Players in the ring: " .. #ring:players())
```

### areas.box(place: position, width: number, height: number, depth: number) -> area?, string?
- since: 1.2.0
- works for: everyone

Makes a box-shaped area that stands on a place and returns it, or nil and why.

`place` is the middle of the floor of the box. The box reaches `height` metres up from there. If `place` has a direction, the box is turned that way: `depth` runs along the direction and `width` across it. Without one, `width` runs along x and `depth` along z.

In every other way it behaves like an area from `areas.circle`.

A size outside its limits is an error.

Limits: `width`, `height` and `depth` are each 0.5 to 4,000 metres. 128 areas per pack, circles and boxes together.

Players without mods: they see nothing of the area itself, and it counts them like everyone else.

Why it can fail: `not the host`, `no position`, `position out of range`, `too many at once`, `the mode or script has ended`.

#### Example

```lua
local room, why = areas.box(position.new(300, 32, -11, 45), 8, 4, 12)
if not room then warn("no room: " .. why) return end
players.banner("Players in the room: " .. #room:players())
```

### class area
- since: 1.1.0

A circle or a box in the world, made by `areas.circle` or `areas.box`.

An area prints as `area#<n>`, counted per pack, and `==` tells two areas apart. Methods are called with `:`. Reading a name that an area doesn't have is an error.

### area:contains(target: player | position | object) -> boolean
- since: 1.2.0
- works for: everyone

Whether this player, place or thing is inside the area right now.

A player counts by the middle of their body, a thing by one point, its `object.position`, and a position as it is. The answer is about this moment: a thing that a player holds counts too.

False for nil, for a dead player, one without a body or one who left, for a thing that isn't there, and after the area was removed.

A player in a seat counts by their hips, so a box on a road holds the people in cars. A vehicle counts by its own position, which can be right at road level, so let a box for vehicles start a little below the road.

Players without mods: it answers about them like about everyone else.

#### Example

```lua
local ring = areas.circle(position.new(300, 32, -11), 8)
if not ring then return end
for _, player in ipairs(players.all()) do
  if ring:contains(player) then player:banner("You're in the ring") end
end
```

### area:players() -> player[]
- since: 1.1.0
- works for: everyone

A list of the players inside the area right now, in the order of `players.all()`.

It is worked out when you call it. Dead players aren't in it, and a removed area has nobody.

Players without mods: they are in the list like everyone else.

#### Example

```lua
local ring = areas.circle(position.new(300, 32, -11), 8)
if not ring then return end
task.every(5, function()
  players.banner("Players in the ring: " .. #ring:players())
end)
```

### area:remove()
- since: 1.1.0
- works for: host

Removes the area, without any events.

Calling it again does nothing. An event that was already waiting when you removed the area still arrives.

#### Example

```lua
local ring = areas.circle(position.new(300, 32, -11), 8)
if not ring then return end
task.delay(30, function() ring:remove() end)
```

### area.is_valid -> boolean
- since: 1.2.0
- works for: host

False once the area was removed, or its mode or script ended.

#### Example

```lua
local ring = areas.circle(position.new(300, 32, -11), 8)
if not ring then return end
ring:remove()
print("still there:", ring.is_valid)
```

### event area.entered(player: player)
- since: 1.2.0
- works for: everyone

A player came into this area.

The host looks ten times a second. A player who is already inside when the area is made raises it on the first look, if you connect right away. A player is inside only with a body and while not dead.

A player who crossed the area between two looks raises `entered` and then `left`, so they may be out again while your function runs. A teleport or a respawn doesn't count as crossing. A pack with too much waiting misses events. `area:players()` is always right.

Players without mods: it works the same for them.

#### Example

```lua
local ring = areas.circle(position.new(300, 32, -11), 10)
if not ring then return end
ring.entered:connect(function(player)
  player:banner("You're in the ring")
end)
```

### event area.left(player: player)
- since: 1.2.0
- works for: everyone

A player who was inside this area is no longer in it.

That happens when they go out, die inside it, or leave the game while inside. For a player who left the game, `id` and `name` still work. Removing the area raises nothing. A pack with too much waiting misses events.

Players without mods: it works the same for them.

#### Example

```lua
local ring = areas.circle(position.new(300, 32, -11), 10)
if not ring then return end
ring.left:connect(function(player)
  players.banner(player.name .. " left the ring")
end)
```

### event area.object_entered(object: object, by?: player)
- since: 1.2.0
- works for: everyone

A prop or number board that your pack spawned has come into this area.

What counts is one point, the thing's `object.position`. For a ball that is its centre point. A ball that only touches the edge isn't inside yet, so make a goal a little deeper than it looks. A thing that a player holds isn't counted until they let go of it. Vehicles are never counted.

`by` is the player who held the thing within the last 10 seconds, for example to carry or throw it in. It is nil when nobody did, also for a ball that was only kicked or pushed.

Things that your pack didn't spawn raise nothing. A thing moved into the area with `object:teleport` does, and so does one spawned inside it. A thing that already lay there when you connected does not.

Players without mods: it works the same for what they throw, push or kick.

#### Example

```lua
local goal = areas.box(position.new(300, 32, -11), 7, 6, 6)
if not goal then return end
goal.object_entered:connect(function(object, by)
  players.banner((by and by.name or "Nobody") .. " scored!")
  task.wait(3)
  object:teleport(position.new(300, 32, -30))
end)
world.spawn("football_large", position.new(300, 32, -30), { respawn = true })
```

### event area.object_left(object: object)
- since: 1.2.0
- works for: everyone

A prop or number board that was inside this area has gone out of it.

It counts the same things as `area.object_entered`, by the same point. Picking a thing up inside the area changes nothing; it leaves when it is carried out. A thing that is removed or lost raises nothing here: `object.gone` tells you that.

Players without mods: it works the same for what they carry, push or kick out.

#### Example

```lua
local pen = areas.box(position.new(300, 32, -11), 7, 6, 6)
if not pen then return end
pen.object_left:connect(function(object)
  players.banner("The " .. object.kind .. " got out!")
end)
local ball = world.spawn("football_large", position.new(300, 32, -30))
```

### world.spawn(kind: string, place: position, options?: {anchored?: boolean, respawn?: boolean, done?: function(object: object, ok: boolean, why?: string)}) -> object?, string?
- since: 1.2.0
- works for: everyone
- needs: world.spawn

Puts a prop, vehicle or number board into the world and returns it as an object, or nil and why.

`kind` is a name from [Kinds you can spawn](spawn-ids.md), such as `"flag"`. A name that doesn't exist is an error that suggests the nearest one. `place` is a position; if it has a direction, the thing faces that way.

The thing appears a moment after the call. Until then `is_valid` is false. `done` runs once it is there, or with `false` and the reason when it didn't work.

- `anchored = true`: nobody can push it or carry it away. Vehicles can't be anchored.
- `respawn = true`: it comes back when the game takes it away. The game does that to things that no player is near. It waits while somebody stands on its place or that part of the map isn't loaded. You keep the same object. While it is away, `is_valid` is false and `position` is nil. It comes back where you spawned it, and `done` only reports that it arrived.

An anchored thing can still be taken away by the game, so a flag for a race needs both. What a mode spawned goes when the mode ends. `object:remove()` takes a thing away earlier.

Limits: 150 things per pack, at most 32 of them vehicles. For all packs together it is 300 and 48. 32 things at once, then 10 a second. A joined player's commands can have 8 things of a pack in the world.

Players without mods: they see the thing and can touch, carry and drive it like any other in the game.

Why it can fail: `not allowed`, `not the host`, `no position`, `position out of range`, `vehicles can't be anchored`, `too many at once`, `too soon`, `still busy, try again in a moment`, `not in this game version`, `not available right now`, `the mode or script has ended`. `done` can get `blocked` (something is in the way) or `the game didn't do it`.

#### Example

```lua
local flag, why = world.spawn("flag", position.new(300, 32, -11), { anchored = true, respawn = true })
if not flag then warn("no flag: " .. why) end
```

### world.objects() -> object[]
- since: 1.1.0
- works for: host

Lists the things your pack spawned that are in the world now, oldest first.

Another pack's things are never in it. A thing that is still on its way, or away until it comes back, isn't in it either.

#### Example

```lua
world.spawn("flag", position.new(300, 32, -11))
task.delay(2, function()
  for _, thing in ipairs(world.objects()) do print(thing.kind) end
end)
```

### world.kinds(filter?: string) -> {kind: string, is_vehicle: boolean, group: string, label: string}[]
- since: 1.2.0
- works for: host

Lists what can be spawned in this game version, sorted by kind.

`kind` is the name that `world.spawn` takes. `is_vehicle` is true for a vehicle. `group` and `label` describe it. With `filter`, you only get kinds whose name contains that text.

#### Example

```lua
for _, row in ipairs(world.kinds("ball")) do
  print(row.kind, row.label)
end
```

### world.hour -> number?
- since: 1.2.0
- works for: host

The hour of the game's day, from 0 up to 24, or nil where there's no clock.

6 is sunrise in the game's terms and 18 is evening. The clock goes on by itself.

#### Example

```lua
local hour = world.hour
if hour and hour >= 18 then print("it's evening") end
```

### world.weather -> string?
- since: 1.2.0
- works for: host

The name of the weather now, or nil where there's none to read.

The names are those of `world.weathers()`.

#### Example

```lua
local now = world.weather
print("weather now:", now or "none")
```

### world.set_hour(hour: number | nil, options?: {keep?: boolean}) -> boolean, string?
- since: 1.2.0
- works for: everyone
- needs: world.weather

Sets the hour of the game's day for everybody; returns true, or false and why.

`hour` is from 0 up to, not including, 24. Anything else is an error.

What a mode changes goes back by itself when the mode ends, unless the clock was changed by someone else since. `keep = true` leaves your hour in place. `world.set_hour(nil)` puts your mode's change back right away. Outside a mode nothing is put back. While a mode holds a change, the game saves the hour from before it.

Turning the clock back never starts a new day. A new day starts as it does in the game: when the clock passes midnight, by itself or because you set an hour from 0:00 to 6:00 while it was between 6:00 and midnight, or when everybody sleeps. A new day resets daily missions and completes "come back tomorrow" mission steps for everybody.

Players without mods: they see the new time of day.

Why it can fail: `not allowed`, `not the host`, `the mode or script has ended`, `not available right now`, `the game didn't do it` (the clock didn't take it, as when another mod holds the time).

#### Example

```lua
local ok, why = world.set_hour(20)
if not ok then warn("the hour stays: " .. why) end
```

### world.set_weather(id: string | nil, options?: {keep?: boolean}) -> boolean, string?
- since: 1.2.0
- works for: everyone
- needs: world.weather

Changes the weather for everybody; returns true, or false and why.

`id` is one of `world.weathers()`. A name that isn't there is an error that suggests the nearest one. The game goes on changing the weather by itself later.

What a mode changes goes back by itself when the mode ends, unless the weather was changed by someone else since. `keep = true` leaves your weather in place. `world.set_weather(nil)` puts your mode's change back right away. Outside a mode nothing is put back.

On PC Game Pass, a weather held by HostTools answers true and is put back within half a second.

Players without mods: they see the new weather.

Why it can fail: `not allowed`, `not the host`, `the mode or script has ended`, `not available right now`, `the game didn't do it` (another mod holds the weather).

#### Example

```lua
local ids = world.weathers()
local ok, why = world.set_weather(ids[1])
if not ok then warn("the weather stays: " .. why) end
```

### world.weathers() -> table
- since: 1.1.0
- works for: host

Lists the names of this game version's weathers, in the game's order.

The names come from the game, so look one up here instead of guessing it. The list is empty where there's no weather.

#### Example

```lua
for _, id in ipairs(world.weathers()) do
  print(id)
end
```

### world.is_cheats_on -> boolean
- since: 1.2.0
- works for: host

Whether cheats are on in the game right now.

#### Example

```lua
if not world.is_cheats_on then
  print("cheats are off")
end
```

### world.map -> string
- since: 1.2.0
- works for: host

Which map is loaded: `island`, `space`, `arcade_lobby`, `arcade` or `other`.

It needs no permission and can be read at the top of the file.

#### Example

```lua
if world.map ~= "island" then
  print("this game is made for the island")
end
```

### class object
- since: 1.1.0

One thing that your pack spawned: a prop, a vehicle or a number board.

An object prints as `object#<n>`, counted per pack, and `==` tells two apart. Methods are called with `:`. Reading a name that an object doesn't have is an error.

### object.id -> string
- since: 1.2.0
- works for: host

A text that stands for this one thing, such as a key in a table.

No other thing gets the same one, also after `ws reload`. It means nothing after the game is restarted, so don't save it.

#### Example

```lua
local scores = {}
local flag = world.spawn("flag", position.new(300, 32, -11))
if flag then scores[flag.id] = 0 end
```

### object.number -> number
- since: 1.2.0
- works for: everyone
- set: everyone

The number that a number board shows.

Only the `number_board_...` kinds have one. Reading or setting it on anything else, or on a board that is gone, is an error. It starts at 0. Set a whole number; nil sets 0. A fraction or a text is an error.

Limits: a board shows -128 to 127. A number beyond that shows as the nearest end, the script still reads what it set, and the log says so once per line. The board changes at most 5 times a second and shows the newest number.

Players without mods: they see the number, also when they join later.

#### Example

```lua
local board = world.spawn("number_board_red", position.new(300, 32, -11))
if board then board.number = 3 end
```

### object.is_valid -> boolean
- since: 1.2.0
- works for: host

Whether the thing is in the world now.

False until it has arrived, while it is away before it comes back, and after it is gone.

#### Example

```lua
local flag = world.spawn("flag", position.new(300, 32, -11))
task.wait(2)
if flag and flag.is_valid then print("the flag is there") end
```

### object.position -> position?
- since: 1.2.0
- works for: host

Where the thing is now and which way it faces, or nil when it isn't valid.

It is a copy of that moment and doesn't move with the thing. For up to a tenth of a second after the game took a thing it is nil while `is_valid` still says true.

#### Example

```lua
local ball = world.spawn("beach_ball", position.new(300, 32, -11))
task.wait(2)
if ball and ball.position then print("the ball is at", ball.position) end
```

### object.kind -> string
- since: 1.1.0
- works for: host

What the thing is: the kind `world.spawn` made it from.

It stays readable after the thing is gone.

#### Example

```lua
local cart = world.spawn("golf_cart", position.new(300, 32, -11))
if cart then print("made a " .. cart.kind) end
```

### object.is_vehicle -> boolean
- since: 1.1.0
- works for: host

True for a vehicle, false for a prop or a number board.

It stays readable after the thing is gone.

#### Example

```lua
local cart = world.spawn("golf_cart", position.new(300, 32, -11))
if cart and cart.is_vehicle then print("you can drive it") end
```

### object:teleport(place: position) -> boolean, string?
- since: 1.2.0
- works for: everyone
- needs: world.spawn

Moves the thing to another place at once; returns true, or false and why.

If the position has a direction, the thing turns that way, otherwise it keeps its own. It doesn't pass through what lies between the two places, so an area on the way doesn't notice it. A vehicle is made anew at the new place: damage, a hitched trailer and what lay on it don't come along. A thing with `respawn = true` still comes back where you spawned it.

Limits: 16 moves a second per pack. Moving a vehicle counts as spawning one instead.

Players without mods: they see the thing at its new place.

Why it can fail: `not allowed`, `it's gone`, `still busy, try again in a moment`, `no position`, `position out of range`, `too soon`, `the mode or script has ended`, `blocked` (it stays where it was), `the game didn't do it`.

#### Example

```lua
local start = position.new(300, 32, -11)
local ball = world.spawn("football_large", start)
task.wait(2)
if ball and ball.is_valid then
  local ok, why = ball:teleport(start)
  if not ok then warn("the ball stays where it is: " .. why) end
end
```

### object:anchor() -> boolean, string?
- since: 1.2.0
- works for: everyone
- needs: world.spawn

Holds a prop where it is, so that it can't be pushed or dragged; returns true, or false and why.

It answers true when the prop is anchored already. A number board always stands where it is, so it answers true and nothing changes. Vehicles can't be anchored.

Players without mods: they can't move it either.

Why it can fail: `not allowed`, `it's gone`, `vehicles can't be anchored`, `still busy, try again in a moment`, `the game didn't do it`.

#### Example

```lua
local ball = world.spawn("beach_ball", position.new(300, 32, -11))
task.wait(2)
if ball and ball.is_valid then ball:anchor() end
```

### object:release() -> boolean, string?
- since: 1.2.0
- works for: everyone
- needs: world.spawn

Lets an anchored prop go, so that it can be pushed again; returns true, or false and why.

It answers true when the prop is loose already. A number board always stands where it is, so it answers true and nothing changes. Vehicles are never anchored.

Players without mods: they can push and carry it again.

Why it can fail: `not allowed`, `it's gone`, `vehicles can't be anchored`, `still busy, try again in a moment`, `the game didn't do it`.

#### Example

```lua
local flag = world.spawn("flag", position.new(300, 32, -11), { anchored = true })
task.wait(2)
if flag and flag.is_valid then flag:release() end
```

### object:remove()
- since: 1.2.0
- works for: everyone

Takes the thing out of the world.

It returns nothing and needs no permission. Calling it again does nothing. For your script the thing is gone at once. A vehicle that somebody sits in leaves the world once it is empty. A thing removed before it arrived never appears, and its `done` doesn't run.

Players without mods: the thing disappears for them too.

#### Example

```lua
local flag = world.spawn("flag", position.new(300, 32, -11))
task.delay(10, function()
  if flag then flag:remove() end
end)
```

### object:distance_to(target: position | player | object) -> number
- since: 1.2.0
- works for: host

How far the thing is from a position, player or object, in metres.

Height counts too. A player is measured from their feet. The answer is `math.huge` when one of the two has no place, for example a thing that is gone.

#### Example

```lua
local flag = world.spawn("flag", position.new(300, 32, -11))
task.wait(2)
for _, player in ipairs(players.all()) do
  if flag and flag:distance_to(player) < 5 then player:banner("You're at the flag") end
end
```

### event object.gone(why: string)
- since: 1.2.0
- works for: host

This thing is gone for good.

`why` is one of:

- `removed`: your script called `object:remove()`.
- `stopped`: the mode or script that spawned it ended. Only functions connected outside that mode or script hear it.
- `lost`: the game took it: its part of the map unloaded, it broke, it fell in water or a wand ate it.
- `replaced`: it was a vehicle, and `player:drive` gave its driver another one. A vehicle from `player:drive` also goes this way when its player gets another one or leaves the game.

A thing with `respawn = true` comes back instead of being `lost` or `replaced`, so only `removed` and `stopped` happen to it. When the game couldn't make the thing at all, nothing is raised; `done` tells you that. The game is looked at ten times a second, so `lost` can be that late.

#### Example

```lua
local flag = world.spawn("flag", position.new(300, 32, -11))
if flag then
  flag.gone:connect(function(why) print("the flag is gone: " .. why) end)
  task.delay(5, function() flag:remove() end)
end
```

### position.new(x: number, y: number, z: number, yaw?: number) -> position
- since: 1.2.0
- works for: host

Makes a position: a place in the world, with or without a direction.

A position has the fields `.x`, `.y`, `.z` and `.yaw`. `x` and `z` run across the ground and `y` is the height, all in metres. `yaw` is the direction in degrees, clockwise seen from above: 0 faces towards growing `z`, 90 towards growing `x`. Without a direction, `.yaw` is nil.

A position can't be changed; make a new one. `==` compares the numbers and the direction. As table keys, two positions are two keys even when they are equal. `print` shows one as `(300.0, 32.0, -11.0)`.

Limits: a call that uses a place only takes one with `x`, `y` and `z` from -1,990 to 1,990, and otherwise answers `position out of range`.

#### Example

```lua
local spot = position.new(300, 32, -11, 90)
print(spot, spot.x, spot.y, spot.z, spot.yaw)
```

### position:offset(x: number, y: number, z: number) -> position
- since: 1.2.0
- works for: host

A new position moved by `x`, `y` and `z` metres along the world's axes.

The direction stays as it was, or stays missing. The old position doesn't change.

#### Example

```lua
local spot = position.new(300, 32, -11)
local above = spot:offset(0, 3, 0)
print(above)
```

### position:facing(yaw: number) -> position
- since: 1.2.0
- works for: host

The same place, facing the direction `yaw` in degrees.

#### Example

```lua
local spot = position.new(300, 32, -11)
local east = spot:facing(90)
print(east.yaw)
```

### position:forward(metres: number) -> position
- since: 1.2.0
- works for: host

The position that many metres ahead in the direction it faces.

The height and direction stay. A negative number goes back. A position without a direction is an error; use `position:facing` first.

#### Example

```lua
local spot = position.new(300, 32, -11, 90)
local ahead = spot:forward(5)
print(ahead)
```

### position:right(metres: number) -> position
- since: 1.2.0
- works for: host

The position that many metres to the right of the direction it faces.

The height and direction stay. A negative number goes left. A position without a direction is an error; use `position:facing` first.

#### Example

```lua
local spot = position.new(300, 32, -11, 0)
local beside = spot:right(2)
print(beside)
```

### position:distance_to(target: position | player | object) -> number
- since: 1.2.0
- works for: host

How far it is from here to a position, player or object, in metres.

Height counts too, the direction doesn't. A player is measured from their feet. The answer is `math.huge` when the target has no place.

#### Example

```lua
local spot = position.new(300, 32, -11)
for _, player in ipairs(players.all()) do
  print(player.name, spot:distance_to(player))
end
```

### color.rgb(r: number, g: number, b: number) -> color
- since: 1.2.0
- works for: host

Makes a colour from its red, green and blue parts, each from 0 to 1.

A number outside 0 to 1 is an error. Divide a value up to 255 by 255. A colour has the fields `.r`, `.g` and `.b`, also from 0 to 1. They are rounded to steps of 1/255, so 0.5 reads as about 0.502. It can't be changed. `==` compares two colours, equal colours are the same table key, and `print` shows one as `#rrggbb`.

Twelve colours are ready to use: `color.red`, `color.orange`, `color.yellow`, `color.green`, `color.cyan`, `color.blue`, `color.purple`, `color.pink`, `color.brown`, `color.white`, `color.gray` and `color.black`.

#### Example

```lua
local violet = color.rgb(0.5, 0.2, 1)
print(violet, violet.r, violet.g, violet.b)
```

### color.from_string(text: string) -> color?, string?
- since: 1.2.0
- works for: host

Reads a colour from a text that somebody typed, or returns nil and why.

The text is one of the twelve names of `color.rgb` (`grey` works too) or six hex digits such as `#ff8800`, with or without `#`. Capital letters and spaces around the text don't matter. Anything that isn't a text is an error.

Why it can fail: `not a color name or #rrggbb`.

#### Example

```lua
local chosen, why = color.from_string("orange")
if chosen then print(chosen) else warn(why) end
```

### color.text(color: color, text: string | number) -> string
- since: 1.2.0
- works for: host

The text marked so that banners and status lines show it in that colour.

The characters `<` and `>` are taken out of `text`. The result is a text, so you can join it with other texts.

#### Example

```lua
local winner = color.text(color.green, "Green team")
players.banner(winner .. " wins!")
```

### task.spawn(fn: function()) -> task
- since: 1.2.0
- works for: host

Runs a function of its own, which may pause with `task.wait`, and returns it as a task.

It starts after your function pauses or ends. When too many tasks and events of your pack wait for their start, `task.spawn` is an error, so a loop that starts hundreds needs a `task.wait()` in it.

Limits: 256 functions can be paused in one pack, and 512 in all packs together.

#### Example

```lua
task.spawn(function()
  for i = 3, 1, -1 do
    print("starting in", i)
    task.wait(1)
  end
  players.banner("Go!")
end)
```

### task.delay(seconds: number, fn: function()) -> task
- since: 1.2.0
- works for: host

Runs `fn` once after that many seconds, and returns a task that you can cancel.

A negative time counts as 0. `fn` can be your own function or a built-in one such as `print`. Time goes on while the game is paused.

Limits: 10,000 timers waiting in one pack. A pack gets about 2 milliseconds of each frame, so work that doesn't fit runs a little later.

#### Example

```lua
print("starting in 5 seconds")
task.delay(5, function()
  players.banner("Go!")
end)
```

### task.every(seconds: number, fn: function()) -> task
- since: 1.2.0
- works for: host

Runs `fn` again and again, that many seconds apart, and returns a task that you can cancel.

The next run waits until the last one has ended. After 5 errors in a row it is stopped.

Limits: as for `task.delay`.

#### Example

```lua
local seconds = 0
task.every(1, function()
  seconds = seconds + 1
  print("seconds:", seconds)
end)
```

### task.wait(seconds?: number)
- since: 1.2.0
- works for: host

Pauses your function for that many seconds.

Without a number it waits for the next frame. It works in `main.lua`, `on_start`, events, timers, commands and tasks. It doesn't work in `on_stop`, `table.sort`, `string.gsub`, `__tostring`, a coroutine you made, or at the top of a required file.

Limits: 256 functions can be paused in one pack, and 512 in all packs together.

#### Example

```lua
task.spawn(function()
  print("waiting")
  task.wait(2)
  print("two seconds later")
end)
```

### task:cancel()
- since: 1.2.0
- works for: host

Stops a task that `task.spawn`, `task.delay` or `task.every` gave you.

Nothing happens if it has already run or was cancelled. A function that cancels its own task still runs to its end.

#### Example

```lua
local ticks = 0
local ticker
ticker = task.every(1, function()
  ticks = ticks + 1
  if ticks == 3 then ticker:cancel() end
end)
```

### storage.get(name: string, default?: any) -> any
- since: 1.2.0
- works for: host

Reads a value your pack saved in this world, or `default` when there is none.

Without `default`, a missing value is nil. A table comes back as a fresh copy, so changing it saves nothing until you call `storage.set`.

Saved values belong to one pack and one world save. The island and Space of a save share them. At the start, your script waits up to 5 seconds for them to load.

Limits: a name is 1 to 100 characters.

#### Example

```lua
local rounds = storage.get("rounds", 0)
print("rounds played:", rounds)
```

### storage.set(name: string, value: any) -> boolean, string?
- since: 1.2.0
- works for: host

Saves a value under a name; returns true, or false and why.

A value is a boolean, a number, a text, a colour, a position, or a table of these. Players, objects and functions are an error, and so is nil: use `storage.remove`. The keys of a table can be texts, numbers and booleans, so use `player.id` as a key, not the player. Changes are written to disk shortly after, and when the pack stops.

Limits: a name is 1 to 100 characters. One value is at most 256 KB as it is written. All that a pack saves in a world, players included, is at most 8 MB; the host is warned at 80 percent. Tables go at most 8 deep and hold at most 65,536 entries.

Why it can fail: `too much data`.

#### Example

```lua
local ok, why = storage.set("rounds", storage.get("rounds", 0) + 1)
if not ok then warn("not saved: " .. why) end
```

### storage.remove(name: string) -> boolean
- since: 1.2.0
- works for: host

Removes a saved value; true when there was one.

#### Example

```lua
storage.set("winner", "Sam")
print(storage.remove("winner"))
```

### storage.is_saved -> boolean
- since: 1.2.0
- works for: host

Whether what you set is written to disk with the world.

False where there's no world save, as in the arcade, and when the saved file can't be read or was made by a newer WobblyScript. `storage.get` and `storage.set` still work then, but the values only last while the pack runs. `ws reload` clears them too.

#### Example

```lua
if not storage.is_saved then
  players.banner("Scores aren't saved here")
end
```

### settings.your_id -> boolean | string | number
- since: 1.2.0
- works for: host

The host's value of your manifest's setting with this id.

Settings are fixed names from your manifest, so you read them like facts. A toggle is true or false, a choice is its text, and a number setting is a number. You read the newest value each time. A name your manifest doesn't have is an error that suggests the nearest one.

#### Example

```lua
-- the manifest has a number setting "minutes"
task.delay(settings.minutes * 60, function()
  players.banner("Time is up")
end)
```

### commands.register(def: {id: string, help?: string, who?: string, mode?: string, run: function(player: player, args: string[])})
- since: 1.2.0
- works for: modkit-only

Adds a console command, typed as `cmd <id> [words]`.

Call it at the top of `main.lua`, before the first `task.wait`. `who` is `"host"`, which is the default and means the host's first player, or `"everyone"`. With `mode`, the command works only while that mode of your pack is on. `run` gets who typed it and the words after the id. What `run` returns answers who typed it: a text, a number, or false and why.

Limits: 32 commands per pack. `id` is 1 to 32 characters of a-z, 0-9, `_` and `-`. `help` is cut at 200 characters, and so is an answer. 16 words of 200 characters each.

Players without mods: they have no console, so they can't type commands. Don't make the game depend on one.

#### Example

```lua
commands.register{
  id = "hello",
  help = "says hello",
  who = "everyone",
  run = function(player)
    return "Hello, " .. player.name
  end,
}
```

### class event
- since: 1.2.0

Something that can happen, such as `players.joined` or `area.entered`.

You connect a function to it, and the function runs each time. Reading an event runs nothing.

### event:connect(fn: function(...: any)) -> connection
- since: 1.2.0
- works for: host

Runs `fn` every time the event happens, and returns the connection.

Pass the function itself, without `()`. What you connect inside a mode ends with the mode. Connecting to a player, area or object that is gone does nothing.

A function that fails 5 times in a row is stopped; the pack goes on. For events about a player, the errors are counted for each player, and it stops for that player only. When the 5 in a row involve 3 or more players, it stops for everyone.

Limits: 1,024 connections per pack. One more is an error.

#### Example

```lua
players.died:connect(function(player)
  players.banner(player.name .. " fell over")
end)
```

### event:once(fn: function(...: any)) -> connection
- since: 1.2.0
- works for: host

Runs `fn` the next time the event happens, and only that time.

It counts towards the same limit as `event:connect`.

#### Example

```lua
players.died:once(function(player)
  players.banner(player.name .. " was the first to fall")
end)
```

### class connection
- since: 1.2.0

A function that is connected to an event, as `event:connect` returns it.

### connection:disconnect()
- since: 1.2.0
- works for: host

Stops the connected function from hearing the event.

Calls that were waiting and hadn't started are dropped. Calling it again does nothing.

#### Example

```lua
local heard = players.died:connect(function(player)
  print(player.name .. " fell over")
end)
task.delay(60, function() heard:disconnect() end)
```
