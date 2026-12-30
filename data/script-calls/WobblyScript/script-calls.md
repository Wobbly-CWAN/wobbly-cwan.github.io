# Script calls: WobblyScript 1.0.1

## core 1

What every pack can call with WobblyScript alone. Only the host's PC runs packs. A call marked `host` changes nothing that anyone sees. A player handle prints as `player#<id>`, and two handles of the same player are equal with `==`. Player methods are called with `:`.

### log.info(...: any)
- since: 1.0.0
- works for: host

Writes a line to the game's log on the host's PC.

The values are joined with spaces. A line is cut at 500 characters. Works while the pack loads.

### log.warn(...: any)
- since: 1.0.0
- works for: host

Writes a warning line to the game's log on the host's PC.

Works while the pack loads.

### log.error(...: any)
- since: 1.0.0
- works for: host

Writes an error line to the game's log on the host's PC.

Works while the pack loads. It doesn't stop the pack and doesn't count as an error of the pack.

### time.real() -> number
- since: 1.0.0
- works for: host

Seconds of the clock since the game started.

Works while the pack loads.

### time.game() -> number
- since: 1.0.0
- works for: host

Seconds of the game's own time, which stands still while the game is paused.

Works while the pack loads.

### addons.register(def: {id: string, name?: string, start: function()})
- since: 1.0.0
- works for: host

Adds an add-on: `start` runs once the pack has loaded, and what it made lasts as long as the pack runs.

Only while the pack loads. `id` is 1 to 64 characters of a-z, 0-9, `_`, `.` and `-`, starting with a letter or digit. `name` is what the host reads, 1 to 64 characters; without it the id is shown. At most 16 per pack.

### modes.register(def: {id: string, name?: string, on_start: function(), on_stop?: function()})
- since: 1.0.0
- works for: host

Adds a game mode: `on_start` runs when the host switches it on, `on_stop` when it ends.

Only while the pack loads. The mode's timers, event handlers, tasks, colours and outfits end with it. The manifest lists the mode too. At most 16 per pack. The mode runs for every player; only the host's first player can switch it.

### events.on(name: string, fn: function(...: any)) -> number
- since: 1.0.0
- works for: host

Calls `fn` each time the event happens, and returns a token for `events.off`.

`name` is one of the events below, or `<module>.<event>` for a module your manifest lists in `uses`. An unknown name is an error. At most 64 handlers per pack.

### events.off(token: number)
- since: 1.0.0
- works for: host

Removes the handler that `events.on` returned this token for.

### timer.after(seconds: number, fn: function()) -> number
- since: 1.0.0
- works for: host

Runs `fn` once after that many seconds, and returns a token for `timer.cancel`.

A negative time counts as 0. At most 64 timers per pack.

### timer.every(seconds: number, fn: function()) -> number
- since: 1.0.0
- works for: host

Runs `fn` again and again, that many seconds apart, and returns a token for `timer.cancel`.

### timer.cancel(token: number)
- since: 1.0.0
- works for: host

Stops the timer with this token.

### players.all() -> table
- since: 1.0.0
- works for: everyone

A list of every player in the world, the host's own players first, then by id.

Players without mods are in the list like anyone else.

### players.find(id_or_name: string) -> player?
- since: 1.0.0
- works for: everyone

The player with this id, or else with this name; nil when there is none.

The id is tried first. Names are compared without regard to capitals, and the first match wins, so prefer ids.

### settings.get(id: string) -> boolean | string
- since: 1.0.0
- works for: host

The host's value of one of the settings your manifest declares: a boolean for a toggle, a string for a choice.

Works while the pack loads. An id the manifest doesn't have is an error.

### notify.banner(target: player | nil, text: string, options?: {replace: string}) -> boolean, string?
- since: 1.0.0
- works for: everyone

Shows the game's own banner to one player, or to everyone when `target` is nil; returns true, or false and why.

The text is cut at 200 characters. A banner shows for about 3 seconds, one at a time: at most one every 4 s to everyone and one every 4 s to each player. The same text to the same target is refused for 10 s. With `replace`, a banner of yours still waiting under that key (1 to 32 characters) is replaced, and the text may repeat. Why it can fail: `not the host`, `player left`, `duplicate`, `queue full`. A banner to one joined player is read from the code, not tested yet; a banner to everyone is tested.

### use(name: string, major: number) -> table?, string?
- since: 1.0.0
- works for: host

Gives you a module another mod offers, or nil and why.

The manifest must list that name and major under `uses`. Works while the pack loads. The core modules on this page are there under their names with major 1 as well. What a module's calls do for players without mods is on that mod's own page.

### require(path: string) -> any
- since: 1.0.0
- works for: host

Runs another file of your pack once and gives you what it returned (true if it returned nothing).

Write the path without `.lua`, as in `require("shared/util")`. Works while the pack loads. Files can require each other 8 deep; a cycle is an error. The entry file can't be required.

### task.spawn(fn: function())
- since: 1.0.0
- works for: host

Queues a function that may pause itself with `wait`.

A task counts among the 16 coroutines a pack may have alive, also while it sleeps.

### wait(seconds: number)
- since: 1.0.0
- works for: host

Pauses the task for that many seconds.

Only in a task's own function. Anywhere else it is an error.

### commands.register(def: {name: string, help?: string, who?: string, mode?: string, run: function(player: player, args: table)})
- since: 1.0.0
- works for: modded-only

Adds a console command, typed as `cmd <name> [words]`.

Only while the pack loads. The name is up to 32 characters of a-z, 0-9, `_` and `-`, starting with a letter or digit; `help` is cut at 200. Players without mods have no console, so they can't type it; a player needs ModdingToolkit for that. `who` is `"host"` (the default, the host's first player) or `"everyone"`. With `mode`, it only works while that mode of your pack is on. `run` gets who typed it and the words, up to 16 of 200 characters. At most 32 per pack.

### event player_joined(player: player)
- since: 1.0.0
- works for: everyone

A player came into the world.

It fires for players without mods too. It can name someone you already have from `players.all()`.

### event player_left(player: player)
- since: 1.0.0
- works for: everyone

A player left the world.

The handle still gives `id`, `name`, `is_local` and `is_host` as last seen.

### event world_unloading()
- since: 1.0.0
- works for: host

The world is about to close; the handler runs at once and can't pause.

### player.id -> string
- since: 1.0.0
- works for: everyone

The player's id in this session, as a string.

Use it as the key of your own tables. `"0"` is a player too.

### player.name -> string
- since: 1.0.0
- works for: everyone

The player's name.

Names can repeat.

### player.is_local -> boolean
- since: 1.0.0
- works for: everyone

Whether the player plays on the host's PC, split-screen guests included.

### player.is_host -> boolean
- since: 1.0.0
- works for: everyone

True for the host's first player only.

### player.is_dead -> boolean?
- since: 1.0.0
- works for: everyone

Whether the player is dead; nil when the game can't say or the player left.

### player.is_knocked_out -> boolean?
- since: 1.0.0
- works for: everyone

Whether the player is knocked out; nil when the game can't say or the player left.

Read from the code for a joined player; tested for the host's own players only.

### player.is_seated -> boolean?
- since: 1.0.0
- works for: everyone

Whether the player sits in a seat, a vehicle's included; nil when the game can't say or the player left.

### player.is_in_water -> boolean?
- since: 1.0.0
- works for: everyone

Whether the player is in water; nil when the game can't say or the player left.

Read from the code for a joined player; tested for the host's own players only.

### player:valid() -> boolean
- since: 1.0.0
- works for: everyone

Whether the player is still in the world.

### player:position() -> number?, number?, number?
- since: 1.0.0
- works for: everyone

The x, y and z of the player's body, or nil when they have none right now.

### player:has_perm(name: string) -> boolean
- since: 1.0.0
- works for: host

True only when the player definitely has that capability under the host's rules.

A pack can ask about 32 different names. For a player who left it is false.

### player:teleport(x: number, y: number, z: number, options?: {yaw?: number, done?: function(player: player, ok: boolean, why?: string)}) -> boolean, string?
- since: 1.0.0
- works for: everyone

Moves the player's feet to that place; returns true, or false and why.

`yaw` is in degrees. `done` is called when the game has answered; it isn't called when the call itself returned false. One move at a time per player, 16 per pack. A player without mods is moved too; their PC loads the new place a little slower. Why it can fail: `bad position`, `not the host`, `player left`, `busy`, `unavailable`. `bad position` means a coordinate beyond 1990 either way, or one that isn't a number. What `done` can report: `no character`, `dead`, `in a cutscene`, `still seated`, `busy`, `player left`, `not in a world`, `not arrived`, `unavailable`, `failed`.

### player:free_spots(count: number) -> table?, string?
- since: 1.0.0
- works for: host

Up to `count` free, level places near the player, each `{x=, y=, z=}`; or nil and why when it can't look.

`count` is a whole number from 1 to 16. An empty list means there is no room. Once a second per pack. It doesn't see water. Why it can fail: `player left`, `dead`, `no position`, `seated`, `in water`, `too soon`, `unavailable`.

### player:tint(r?: number, g?: number, b?: number) -> boolean, string?
- since: 1.0.0
- works for: everyone

Colours the player's body until `tint(nil)` or the end of your mode or add-on; returns true, or false and why.

`r`, `g` and `b` run from 0 to 1. Give all three, or none to take the colour back; one or two is an error. Values outside 0 to 1 are cut to that range. Every player sees it, on their own body too. Why it can fail: `not the host`, `stopped`, `player left`, `unavailable`.

### player:outfit(wear: boolean) -> boolean, string?
- since: 1.0.0
- works for: everyone

`false` takes off the player's outfit and keeps it off; `true` gives it back; returns true, or false and why.

The end of your mode or add-on also gives their saved outfit back. The saved outfit is never changed. Every player sees the clothes come off and back. Why it can fail: `not the host`, `stopped`, `player left`, `unavailable`.
