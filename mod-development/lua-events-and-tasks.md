---
title: Events, timers and waiting in Lua
---

# Events, timers and waiting in Lua

You want something to happen when a player joins, a line of text every minute, and a round that ends by itself. This page shows how a script reacts, waits, repeats and stops.

It uses the pack `hello` from [Your first Lua script](lua-first-script.md). Put each script into `server/main.lua`, in place of what is there, save, and load the world again.

The first scripts here run without a mode. As long as `wobblyscript.json` still lists the mode `run`, the log says that no `modes.register` is for it. The scripts work all the same.

## A world that talks to its players

```lua
players.joined:connect(function(player)
  task.wait(3)
  player:banner("Welcome, " .. player.name .. "!")
end)

players.died:connect(function(player)
  players.banner(player.name .. " had an accident")
end)

local minutes = 0
task.every(60, function()
  minutes = minutes + 1
  players.banner("Minutes played: " .. minutes)
end)
```

Friends without mods set off the same events, and they see the banners. The script runs on the host's PC, so its `print` lines are only in the host's log.

The script has three parts, and each one waits for something else: a player who joins, a player who dies, and the clock. They don't get in each other's way.

`minutes = minutes + 1` takes the old number, adds 1 and keeps the result under the same name.

<!-- picture: lua12-events-accident | clip, 6 s | A character dies (a long fall), and the banner "(name) had an accident" appears for everyone. -->

## When something happens: connect

`players.joined` and `players.died` are **events**. An event is something that happens in the game and that a script can listen to. `connect` takes a function, and that function runs each time the event happens. A function used like this is called a **handler**.

The handler gets the player it's about. You choose the name in the brackets, and `player` is a good one.

These events are about players:

| Event | When |
|---|---|
| `players.joined` | A player has appeared in the world, or was there already when the script started listening |
| `players.left` | A player left the game |
| `players.died` | A player died |
| `players.respawned` | A player has a new body: after they died, after a respawn from the menu or with `player:respawn()`, or when a door or a job moves them |
| `players.seated`, `players.unseated` | A player sat down in something, or got out |

After some deaths the new body is there at once, for example when somebody falls out of the map. `players.died` runs first then, and `players.respawned` right after it.

Areas and spawned things have events too, and `modes.ended` runs when a game mode is over. [One game after the other](lua-vehicles-and-camera.md#one-game-after-the-other) uses that one. Areas are on the page [Places and areas](lua-places.md#areas), things on [A ball, two goals and a score](lua-things-and-goals.md).

To listen to one player only, use the same names on that player: `player.died:connect(...)`. The handler gets nothing in its brackets then, because you know who it is.

## joined also runs for players who are already here

`players.joined` runs for everyone who is there, and then for each player who joins. So you write the set-up for a player once, and it covers the first player and the last.

Somebody who joins has to load the world first, often for 7 to 15 seconds. The event runs when they have appeared, after 45 seconds at the latest, so the handler can move them or show them a banner right away. Until then they aren't in `players.all()` either. If they leave while they are still loading, neither `players.joined` nor `players.left` runs. A player who dies and comes back hasn't joined again.

It doesn't happen inside the line with `connect`. The handler runs once your function pauses or ends. `task.wait(1)` gives it time. This script shows it:

```lua
local count = 0
players.joined:connect(function(player)
  count = count + 1
end)

print(count)
task.wait(1)
print(count)
```

`print` writes to the log, for you and not for the players. The log gets a 0 first, and a second later the number of players. [When a Lua script doesn't work](lua-testing.md#print-what-the-script-knows) shows where the log is.

## Wait

`task.wait(3)` pauses the function it stands in for 3 seconds. The rest of the script goes on, and so does the game. You can wait in a handler, in a mode's `on_start`, and at the top of `main.lua` (outside every function).

Things change while you wait. A player can leave in those 3 seconds. `player:banner` then shows nothing and answers `false`, and the script goes on.

A script can't wait in these places:

- in `on_stop`, which runs when a mode ends
- at the top of a second file that `main.lua` loads with `require`. Put the lines in a function there, and call it from `main.lua`
- inside `table.sort`, which puts a list in order, and `string.gsub`, which replaces parts of a text

## Repeat, and do something later

`task.every(60, ...)` runs its function every 60 seconds. The first time is after 60 seconds, not at once.

`task.delay(5, ...)` runs its function one time, 5 seconds from now. The lines below it don't wait for that:

```lua
task.delay(5, function()
  players.banner("Five seconds later")
end)
players.banner("This one comes first")
```

`task.every` and `task.delay` both give you something back that you can keep in a `local`. With it you can stop them, as the next script does.

## Stop: a round of one minute

This script needs a mode of its own. In `wobblyscript.json`, put this line in place of the one with `modes`: `"modes": [ { "id": "minute", "name": "One minute" } ]`. If another line follows it, such as `settings`, it needs a comma at its end. Load the world again and start the mode with `mode minute` in the console (F6).

```lua
modes.register{
  on_start = function()
    players.banner("Stay alive for one minute!")

    local seconds = 60
    local clock = task.every(10, function()
      seconds = seconds - 10
      players.banner(seconds .. " seconds left")
    end)

    players.died:once(function(player)
      players.banner(player.name .. " is the first one out")
    end)

    task.wait(45)
    clock:cancel()
    players.banner("Nearly there!")
    task.wait(15)
    players.banner("The minute is over!")
    modes.stop("The minute is over")
  end,

  on_stop = function()
    print("The round has ended")
  end,
}
```

- `clock:cancel()` stops the `task.every`. After 45 seconds there are no more countdown banners.
- `once` is like `connect`, but the handler runs a single time. The second player who dies isn't "the first one out".
- `modes.stop` ends the mode. Its text is for the host, and the banner before it is for everybody. The host can end it earlier, with `mode none` or by choosing another mode.
- `on_stop` runs when the mode ends, whether your script or the host ended it. It doesn't run when the mode couldn't start, or when the game had to stop the whole pack. A script needs it only for things of its own.

To stop listening at a moment you choose, keep what `connect` gives you and disconnect it:

```lua
local listening = players.died:connect(function(player)
  players.banner(player.name .. " is out")
end)

task.wait(30)
listening:disconnect()
```

<!-- preview: v1-countdown.mp4 -->

## What stops by itself

<figure class="dia">
<svg viewBox="0 0 360 330" role="img" aria-label="A timeline from top to bottom. The world loads and main.lua runs from its first line. What it connects lasts until the world closes. Inside that time a mode starts, on_start runs, its loops and handlers run, and when the mode ends on_stop runs and they stop.">
<path class="l" d="M22 14V304"/><path class="a" d="M22 318l-7-14h14z"/>
<rect class="hi" x="44" y="10" width="306" height="308" rx="10"/>
<text x="58" y="34">The world loads</text><text class="s" x="58" y="53">main.lua runs from its first line.</text>
<text class="s" x="58" y="71">players.joined: for everyone here, then</text><text class="s" x="58" y="88">for each player who joins.</text>
<rect class="b" x="66" y="104" width="272" height="164" rx="10"/>
<text x="80" y="128">The mode starts</text><text class="m" x="80" y="147">on_start</text>
<path class="n" d="M88 160V206"/><path class="e" d="M88 214l-6-11h12z"/>
<text class="s" x="104" y="172">The mode's loops, timers and</text><text class="s" x="104" y="190">handlers run, again and again.</text>
<text x="80" y="236">The mode ends</text><text class="m" x="80" y="255">on_stop</text><text class="s" x="148" y="255">and all of these stop.</text>
<text x="58" y="292">The world closes</text><text class="s" x="58" y="310">Everything else stops too.</text>
</svg>
<figcaption>What a mode starts ends with the mode. What stands outside the mode lasts until the world closes.</figcaption>
</figure>

You don't have to tidy up after a mode. When it ends, its `task.every`, its waiting functions and its handlers stop, and players it coloured get their own colour back. Things it spawned are removed.

One thing does stay: a `local` at the top of `main.lua`, outside `on_start`. It keeps its value when the mode ends, so a second round would begin with the score of the first. Give such values their first value inside `on_start`, as `seconds = 60` above.

**When the host travels to another map,** every pack stops and starts again on the new map. A mode that was running isn't started again. [Places and areas](lua-places.md#which-map-is-the-script-on) shows how a script finds out where it is.

## An error stops one function

If a line has a mistake in it, the function it stands in ends there, and the log gets the error. The rest of the script goes on. In the first script of this page, a mistake in the `died` part wouldn't stop the welcome.

The function gets another chance the next time, but not forever. The log says `stopped after 5 errors in a row` when one of these happens:

- A `task.every` failed 5 times in a row. It's stopped.
- A handler failed 5 times in a row for the same player. It's stopped for that player, and goes on for everyone else. The log adds `only for` and the player's name.
- A handler failed 5 times in a row, and those errors came from 3 or more players. It's stopped for everyone.

"In a row" means that it didn't work once in between. One run without an error starts the count again. What was stopped stays stopped until the pack is loaded again, except in a mode: starting the mode again connects its handlers and starts its timers anew.

A mistake at the top of `main.lua`, before the first `task.wait`, is different. Then the pack doesn't start, and `ws list` shows why.

## A loop without a pause stops the pack

A loop that never pauses is stopped by the game, and so is a function that uses far too much memory. If that happens three times within a minute, the whole pack stops. `ws list` shows why, and the pack stays off until you go back to the main menu.

## What went wrong

| What you see | What it means |
|---|---|
| `players.joined:connect takes a function, got nil; pass the function itself, without ()` | `connect(greet())` runs `greet` at once and connects what it gives back, which is nothing. Write `connect(greet)` |
| `timer.after is called task.delay since 1.2` | The script was written for an older WobblyScript. The pack doesn't start, and the text gives you the file, the line and the new name |
| `task.wait doesn't work inside table.sort, string.gsub or __tostring` | Wait before or after sorting |
| A mode starts although it has `return false` | The line comes after a `task.wait`. The mode is already running then. Put the check at the top of `on_start`, or end the mode with `modes.stop` |
| `aborted: budget` | A loop ran on and on without a pause. A loop that should go on for long needs a `task.wait` in it. Three times within a minute, and the pack is stopped |
| `attempt to concatenate a nil value` | One of the pieces between `..` isn't there. Often it's a name that is spelled differently further up |
| Some banners are missing | Banners are shown one after the other, about 4 seconds each. Three can wait. When your script sends another one, the oldest of the three is left out. The same text isn't shown again within 10 seconds either, so in the first script a player who dies twice in that time gets one banner |
| A banner has lost its colours | It's longer than 200 characters, and the colour tags count too. WobblyScript then shows the text without colours. Shorten it |

Next: [Players and teams in Lua](lua-players.md)
