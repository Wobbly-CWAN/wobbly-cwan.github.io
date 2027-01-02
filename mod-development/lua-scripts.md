---
title: Lua scripts
---

# Lua scripts

You have an idea for a game to play in Wobbly Life: a race, a football match, a town where everybody has a job. With [WobblyScript](../mods/wobblyscript/) you write its rules in a text file, and the game follows them while you play.

Such a file and what belongs to it are called a **script pack**. It is written in Lua, a small programming language that many games use. A pack can have a **game mode**, which the host starts and stops, or something that runs all the time, such as a greeting for everyone who joins.

These pages are for WobblyScript 1.2.0 and newer. A pack made for 1.0 or 1.1 has to be [updated](reference/wobblyscript/lua/from-1.1.md) first.

## What a script looks like

```lua
players.respawned:connect(function(player)
  players.banner(player.name .. " is back!")
  player:hide_outfit()
  player:tint(color.yellow)
  task.wait(10)
  player:tint(nil)
  player:show_outfit()
end)
```

<!-- picture: lua12-start-comeback | still | A yellow character without an outfit, just back after an accident, with the banner "(name) is back!" readable. -->

Each time a player gets a new body, everybody sees a banner. That happens after an accident, after a respawn from the menu, and when a door or a job moves them. The player is yellow for 10 seconds, and then gets their own colour and their outfit back.

The whole pack is this file and a second one with the pack's name and version. [Your first Lua script](lua-first-script.md) shows where both go, and explains a script line by line. You don't need to have programmed before.

## What do you want to build?

The first four articles explain the basics, and each uses what the ones before it explain. After them, take the one that is closest to your idea.

| I want to ... | Article |
|---|---|
| play a finished game with friends | [Games you can play now](#games-you-can-play-now) |
| <a id="a-small-pack"></a>make a first script and see it run | [Your first Lua script](lua-first-script.md) |
| <a id="banners-what-to-watch-for"></a>react when something happens, wait, count down, show messages | [Events, timers and waiting](lua-events-and-tasks.md) |
| make teams, colour players, keep a score | [Players and teams](lua-players.md) |
| <a id="places-in-the-world"></a><a id="space-has-its-own-zero"></a>use places on the map, notice who is in an area, move or hold players | [Places and areas](lua-places.md) |
| put things into the world, make goals, show a score on a board | [A ball, two goals and a score](lua-things-and-goals.md) |
| put players into vehicles, make checkpoints, move the camera | [Vehicles and the camera: a race](lua-vehicles-and-camera.md) |
| play one game after the other | [One game after the other](lua-vehicles-and-camera.md#one-game-after-the-other) |
| keep jobs, coins or records for the next time | [A game that remembers its players](lua-saving.md) |
| <a id="a-full-example-tag"></a>read a finished game and change it | [A whole game: Tag](lua-mode-tag.md) |
| open doors, switch lamps and use buttons that I placed in Build Mode | [Doors, lamps and buttons: a clubhouse](lua-map-things.md) |
| <a id="when-something-goes-wrong"></a>find out why a script doesn't work | [When a Lua script doesn't work](lua-testing.md) |
| repair a pack that was made for 1.0 or 1.1 | [Update a script pack from 1.1 to 1.2](reference/wobblyscript/lua/from-1.1.md) |
| look up the name of a vehicle | [Vehicle names for Lua scripts](lua-vehicle-names.md) |
| look up a call | [WobblyScript Lua calls](reference/wobblyscript/lua.md) |

## Games you can play now

These packs are finished. You can play them, or open their files and see how they work.

| Pack | What it is |
|---|---|
| [Race](https://github.com/Wobbly-CWAN/GameMode-Race/blob/main/packs/race/README.md) | Through the checkpoints, on one of seven courses or one you build |
| [Football](https://github.com/Wobbly-CWAN/GameMode-Football/blob/main/packs/football/README.md) | Red against Blue with a big ball, five goals win |
| [Tag](https://github.com/Wobbly-CWAN/GameMode-Tag/blob/main/packs/tag/README.md) | Stay away from whoever is "it", on three maps or around the host |
| [Hide and seek](https://github.com/Wobbly-CWAN/GameMode-HideAndSeek/blob/main/packs/hide-and-seek/README.md) | Whoever is found seeks too, on three maps |
| [Roleplaying](https://github.com/Wobbly-CWAN/GameMode-Roleplaying/blob/main/packs/roleplaying/README.md) | A small town with coins, burgers and police |
| [Game Manager](https://github.com/Wobbly-CWAN/ServerScript-GameManager/blob/main/packs/game-manager/README.md) | The players vote on the next game and its map |

Only the host installs them, with CWAN, like any mod. They're on the [Mods page](../mods/) under names that start with `GameMode-`, and Game Manager is `ServerScript-GameManager`. If CWAN shows updates, press **Update all** and **Apply changes** first: with an old Modding Toolkit, installing a pack fails. Then press **Install** and **Apply changes**. CWAN adds WobblyScript and WobblyScript-Utilities where a pack needs them.

Maps need [Map Overlay](../mods/mapoverlay/). Race brings it along. With Football, Tag, Hide and seek and Game Manager, CWAN offers it: leave it ticked. To build a town or a course of your own you also need [Build Mode](../mods/buildmode/).

[Play on two PCs at home](../two-pcs/) goes through all the steps for Football and Hide and seek, up to the vote. One Steam account is enough.

All six packs were tried in the Steam game, with a second PC that joined by the host's address on the same home network. Joining through a Steam invite, with Crossplay or from PC Game Pass hasn't been tried with them yet.

## Only the host needs the mod

Scripts run on the PC of the host, the one who opened the game. That PC runs the world for everybody, so your friends can join without any mods. Players like that are called **vanilla players**.

<figure class="dia" id="what-runs-where">
<svg viewBox="0 0 360 335" role="img" aria-label="The host's PC runs WobblyScript, your script pack and the world. Vanilla players and friends with mods both see the result. A C# mod runs on each PC that installed it.">
<rect class="hi" x="10" y="10" width="340" height="84" rx="10"/>
<text x="24" y="36">The host's PC</text><text class="s" x="24" y="58">WobblyScript and your script pack</text><text class="s" x="24" y="78">The world, for everybody</text>
<path class="l" d="M92 94V130M268 94V130"/><path class="a" d="M92 144l-7-14h14zM268 144l-7-14h14z"/>
<rect class="b" x="10" y="146" width="165" height="82" rx="10"/>
<text x="22" y="170">Vanilla player</text><text class="s" x="22" y="191">Sees banners, colours</text><text class="s" x="22" y="210">and can be moved</text>
<rect class="b" x="185" y="146" width="165" height="82" rx="10"/>
<text x="197" y="170">Friend with mods</text><text class="s" x="197" y="191">Sees the same, and</text><text class="s" x="197" y="210">can type commands</text>
<rect class="b" x="10" y="252" width="340" height="72" rx="10"/>
<text x="24" y="278">A C# mod is different</text><text class="s" x="24" y="300">It runs on each PC that installed it.</text>
</svg>
<figcaption>A friend can type your pack's commands only if you made them for everyone, and only with ModdingToolkit installed.</figcaption>
</figure>

**Vanilla players** see the banners, the colours, the things and vehicles that the script puts into the world, and the time and weather it sets. They can be moved, sit in the race's go-karts, join a team and win.

**They don't have** the console or the menu with your pack's settings, so the host starts the game and chooses the settings. Don't build a game around typed commands. The few calls that need a mod on the friend's PC are marked **modkit-only** in these pages. [Players without mods](../mods/wobblyscript/manual/players-without-mods/index.html) goes through the calls one by one.

This was tried with a second PC that joined over the local network, without WobblyScript and ModdingToolkit. Joining through a Steam or Xbox invite hasn't been tried yet.

## What you need

- **Wobbly Life on a PC,** from Steam or PC Game Pass, in game version 1.2.
- **WobblyScript 1.2.0 or newer.** Find [WobblyScript](../mods/wobblyscript/) in CWAN, press Install, then Apply changes. CWAN also installs the mods that it needs.
- **A program that edits plain text,** such as Notepad.

The same pack runs on both editions. What differs is the folder it goes into:

- **Steam:** the folder of your modded instance, the separate copy of the game that CWAN made for mods.
- **PC Game Pass:** the game's own folder. There is no copy, because mods go into the game itself.

[Make the folder](lua-first-script.md#make-the-folder) shows how to find it. On PC Game Pass, hosting and some packs have been tried on one PC. Not every call has been tried there yet.
<!-- WAITS: the Game Pass run of the examples (run-handoff.md). Change the last two sentences to what it shows. -->

## What it can't do

- **Reach your files or the internet.** A script is shut off from the rest of the PC. That makes it safer to try a pack from someone you don't know.
- **Run on your friends' PCs.** It can't add a menu, a key, a sound or a new model to anybody's game. It can use the props and vehicles that the game already has.
- **Call the game's own code.** It has the calls that WobblyScript gives it, and those that [other mods](#calls-from-other-mods) add.
- **Freeze your game with an endless loop.** A script that takes too long at once is stopped.
- **Run in a game that was started with the game's own Host button.** Host from the **Custom Multiplayer Game** window instead: **Play World** on the main menu, then **Custom Game**.

When a game update changes the game's code, WobblyScript is what has to be updated. A script that uses only its calls should keep working after that.

WobblyScript's calls can still change until version 2.0. From 2.0 on they stay the same.

## When C# is the better choice

<a id="who-its-for"></a>A script is a good fit for the rules of a game: who is in which team, what counts as a point, when the round is over. Write a C# mod when you want to

- add a model, a sound, a menu or a window of your own
- change how something in the game works, for example how a vehicle drives
- change the graphics
- have something that also works when you join somebody else's game

A C# mod takes more to set up: you build a program, and depending on the mod, every player has to install it. [Make your first mod](getting-started.md) begins from nothing, and [C# or Lua?](index.md#c-or-lua) compares the two.

You can also use both. A C# mod can [give scripts new calls](#adding-calls-of-your-own), and the rules stay in a script.

## What goes in wobblyscript.json

Each pack has this file. It tells WobblyScript what the pack is before any script runs. Here is one with most of the fields:

```json
{
  "id": "party",
  "name": "Party games",
  "version": "0.1.0",
  "wobblyscript": "1.2",
  "permissions": [ "world.spawn" ],
  "modes": [
    { "id": "hill", "name": "King of the hill" },
    { "id": "hunt", "name": "Treasure hunt" }
  ],
  "settings": [
    { "id": "points", "name": "Points to win", "type": "number", "min": 5, "max": 50, "step": 5, "default": 20 },
    { "id": "gather", "name": "Gather everyone first", "type": "toggle", "default": true },
    { "id": "size", "name": "Size of the hill", "type": "choice", "values": ["5", "10"], "labels": ["Small", "Large"], "default": "5" }
  ]
}
```

| Field | Needed | What it is |
|---|---|---|
| `id` | yes | The name of the folder. Small letters, digits, `_`, `.` and `-`, beginning with a letter or digit, up to 64 characters |
| `name` | yes | What the host sees, up to 64 characters |
| `version` | yes | Your pack's version, 2 to 4 numbers: `0.1.0` |
| `wobblyscript` | yes | The oldest WobblyScript version that can run it. Most calls in these pages need `"1.2"`, and what is new in 1.3 needs `"1.3"` |
| `modes` | no | The game modes, up to 16, each with an `id` and a `name` |
| `settings` | no | Up to 12 settings for the host: a `number`, a `toggle` or a `choice`. [Let the host choose a number](lua-first-script.md#let-the-host-choose-a-number) explains them |
| `permissions` | no | What the host has to allow, see [Permissions](#permissions) |
| `uses` | no | Modules from other mods, with their major version |
| `optional` | no | The same, for modules that the pack can do without |

A pack with more than one mode names the one it means in the script: `modes.register{ id = "hill", on_start = ... }`.

## Permissions

Some calls change the world or the players so much that the host has to agree. The pack lists them in `permissions`, and the host gets a tick box for each one, in the **Custom Multiplayer Game** window and with the pack under **Mods** in the pause menu.

| Permission | What the tick box says | Calls that need it |
|---|---|---|
| `world.spawn` | spawn props and vehicles (some, like potions, affect players) | `world.spawn`, `object:teleport`, `object:anchor`, `object:release`, `player:drive` |
| `players.control` | move, hold and respawn players, put them in vehicles, and change their view | `player:drive`, `player:anchor`, `player:respawn`, `player:set_camera`, `player:shake` |
| `world.weather` | change the time of day and the weather, and start new days | `world.set_hour`, `world.set_weather` |
| `modes.start` | start and end game modes, also those of other packs | `modes.start` |

`player:drive` needs the first two. The PC remembers the host's answers, and the host can take one back while the pack runs.

Without the tick the pack still loads. The call then does nothing and gives back `not allowed`, and the log says whether the line in `wobblyscript.json` or the host's tick is missing.

[Kinds you can spawn](../mods/wobblyscript/manual/spawn-ids/index.html) lists what `world.spawn` knows.

## Calls from other mods

A mod can give scripts more calls. They come in a **module**. List it under `uses` with its major version, for example `"uses": { "mapoverlay.things": 1 }`, and get it in the script with `use("mapoverlay.things")`. The host needs that mod too, and some modules have a permission of their own.

- **Map Overlay** has calls for the doors, lamps and buttons that you placed. [The clubhouse](lua-map-things.md) uses them. With Map Overlay 0.6.0, `mapoverlay.maps` also [loads a map](https://github.com/Wobbly-CWAN/MapOverlay/blob/main/docs/script-calls.md#mapoverlaymapsloadid-string---mapoverlaymapsmap-string), a file with walls and start places, while your game runs.
- **[WobblyScript-Utilities](../mods/wobblyscript-utilities/)** has calls that games share, in its module `utilities`: a podium, a [vote](https://github.com/Wobbly-CWAN/WobblyScript-Utilities/blob/main/docs/script-calls.md) that players cast by walking into a lane, and a disco floor whose tiles you can light.
- **[Host Tools](../mods/hosttools/)** has calls for looking after a game with many players, from version 0.4.0 on. They are in its module `hosttools`: who belongs to the staff, who just gave a thumbs up, and removing somebody from the game.

<!-- WAITS: Host Tools 0.4.0 and Map Overlay 0.4.0. If one of them isn't out with WobblyScript 1.2.0, take out its line; without Map Overlay, use `hosttools` in the example. Link to Host Tools' list of calls once its manual is on the site. -->

## A key for your command

A pack can add console commands with [`commands.register`](reference/wobblyscript/lua/commands.md#commands.register). [A game that remembers its players](lua-saving.md#let-the-host-place-the-town) has one. The host can put a command on a key. For a command with the `id` `hill`, type this once in the console (F6):

```text
bind K cmd hill
```

From then on, K runs it. The key is saved. [More about `bind`](examples.md#a-key-for-a-command).

## Show us yours

Do you have an example worth showing? [Tell us in Discussions](https://github.com/orgs/Wobbly-CWAN/discussions).

## Sharing a pack

A pack is one folder. To share it, zip the folder and send it. Whoever hosts unzips it into `CWAN/scripts/` in the folder of the game they play with mods, so that `wobblyscript.json` ends up in `CWAN/scripts/<id>/`. Then they switch it on like any other pack. Friends who only join don't need it.

Before you send it:

- Go through [the list of things to try](lua-testing.md#before-you-give-it-to-somebody).
- Raise `version` when you changed something. Keep the `id`: the folder has to have the same name, and what the pack has saved belongs to that `id`.
- Say which other mods the host needs, if the pack has something under `uses`.
- Check the size. A pack can have up to 64 files and 1 MB, and one file up to 256 KB.

A public GitHub repository with the zip in its releases is a good place for a pack. People can see what changed, and you can link to it in [Discussions](https://github.com/orgs/Wobbly-CWAN/discussions).

CWAN can also install packs from its catalog, as it does the [games above](#games-you-can-play-now). To get yours listed, see [Get listed](index.md#get-listed). Each of those games has a `netkan` folder in its repository that you can copy from.

## Adding calls of your own

If you write C# mods, yours can offer a module to scripts. A mod with a new vehicle could let scripts hand it out, for example. See [Offering a module](https://github.com/Wobbly-CWAN/WobblyScript#offering-a-module-for-mod-authors).

Next: [Your first Lua script](lua-first-script.md)
