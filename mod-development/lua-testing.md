---
title: When a Lua script doesn't work
---

# When a Lua script doesn't work

You saved a script, loaded the world, and nothing happens. Or something else happens than you wanted. This page shows how to find the line that does it, how to try things out faster, and what to check before you give your script to somebody.

## Two questions for the console

Scripts run on the host's PC, so the host is the one who can look into them. Open the console with F6. Only the host can type these.

**`ws list`: does the pack run?** You see each pack and how it's doing. If one was refused, the reason stands beside it, for example `hello Refused: version must have 2 to 4 numbers`. `hello Off` means that the pack isn't switched on for this world. If yours isn't in the list at all, the game didn't find it.

**`ws errors`: did something go wrong while it ran?** You see the last errors of each pack, with the time and the line. `ws errors hello` shows those of one pack.

<!-- picture: lua12-testing-errors | still | The console after ws list and ws errors with a pack that has the mistake below; the whole error line readable. -->

## Read an error

Here is a script with one mistake in it:

```lua
players.joined:connect(function(player)
  player:tint(color.rde)
end)
```

`ws errors` says:

```text
[party] 18:41:09 players.joined party/server/main.lua:1: party/server/main.lua:2: color has no member 'rde', did you mean 'red'?
    at <party/server/main.lua:1>
```

| Part | What it tells you |
|---|---|
| `[party]` | The pack |
| `18:41:09` | When it happened |
| `players.joined party/server/main.lua:1` | What was running: the handler connected in line 1 |
| `party/server/main.lua:2` | Where it went wrong: line 2 |
| `color has no member 'rde', did you mean 'red'?` | What was wrong |
| `at <party/server/main.lua:1>` | The function that the mistake is in: it begins in line 1 |

Start with where it went wrong and what was wrong. If the line looks right to you, look at the line above it too. A missing `end` or bracket is often noticed further down than where it belongs, sometimes only at the end of the file.

**The first error counts most.** Later ones can come from it. Repair the first, and try again.

## Print what the script knows

Sometimes there is no error and the script still does the wrong thing. Then let it tell you what it sees. `print` writes to the log, and players don't see it:

```lua
players.joined:connect(function(player)
  print("joined:", player.name, player.position)
end)
```

The log is the file `BepInEx/LogOutput.log` in the folder of the game you play with mods. Each line of your script has your pack's name in front, `[hello]`. Open the file again to see new lines.

Good places for a `print` are the first line of a handler (does it run at all?) and the line before an `if` (what are the values?). `warn` does the same as `print` and marks the line as a warning, which stands out.

To see whether an event runs at all, connect `print` itself: `players.joined:connect(print)` writes a line such as `player#1` for each player. For a friend who joins, the line comes when they have appeared in the world, and not while they are loading. Write it without `()` after `print`.

## Load the script each time you save

Loading the world for each change takes long. With **dev mode**, WobblyScript notices that you saved a file, and loads your packs again by itself:

1. Close the game. It must have run once with WobblyScript before.
2. Open `BepInEx/config/cwan.wobblyscript.cfg` in the same game folder.
3. Under `[Dev]`, set `DevMode = true`, and save.
4. Start the game.

When the packs load again, a running mode stops. Start it again, for example with `mode run`. A pack that is new still needs the world to be loaded again.

**Let the script start the mode.** While you work on a mode, two lines at the very end of `main.lua` save you the typing:

```lua
task.wait(1)
modes.start("run")
```

`run` is the `id` of the mode. The pack needs the permission for it: add `"permissions": [ "modes.start" ]` to `wobblyscript.json`, load the world again, and tick it beside the pack. From then on the mode starts each time the pack loads, also after a change of map. Take the lines and the permission out before you give the pack to somebody, or the game starts when they don't expect it. This was tried only in our tests outside the game.

## Look at what a pack has saved

When your script uses `player.data` or `storage`, `ws data hello` lists what the pack `hello` has saved in this world: the names of the world's values, and a line for each player with a code, the size and the last day they were here. It works without dev mode.

To test the first visit again, remove the saved values with `ws data hello reset all`, and once more with `confirm` at the end. [Look at the saved values](lua-saving.md#look-at-the-saved-values) explains this and the other commands.

When dev mode loads your packs again, saved values stay. Everything in a `local` begins from the start, and so do values that can't be saved, for example those of a friend who joined by IP address.

## Find the name of a thing or a call

`world.spawn` wants the exact name of a thing, such as `beach_ball`. `ws spawnables ball` lists every name with `ball` in it that your version of the game has, and `ws spawnables` lists them all. Most of the list is the same for Steam and PC Game Pass, but look on the version you play.

For the exact name of a call and what goes into its brackets, look in [WobblyScript Lua calls](reference/wobblyscript/lua.md).

## Change the map

When the host goes from the island to Space, or back, every pack stops and starts again from its first line. A running mode doesn't start again by itself, and your friends stay in the game. Try this with your own pack: start the mode on the other map too. Does it have places there? If not, it should refuse to start and say why. [Which map is the script on?](lua-places.md#which-map-is-the-script-on) shows both.

## Try one line

With dev mode on, `ws run` runs one line in a pack that is running:

```text
ws run hello players.banner("Test")
```

The first word after `ws run` is the pack's `id`. The rest is Lua. To see a value, print it, and look in the log:

```text
ws run hello print(players.all()[1].position)
```

Each `"` on the line needs a second one.

## Be your own second player

Much goes wrong only when somebody else is there. With split screen you can test with two players on one PC. For the rest you need a friend on a PC of their own. A friend without mods is best, because most of your players will join that way.

## Before you give it to somebody

Go through this list with the final files:

- Start the mode, play it to the end, and start it again. Does the second round begin at zero?
- Stop it in the middle with `mode none`. Does everything go back?
- Play it alone. Does it end, or say why it can't start?
- Let a friend join in the middle of a round.
- Let a friend leave in the middle of a round.
- If the pack saves something, let that friend join again. Close the world as well, and open it once more. Is everything still there?
- Go to the other map and back.
- Die at the worst moment, for example while the script is about to move you.
- Can a friend without mods see everything they need to play?
- At the end, type `ws errors`. It should say `no script errors`.

## What went wrong

| What you see | What to do |
|---|---|
| The pack isn't in `ws list` | Compare the folder with [Make the folder](lua-first-script.md#make-the-folder), and look for a hidden `.txt` at the end of a file name |
| `Refused` with a reason | Something in `wobblyscript.json`. Repair it and load the world again. `ws errors` doesn't show these |
| `'end' expected near '<eof>'` | An `end` is missing. Go through each `function`, `if`, `for` and `while`, and look for its `end` |
| `<eof> expected near 'end'` | There is one `end` too many |
| `no script errors`, and still nothing happens | Put a `print` into the first line of the handler or of `on_start`. If it never appears in the log, the event doesn't happen, or the mode isn't started |
| `ws list` says that the pack was made for WobblyScript 1.1 or 1.0 | [Update a script pack from 1.1 to 1.2](reference/wobblyscript/lua/from-1.1.md) |
| `no saved data for hello` | The pack hasn't saved anything in this world, or the name is spelled differently |
| `... needs "world.spawn"` in the log, and nothing appears | The line with `permissions` is missing in `wobblyscript.json`, or the host hasn't ticked the permission |
| `ws run needs dev mode: set DevMode = true under [Dev] in WobblyScript's config` | Switch [dev mode](#load-the-script-each-time-you-save) on |
| `stopped after 5 errors in a row` | The same handler or timer failed again and again, so it doesn't run any more. With `only for` and a name behind it, that is true for this one player. Repair the error that the line ends with, and load the script again. [More about this](lua-events-and-tasks.md#an-error-stops-one-function) |
| `aborted: budget` | A loop runs without a pause. Put a `task.wait` into it. Three times within a minute, and the pack is stopped until you go back to the main menu |
| It works for you and not for a friend | Ask what they see, and whether they have mods. A script runs only on the host's PC, so `ws errors` on that PC is the place to look |

Back to [Lua scripts](lua-scripts.md). If you have a pack from an older WobblyScript, go on to [Update a script pack from 1.1 to 1.2](reference/wobblyscript/lua/from-1.1.md).
