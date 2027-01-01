---
title: Your first Lua script
---

# Your first Lua script

At the end of this page you have a small game that you made: everybody runs away from where they stand, and after 20 seconds the one who got farthest wins. On the way there you make a script that greets each player by name.

You need [WobblyScript](../mods/wobblyscript/) 1.2.0 in the game you play with mods, and a program that edits plain text, such as Notepad. You don't need to have programmed before.

Your friends don't need any mods to join. Scripts run on the PC of the host, the one who opened the game, and they work in online games. The few calls that friends without mods can't use are marked **modkit-only** in these pages.

## Make the folder

A script lives in a folder of its own, called a **script pack**. Yours has two files:

```
CWAN/scripts/hello/
  wobblyscript.json
  server/main.lua
```

First find the folder of the game you play with mods:

- **Steam:** in CWAN, press **Manage instances...**, right-click your modded instance and choose **Open folder**. The folder that Steam itself opens belongs to the plain game. A pack in there never loads.
- **PC Game Pass:** open the folder `Content` in the game's folder in `XboxGames`, for example `C:\XboxGames\Wobbly Life\Content`.

In it, open `CWAN`, then `scripts`. If `scripts` isn't there, make it. Make the folder `hello` inside it, and the folder `server` inside `hello`.

> [!WARNING]
> On PC Game Pass, update CWAN to 1.36.5-cwan.13 or newer before you use **File > Remove all mods...**. From that version on, your packs stay. Older versions also delete the packs in `CWAN/scripts`. A repair or a reinstall in the Xbox app can still delete everything in the game's folder, so keep a copy of your packs somewhere else.

<!-- picture: lua12-first-folder | still | The file manager with CWAN/scripts/hello open: wobblyscript.json and the folder server, with the whole path readable in the address bar. File name endings are shown. -->

## Say what the pack is

The file `wobblyscript.json` tells the game about your pack. Make it in the folder `hello`, with this in it:

```json
{
  "id": "hello",
  "name": "Hello",
  "version": "0.1.0",
  "wobblyscript": "1.2"
}
```

- `id` is the name of the folder. The two have to be the same.
- `name` is what you see in the game's menus.
- `version` is the version of your pack. You raise it when you give somebody a newer one.
- `wobblyscript` is the oldest version of WobblyScript that can run it.

In Notepad, choose **All files** as the type when you save, or Notepad adds `.txt` to the name. Windows can hide the end of a file's name. Then a file that looks like `wobblyscript.json` is really `wobblyscript.json.txt`, and the game doesn't find it. In the File Explorer, switch on **View > Show > File name extensions** to see the whole name.

## Say something

Make the file `main.lua` in the folder `server`, with these three lines:

```lua
players.joined:connect(function(player)
  player:banner("Hello, " .. player.name .. "!")
end)
```

This is a whole script. Line by line:

1. `players.joined` is something that happens in the game: a player has appeared in the world, or was there already when the script started. `connect` says what to do each time it happens. What to do is written between `function(player)` and `end`. The word `player` in the brackets stands for the one who joined.
2. `player:banner(...)` shows a banner, a large line of text, to that player only. The text is put together from three pieces, and `..` joins them. Words in quotes are shown as they are. `player.name` is replaced by the player's name.
3. `end)` closes what line 1 opened: `end` closes `function`, and `)` closes the bracket after `connect`.

`players.joined` runs for everyone who is there, and then for each player who joins. So you see the banner yourself, also when you play alone. Friends who join get theirs when they have finished loading and appear in the world.

## Try it

**Alone:**

1. Start the game from CWAN and open a world.
2. Open **Mods** in the pause menu, and switch **Hello** on for this world.
3. Load the world again: go back to the main menu, and open the world from there.

The banner says hello to you.

**With friends:** open **Play World** on the main menu, press **Custom Game**, and tick **Hello** in the **Custom Multiplayer Game** window before you start hosting. The game's own Host button runs no packs.

<!-- picture: lua12-first-hello | still | The game a moment after loading, player's character in view, with the banner "Hello, (name)!" readable. -->
<!-- picture: lua12-first-switch-on | still | Pause menu > Mods, the page of this world, with the pack Hello switched on. -->

No banner? Open the console with F6 and type `ws list`. It shows each pack and, when one doesn't run, the reason. [What went wrong](#what-went-wrong) below has the usual ones.

## Turn it into a game

A **game mode** is a part of your pack that the host starts and stops. The game has to know about it before any script runs, so it's listed in `wobblyscript.json`. Add a comma after `"1.2"`, and then the line with `modes`. The pack can do something new now, so raise `version` too:

```json
{
  "id": "hello",
  "name": "Hello",
  "version": "0.2.0",
  "wobblyscript": "1.2",
  "modes": [ { "id": "run", "name": "Run away" } ]
}
```

Now put this in `main.lua`, in place of the three lines:

```lua
modes.register{ on_start = function()
  players.banner("Run! You have 20 seconds")

  local starts = {}
  for _, player in ipairs(players.all()) do
    starts[player.id] = player.position
  end

  task.wait(20)

  local farthest, winner = 0, "Nobody"
  for _, player in ipairs(players.all()) do
    local start = starts[player.id]
    if start and player.position then
      local metres = player:distance_to(start)
      if metres > farthest then
        farthest, winner = metres, player.name
      end
    end
  end

  players.banner(winner .. " ran " .. math.floor(farthest) .. " metres")
  modes.stop(winner .. " wins")
end }
```

Save it and load the world again. Then open the console with F6, type `mode run` and press Enter. You can also pick the mode under **Mods** in the pause menu. Run!

<!-- picture: lua12-first-run | clip, 10 s | The start banner "Run! You have 20 seconds", two characters running off in different directions, cut to the end banner "(name) ran 63 metres". One of the two PCs has no mods if possible. -->

## What each part does

**The start.** `modes.register` gives the game your mode. What stands after `on_start` is a function, and it runs when the host starts the mode. The curly brackets `{` and `}` hold what you tell the game about the mode. Here that is only `on_start`.

```lua
modes.register{ on_start = function()
  players.banner("Run! You have 20 seconds")
end }
```

`players.banner` is for everyone, `player:banner` is for one player. That is true of events too: `players.died` is about everybody, `player.died` about one.

**Remember where everyone stood.**

```lua
local starts = {}
for _, player in ipairs(players.all()) do
  starts[player.id] = player.position
end
```

`local` makes a name for something you want to use later. It is Lua's own word, and it means that only this part of the script knows the name. It has nothing to do with online play: a script with `local` works for everybody in the game.

`{}` is an empty **table**, a place to keep many things. `players.all()` is the list of all players, without anyone who is still loading. The `for` line goes through it: the lines up to `end` run once for each player. `ipairs` and the `_` belong to that line. You can copy them as they are. Each time, the table gets one more entry, the player's position. `player.id` is different for each player, so nobody's entry replaces another's.

**Wait.** `task.wait(20)` pauses your function for 20 seconds. The game goes on meanwhile.

**Find the winner.** One `local` line can make two names: `farthest` starts at 0 and `winner` at "Nobody". The second `for` goes through the players again, measures how far each one is from their start, and keeps the best so far.

```lua
if start and player.position then
  local metres = player:distance_to(start)
end
```

This `if` leaves out two kinds of players. Someone who joined in the middle has no start. Someone who has died can be without a position until they are back. In Lua, "nothing there" is called `nil`, and `if` treats `nil` as no.

**The end.** `math.floor` turns 63.7 into 63. `modes.stop` ends the mode, and its text tells the host how it ended. The banner tells everybody. It still appears when the mode ends right after it.

## Where it ran

The whole script ran on one PC, the host's. Your friends' PCs only showed what happened: the banners, and everybody running. That's why friends can play your game without mods, and why a script can't change their menus or keys. [Lua scripts](lua-scripts.md#what-runs-where) has a picture of it.

## Let the host choose a number

20 seconds is short for a big group. With a **setting**, the host picks the length in the game, and nobody has to change the script. Settings are listed in `wobblyscript.json`, like modes:

```json
{
  "id": "hello",
  "name": "Hello",
  "version": "0.3.0",
  "wobblyscript": "1.2",
  "modes": [ { "id": "run", "name": "Run away" } ],
  "settings": [
    { "id": "seconds", "name": "Seconds to run", "type": "number", "min": 10, "max": 60, "step": 5, "default": 20 }
  ]
}
```

The host gets a slider from 10 to 60 that begins at 20, and the value is always one of 10, 15, 20 and so on. All four are whole numbers. You can leave out `step`, and then it is 1. The slider is with your pack under **Mods** in the pause menu, and in the **Custom Multiplayer Game** window. The PC remembers what the host chose.

In the script, the value is `settings.seconds`. Use it in two lines, in place of the 20:

```lua
players.banner("Run! You have " .. settings.seconds .. " seconds")
```

```lua
task.wait(settings.seconds)
```

There are two more types. `"type": "toggle"` is on or off, with `"default": true` or `false`, and in the script it is `true` or `false`. `"type": "choice"` is a list to pick from, and [A whole game: Tag](lua-mode-tag.md#settings-for-the-host) shows one.

Friends without mods don't see the settings. They play with what the host has chosen.

## Try three changes

- Make a round longer: change both the 20 in the banner and the 20 in `task.wait`.
- Start the round with a warning: put `players.banner("Get ready!")` and `task.wait(5)` before the first banner.
- Turn the game round, so that the one who stayed closest to their start wins. Set `farthest` to `math.huge`, a number larger than any other, and change `>` to `<`. Rename `farthest` too, so that the script still says what it does. If nobody has both a start and a position, the last banner then shows "Nobody" with a number that makes no sense.

## What went wrong

`ws list` in the console (F6) shows why a pack doesn't run. `ws errors` shows the mistakes that a running script made. Both name the file and the line: `hello/server/main.lua:5` is line 5.

| What you see | What it means |
|---|---|
| The pack isn't in `ws list` | The folder is in the wrong place, or the file is really called `wobblyscript.json.txt`. Look at [Make the folder](#make-the-folder) again |
| `hello Off` | The pack isn't switched on for this world |
| `'end' expected near '<eof>'` | An `end` is missing. Each `function`, `if` and `for` needs one. `<eof>` is the end of the file: Lua read that far looking for it |
| `players has no member 'joind', did you mean 'joined'?` | A typing mistake in a name |
| `call it with ':' like players.joined:connect(fn)` | There is a `.` where a `:` belongs. Use `:` when you tell something to do something, and `.` when you read something from it |
| `attempt to index a nil value (reading 'name')` | The script asked for the `name` of something that isn't there. Outside of `function(player)` there is no `player` |
| `wobblyscript.json lists no modes` | The line with `modes` is missing in `wobblyscript.json` |
| `ws list` says that the pack was made for WobblyScript 1.1 or 1.0 | `wobblyscript` in `wobblyscript.json` has to be `"1.2"`, and the script has to use the calls of 1.2. [Update a script pack from 1.1 to 1.2](reference/wobblyscript/lua/from-1.1.md) has the old and the new names |
| `this pack has no setting 'second', did you mean 'seconds'?` | The name after `settings.` has to be the `id` from `wobblyscript.json` |

When you change `main.lua`, the running world keeps the old script until you load the world again. [When a Lua script doesn't work](lua-testing.md) shows how to have it loaded each time you save. All calls that a script can use, with an example for each, are in [WobblyScript Lua calls](reference/wobblyscript/lua.md).

Next: [Events, timers and waiting in Lua](lua-events-and-tasks.md)
