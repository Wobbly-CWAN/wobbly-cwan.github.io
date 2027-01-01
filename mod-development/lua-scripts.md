---
title: Lua scripts
---

# Lua scripts

**WobblyScript 1.1 is out.** Install it with CWAN: find [WobblyScript](../mods/wobblyscript/) in the list, press Install, then Apply changes. Its page says which editions of the game it's listed for. It needs game version 1.2.

WobblyScript is a mod that runs small Lua programs inside Wobbly Life. A program and its files are called a **script pack**. A pack can add a game mode, such as a race or a round of tag, or something that runs all the time, such as a greeting for everyone who joins.

Only the host needs WobblyScript and the pack. Friends can join with the plain game, because the host's PC runs the world for everybody. So far that has been tested with a second PC on the same network, which had neither WobblyScript nor ModdingToolkit. Joining through a Steam or Xbox invite hasn't been tried yet.

<figure class="dia" id="what-runs-where">
<svg viewBox="0 0 360 335" role="img" aria-label="The host's PC runs WobblyScript, your script pack and the world. Friends with the plain game and friends with mods both see the result. A C# mod runs on each PC that installed it.">
<rect class="hi" x="10" y="10" width="340" height="84" rx="10"/>
<text x="24" y="36">The host's PC</text><text class="s" x="24" y="58">WobblyScript and your script pack</text><text class="s" x="24" y="78">The world, for everybody</text>
<path class="l" d="M92 94V130M268 94V130"/><path class="a" d="M92 144l-7-14h14zM268 144l-7-14h14z"/>
<rect class="b" x="10" y="146" width="165" height="82" rx="10"/>
<text x="22" y="170">Friend, no mods</text><text class="s" x="22" y="191">Sees banners, colours</text><text class="s" x="22" y="210">and can be moved</text>
<rect class="b" x="185" y="146" width="165" height="82" rx="10"/>
<text x="197" y="170">Friend with mods</text><text class="s" x="197" y="191">Sees the same, and</text><text class="s" x="197" y="210">can type commands</text>
<rect class="b" x="10" y="252" width="340" height="72" rx="10"/>
<text x="24" y="278">A C# mod is different</text><text class="s" x="24" y="300">It runs on each PC that installed it.</text>
</svg>
<figcaption>A friend can type your pack's commands only if you made them for everyone, and only with ModdingToolkit installed.</figcaption>
</figure>

## Who it's for

It's a good fit if you want to make up games for your friends and would rather not set up a C# project. If you've scripted in another game, much of this will look familiar. The language is Lua 5.2.

## A small pack

A pack is a folder inside `CWAN/scripts/`, in the folder of the game you play with mods. The smallest useful one has two files:

```
CWAN/scripts/party/
  wobblyscript.json
  server/main.lua
```

How to find the game's folder:

- **Steam:** in CWAN, press **Manage instances...**, right-click your modded instance (a separate copy of the game for mods) and choose **Open folder**. That's the modded instance. The folder Steam opens is the plain game, and a pack there never loads.
- **PC Game Pass:** mods go into the game itself, so there's no copy. Use the folder named `Content` inside the game's folder in `XboxGames`, for example `C:\XboxGames\Wobbly Life\Content`.

If there's no `scripts` folder inside `CWAN` yet, make it. The names have to match exactly.

> [!WARNING]
> On PC Game Pass, update CWAN to 1.36.5-cwan.13 or newer before you use **File > Remove all mods...**. From that version on, your packs stay. Older versions also delete the packs in `CWAN/scripts`. A repair or a reinstall in the Xbox app can still delete everything in the game's folder, so keep a copy of your packs somewhere else.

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

When something is wrong in this file, the pack doesn't load, and `ws errors` doesn't mention it. Type `ws list` in the console (F6). It shows the reason, for example `party Refused: version must have 2 to 4 numbers`. Fix the file, then load the world again.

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

`"wobblyscript": "1.0"` is the oldest version that can run the pack. A pack that uses calls added in 1.1.0 says `"1.1"`.

When the host starts the mode, `on_start` runs. It counts once a second, and after three seconds everyone sees a banner. The `nil` means "all players"; put a player there and only they see it.

<figure class="cwan-preview"><img src="previews/g04-lua-banner.jpg" alt="A banner reading Three seconds in, with a large yellow exclamation mark." width="683" height="360" loading="lazy"></figure>

You don't have to tidy up after a mode. Its timers and events stop when it does.

There are two ways to play it. On your own, switch the pack on for a world under **Mods** in the pause menu, then load that world again. With friends, open **Play World** on the main menu, press **Custom Game**, and tick the pack in the **Custom Multiplayer Game** window before you start hosting. In both, `mode round` in the console (F6) starts the round and `mode none` stops it. You can also pick the game mode under **Mods** in the pause menu.

The [WobblyScript README](https://github.com/Wobbly-CWAN/WobblyScript#writing-a-pack) has the rest: players, events, commands, and code shared between files.

What friends without mods see and can't do is on [its own page](../mods/wobblyscript/manual/players-without-mods/index.html).

## When something goes wrong

- `ws errors` in the console (F6) shows the last errors of each pack, typing mistakes in the Lua included. `ws list` shows every pack and whether it runs. If a pack was refused, the reason is there.
- The log is `BepInEx/LogOutput.log` in the same game folder. `log.info` writes there.
- Dev mode loads your packs again when you save a script. The running mode stops, so start it again with `mode round`. To switch dev mode on, close the game, set `DevMode = true` under `[Dev]` in `BepInEx/config/cwan.wobblyscript.cfg`, and start the game. The file is there after the game has started once with WobblyScript.
- You can't run a pack without the game. A Lua 5.2 compiler finds typing mistakes, `luac -p server/main.lua`, but not a wrong call or a wrong name.
- With dev mode on, `ws run <pack> <lua>` tries one line in a running pack. Every `"` on that line needs its partner.
- Timers and `wait` keep running while the pause menu is open.
- A known problem: on one Windows PC with the Steam version, loading a pack took about 2.4 seconds now and then instead of a few milliseconds, and the game waits while packs load.

## What goes in wobblyscript.json

| Field | Needed | What it is |
|---|---|---|
| `id` | yes | The folder's name. Small letters, digits, `_`, `.` and `-`, starting with a letter or digit, up to 64 |
| `name` | yes | What the host sees, up to 64 characters |
| `version` | yes | Your pack's version, 2 to 4 numbers: `0.1.0` |
| `wobblyscript` | yes | The oldest WobblyScript version that can run it |
| `modes` | no | The game modes, each with an `id` and a `name` |
| `settings` | no | Up to 12 settings for the host, each a `toggle` or a `choice` |
| `uses` | no | Modules from other mods, with the major version |
| `optional` | no | Modules the pack can do without. Needs `"wobblyscript": "1.1"` or newer |
| `grants` | no | [Permissions](#permissions) the host has to allow |

Settings look like this. `settings.get("gather")` gives `true` or `false` for a `toggle`, and `settings.get("minutes")` gives the text of the chosen value for a `choice`:

```json
"settings": [
  { "id": "minutes", "name": "Round length", "type": "choice", "values": ["2", "5"], "labels": ["2 min", "5 min"], "default": "2" },
  { "id": "gather", "name": "Gather everyone", "type": "toggle", "default": true }
]
```

## Permissions

A pack that spawns things, respawns players or changes the weather lists a permission for it in `grants`:

```json
"grants": [ "spawn", "players.control", "world.weather" ]
```

The host sees a checkbox for each one, "Allow (pack name): (what it covers)", in the **Custom Multiplayer Game** window and on the world's page under pause > Mods. The answer is remembered on that PC, and the host can take it back while the pack runs.

| Permission | What the checkbox says | Calls |
|---|---|---|
| `spawn` | spawn props and vehicles (some, like potions, affect players) | `world.spawn`, `object:move`, `object:fix`, `object:loosen` |
| `players.control` | respawn players and shake their cameras | `player:respawn`, `player:shake` |
| `world.weather` | change the time of day and the weather, and start new days | `world.set_hour`, `world.set_weather` |

Without the tick the pack still loads. These calls then fail with `not allowed`, and the log says whether the manifest or the host is missing the permission. Modules from other mods can have permissions of their own.

[Kinds you can spawn](../mods/wobblyscript/manual/spawn-ids/index.html) lists the 209 things `world.spawn` knows, and `ws spawnables` in the console (F6) shows what your game version has.

## Places in the world

[!INCLUDE [](includes/places-island.md)]

<!-- preview: g08-debug-screen.jpg -->

**To find a place's numbers,** stand there and type `pos` in the console (F6). Or press F3: the debug screen shows your position, and F3 held with C copies it. You get a line like `tp 300.0 32.0 -11.0`; the three numbers are `x`, `y` and `z`.

<figure class="dia">
<svg viewBox="66 225 324 130" role="img" aria-label="A player standing on the ground. player:position() is a point in the body. player:teleport() takes the point at the feet.">
<path class="l" d="M72 345H384"/>
<rect class="p" x="85" y="312" width="14" height="33"/><rect class="p" x="111" y="312" width="14" height="33"/>
<rect class="p" x="75" y="235" width="60" height="90" rx="30"/>
<circle class="e" cx="95" cy="262" r="4"/><circle class="e" cx="115" cy="262" r="4"/>
<path class="l" d="M135 275.6L168 262M105 345L111 342.8M125 337.7L168 322"/>
<path class="n" d="M105 288L135 275.6M111 342.8L125 337.7"/>
<circle class="e" cx="105" cy="288" r="5"/><circle class="a" cx="105" cy="345" r="5"/>
<text x="174" y="252">Body</text><text class="m" style="font-size:13px" x="174" y="269">player:position()</text>
<text x="174" y="312">Feet</text><text class="m" style="font-size:13px" x="174" y="329">player:teleport(x, y, z)</text>
</svg>
<figcaption>In C#, <code>player.Position</code> is the body and <code>Teleport</code> takes the feet.</figcaption>
</figure>

**Body and feet.** `player:position()` gives the player's body. It can also give nil, when the player has no body right now, so check for that. `player:teleport(x, y, z)` puts the player's feet at the place. The two aren't at the same height, so teleporting someone to their own `position()` doesn't leave them exactly where they were.

**To check whether someone is near a spot,** compare `x` and `z` for the distance on the ground, and `y` separately.

### Space has its own zero

[!INCLUDE [](includes/places-space.md)]

**Know which map you're on.** A place you wrote down on the island is wrong in Space, and the other way round. WobblyScript has no call that tells a script which map it's on, so write in your pack's description which map its places are for. A C# mod can read [`ModWorld.Kind`](xref:ModdingToolkit.ModWorld.Kind).

## Banners: what to watch for

- The same text within 10 seconds is refused, unless you give it a key: `notify.banner(nil, "Ann has the hill", { replace = "hill" })`. [All the limits](reference/wobblyscript/lua/notify.md#notify.banner).
- Banners read rich text, so a name with `<` or `>` in it can change how the banner looks. Take them out first: `local name = string.gsub(player.name, "[<>]", "")`
- In `on_stop`, show one banner at most. If another banner went out in the last 4 seconds, it has to wait, and waiting banners are dropped when the mode ends. So don't put anything there that players must see.

## A key for your command

A pack can add console commands with [`commands.register`](reference/wobblyscript/lua/commands.md#commands.register). The host can put one on a key. Type this once in the console (F6):

```
bind K cmd hill
```

Now K runs your pack's `hill` command. The key is saved. [More about `bind`](examples.md#a-key-for-a-command).

## A full example: Tag

Tag comes with WobblyScript, and it's an ordinary script pack. One player turns green, loses their outfit for the time being and is "it". Touch someone and they're "it" instead. When the round ends, whoever was free the longest wins.

It's a good one to read once you've got the small pack working, because it uses calls most party games need:

- **Colour a player.** [`player:tint(0, 1, 0)`](reference/wobblyscript/lua/player.md#player:tint) turns their body green, and `player:tint(nil)` takes it back. Clothes keep their own colours, so a full outfit can hide most of it. That's why Tag also calls [`player:outfit(false)`](reference/wobblyscript/lua/player.md#player:outfit), which takes the outfit off until you give it back.
- **Move a player.** [`player:teleport(x, y, z)`](reference/wobblyscript/lua/player.md#player:teleport) puts them somewhere else. [`player:free_spots(4)`](reference/wobblyscript/lua/player.md#player:free_spots) finds open places next to them first.
- **Check on a player.** [`player.is_dead`](reference/wobblyscript/lua/player.md#player.is_dead), [`player.is_seated`](reference/wobblyscript/lua/player.md#player.is_seated) and a few more tell you what state the player is in. They have no brackets, and they can be `nil` when the game can't say, so write `if player.is_dead == true then`.
- **Give the host settings.** List them in `wobblyscript.json`, and read them with [`settings.get`](reference/wobblyscript/lua/settings.md#settings.get). An on/off setting gives you `true` or `false`; a choice gives you text, so for a number write `tonumber(settings.get("minutes"))`. Tag has four, among them how long a round lasts and how big the play area is.

All of them are in the [Lua calls reference](reference/wobblyscript/lua.md).

Friends without mods see the green body and the messages too. The files are in [Packs/tag](https://github.com/Wobbly-CWAN/WobblyScript/tree/v1.1.0/Packs/tag).

## What it can't do

- **Reach your files or the internet.** Scripts run shut off from the rest of the PC. That's what makes it safer to try a pack from someone you don't know.
- **Run on your friends' PCs.** Everything happens on the host. A script can't add a menu, a key or a new model to anybody's game. It can spawn props and vehicles the game already has.
- **Call the game's own code.** A script can only use the calls WobblyScript gives it. Other mods can add more: [see below](#calls-from-other-mods). For anything deeper, write a C# mod. This also means that when a game update changes the game's code, WobblyScript is what has to be updated, and a script that uses only its calls should keep working once it is.
- **Freeze your game with an endless loop.** A script that takes too long at once is stopped. A pack that keeps failing stays off until you go back to the main menu.
- **Work from the game's own Host button.** A game started that way runs no packs.

One tip: friends without mods have no console, so don't build a game around typed commands.

WobblyScript's calls can still change until version 2.0. From 2.0 on they stay the same, and a script that works then keeps working.

Scripts change once more in 1.2.0. What you write for 1.0 or 1.1 will need changes then.

## Calls from other mods

A mod can give scripts more calls. [Host Tools](../mods/hosttools/) does. Its modules are `hosttools.info`, `hosttools.emotes`, `hosttools.kick` and `hosttools.ban`, and its [list of script calls](https://github.com/Wobbly-CWAN/HostTools/blob/v0.3.0/docs/script-calls.md) says what each one does. List a module under `uses` in your manifest and get it with `use(name, major)`. The host needs that mod too.

## Sharing a pack

A pack is one folder. To share it, zip the folder and send it. Whoever hosts unzips it into `CWAN/scripts/` in their game folder, so that the files end up in `CWAN/scripts/<id>/`. Then they switch it on like any other pack. Friends who only join don't need the pack at all.

A few things to get right before you send it:

- The folder's name is the pack's `id`. Keep them the same, or it won't load.
- Give it a `version` in `wobblyscript.json`, and raise it when you change something.
- A pack can be up to 64 files and 1 MB.
- If your pack uses a module from another mod, say so. The host needs that mod too.

A public GitHub repo with a zip in its releases is a good place to publish a pack. People can see what changed, and you can link it in [Discussions](https://github.com/orgs/Wobbly-CWAN/discussions).

**In the catalog?** Not yet. We want packs to be listed like mods, so that a host installs one with a click in CWAN. The catalog's format already allows it, but the mod manager can't put files in the scripts folder yet. Until then, share the pack as a zip.

Writing a C# mod instead? [Publish your mod](publishing.md) shows how a mod gets listed.

## Adding calls of your own

If you write C# mods, yours can offer a module that scripts use. A vehicle mod could let scripts hand out cars, for example. See [Offering a module](https://github.com/Wobbly-CWAN/WobblyScript#offering-a-module-for-mod-authors).
