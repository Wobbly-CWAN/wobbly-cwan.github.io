---
title: Lua scripts
---

# Lua scripts

**WobblyScript 1.0 is out.** Install it with CWAN: find [WobblyScript](../mods/wobblyscript/) in the list, press Install, then Apply changes. Its page says which editions of the game it's listed for. It needs game version 1.2.

WobblyScript is a mod that runs small Lua programs inside Wobbly Life. A program and its files are called a **script pack**. A pack can add a game mode, such as a race or a round of tag, or something that runs all the time, such as a greeting for everyone who joins.

Only the host needs WobblyScript and the pack. Friends can join with the plain game, because the host's PC runs the world for everybody. So far that has been tested with a second PC on the same network, which had neither WobblyScript nor ModdingToolkit. Joining through a Steam or Xbox invite hasn't been tried yet.

## Who it's for

It's a good fit if you want to make up games for your friends and would rather not set up a C# project. If you've scripted in another game, much of this will look familiar. The language is Lua 5.2.

## A small pack

A pack is a folder inside the game's own folder. The smallest useful one has two files:

```
CWAN/scripts/party/
  wobblyscript.json
  server/main.lua
```

`wobblyscript.json` says what the pack is:

```json
{
  "id": "party",
  "name": "Party Pack",
  "version": "0.1.0",
  "wobblyscript": "1.0",
  "modes": [ { "id": "round", "name": "Round" } ]
}
```

The `id` has to be the folder's name. `modes` lists the game modes the host can choose, with the same `id` as in the program below.

`server/main.lua` is the program:

```lua
modes.register{
  id = "round",
  name = "Round",
  on_start = function()
    local seconds = 0
    local ticker
    ticker = timer.every(1, function()
      seconds = seconds + 1
      if seconds == 3 then
        notify.banner(nil, "Three seconds in")
        timer.cancel(ticker)
      end
    end)
  end,
  on_stop = function() log.info("round over") end,
}
```

When the host starts the mode, `on_start` runs. It counts once a second, and after three seconds everyone sees a banner. The `nil` means "all players"; put a player there and only they see it.

You don't have to tidy up after a mode. Its timers and events stop when it does.

There are two ways to play it. On your own, switch the pack on for a world under **Mods** in the pause menu, then load that world again. With friends, open **World** on the main menu, press **Custom Game**, and tick the pack in the **Custom Multiplayer Game** window before you start hosting. In both, `mode round` in the console (F6) starts the round and `mode none` stops it. You can also pick the game mode under **Mods** in the pause menu.

The [WobblyScript README](https://github.com/Wobbly-CWAN/WobblyScript#writing-a-pack) has the rest: players, events, commands, and code shared between files.

## A full example: Tag

Tag comes with WobblyScript, and it's an ordinary script pack. One player turns green, loses their outfit for the time being and is "it". Touch someone and they're "it" instead. When the round ends, whoever was free the longest wins.

It's a good one to read once you've got the small pack working, because it uses calls most party games need:

- **Colour a player.** [`player:tint(0, 1, 0)`](reference/wobblyscript/lua/player.md#player:tint) turns their body green, and `player:tint(nil)` takes it back. Clothes keep their own colours, so a full outfit can hide most of it. That's why Tag also calls [`player:outfit(false)`](reference/wobblyscript/lua/player.md#player:outfit), which takes the outfit off until you give it back.
- **Move a player.** [`player:teleport(x, y, z)`](reference/wobblyscript/lua/player.md#player:teleport) puts them somewhere else. [`player:free_spots(4)`](reference/wobblyscript/lua/player.md#player:free_spots) finds open places next to them first.
- **Check on a player.** [`player.is_dead`](reference/wobblyscript/lua/player.md#player.is_dead), [`player.is_seated`](reference/wobblyscript/lua/player.md#player.is_seated) and a few more tell you what state the player is in. They have no brackets, and they can be `nil` when the game can't say, so write `if player.is_dead == true then`.
- **Give the host settings.** List them in `wobblyscript.json`, and read them with [`settings.get`](reference/wobblyscript/lua/settings.md#settings.get). An on/off setting gives you `true` or `false`; a choice gives you text, so for a number write `tonumber(settings.get("minutes"))`. Tag has four, among them how long a round lasts and how big the play area is.

All of them are in the [Lua calls reference](reference/wobblyscript/lua.md).

Friends without mods see the green body and the messages too. The files are in [Packs/tag](https://github.com/Wobbly-CWAN/WobblyScript/tree/v1.0.1/Packs/tag).

## What it can't do

- **Reach your files or the internet.** Scripts run shut off from the rest of the PC. That's what makes it safer to try a pack from someone you don't know.
- **Run on your friends' PCs.** Everything happens on the host. A script can't add a menu, a key or a new model to anybody's game.
- **Call the game's own code.** A script can only use the calls WobblyScript gives it, and that list is short for now. Other mods can add more. For anything deeper, write a C# mod. This also means that when a game update changes the game's code, WobblyScript is what has to be updated, and a script that uses only its calls should keep working once it is.
- **Freeze your game with an endless loop.** A script that takes too long at once is stopped. A pack that keeps failing stays off until you go back to the main menu.
- **Work from the game's own Host button.** A game started that way runs no packs.

One tip: friends without mods have no console, so don't build a game around typed commands.

WobblyScript's calls can still change until version 2.0. From 2.0 on they stay the same, and a script that works then keeps working.

## Sharing a pack

A pack is one folder, so sharing it is simple: zip the folder and send it. Whoever hosts unzips it into `CWAN/scripts/` in their game folder, so that the files end up in `CWAN/scripts/<id>/`. Then they switch it on like any other pack. Friends who only join don't need the pack at all.

A few things to get right before you send it:

- The folder's name is the pack's `id`. Keep them the same, or it won't load.
- Give it a `version` in `wobblyscript.json`, and raise it when you change something.
- A pack can be up to 64 files and 1 MB.
- If your pack uses a module from another mod, say so. The host needs that mod too.

A public GitHub repo with a zip in its releases is a good place to publish a pack. People can see what changed, and you can link it in [Discussions](https://github.com/orgs/Wobbly-CWAN/discussions).

**In the catalog?** Not yet. We want packs to be listed like mods, so that a host installs one with a click in CWAN. The catalog's format already allows it, but the mod manager can't put files in the scripts folder yet. Until then, share the pack as a zip.

Writing a C# mod instead? [Make your first mod](getting-started.md#publish-it) shows how a mod gets listed.

## Adding calls of your own

If you write C# mods, yours can offer a module that scripts use. A vehicle mod could let scripts hand out cars, for example. See [Offering a module](https://github.com/Wobbly-CWAN/WobblyScript#offering-a-module-for-mod-authors).
