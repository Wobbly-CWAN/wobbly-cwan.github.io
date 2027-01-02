---
uid: mod-development-start
title: Mod Development
---

# Make mods for Wobbly Life

There are two ways to make things for the game. Write a mod in C#, or write a script in Lua. This page helps you pick, and tells you what you need before you start.

Already made a mod without our toolkit? You don't need it to be listed. [Bring your mod to CWAN](bring-your-mod.md).

> Console players: mods only work on PC (Steam and PC Game Pass).

## Three tools you'll meet

- **The Modding Toolkit** is our library for C# mods. It gives your mod settings pages, menus, messages and multiplayer, so you don't have to work out how the game does them.
- **WobblyScript** runs Lua scripts: small text files that make up game modes. Version 1.3 is out. Tag and Vote Kick come with it; Vote Kick also needs Host Tools. [WobblyScript in the catalog](../mods/wobblyscript/)
- **Host Tools** is a set of tools for people who host games: lobbies of up to 16 players, kick and ban, announcements, a few house rules. It's built so that only the host needs it, and everyone else joins with the plain game, no mods at all. We've tried it with players joining from Steam and from Game Pass, and not from a console yet. Playing with friends who have the plain game is one of two roads multiplayer takes here, and [the roadmap shows both](roadmap.md#multiplayer-two-roads). [Host Tools in the catalog](../mods/hosttools/)

## What you need

**For a C# mod**

- Wobbly Life on PC. Steam and PC Game Pass both work. On Steam, CWAN gives you a separate copy of the game to try things in, and you can read the game's code. On PC Game Pass, mods go into the game itself, with worlds of their own.
- [CWAN](../index.html#get-cwan), our mod manager, to set up the modded game.
- The [.NET SDK](https://dotnet.microsoft.com/download), version 8 or newer. It's free. It turns your code into a mod.
- A code editor. Visual Studio, VS Code and Rider all work.
- git, and a free GitHub account once you want to share your mod.

The first guide has [the full list](getting-started.md#what-you-need).

**For a Lua script**

- Wobbly Life on PC and a text editor. That's all: there's nothing to build.
- WobblyScript, the mod that runs scripts. Install it with CWAN like any other mod; [its page](../mods/wobblyscript/) says which editions of the game it's listed for.

**What you don't need**

- Unity, or any paid tool.
- The game's files to build a C# mod. The build downloads what it needs.
- To have made a mod before. The first guide starts from nothing.

## C# or Lua?

| | C# mod with the Modding Toolkit | Lua script with WobblyScript |
|---|---|---|
| What it is | A program the game loads when it starts. [Make your first one](getting-started.md) | A text file the host's game runs. [How scripts work](lua-scripts.md) |
| What you can make | Almost anything: new things in the world, vehicles, weather, menus, graphics. [Examples](examples.md#c-mods) | Game rules: rounds, timers, scores, tag, party games, a greeting when someone joins. [Lua examples](lua-scripts.md#what-do-you-want-to-build) |
| What you can't | Not much, but the deeper you change the game, the more work it is. [When the toolkit has no call for it](getting-started.md#what-next) | Only what scripts have calls for: players, timers, events, areas, banners, commands, settings and saved values, and with the host's permission the game's own props and vehicles, the players' cameras, time of day and weather. No new models or menus. [What it can't do](lua-scripts.md#what-it-cant-do), [every call](reference/wobblyscript/lua.md) |
| Good to know first | Some C#. [The first guide](getting-started.md) starts from nothing | A little Lua. [Your first script](lua-first-script.md) is a few lines long |
| Try it out | Build, copy into your modded game, press Play. [Step by step](getting-started.md#4-put-it-in-the-game). Later, [tests that run in the game](https://github.com/Wobbly-CWAN/mod-template#self-test-optional) | Save the file. In [dev mode](https://github.com/Wobbly-CWAN/WobblyScript#dev-mode) the game loads it again by itself |
| Alone, or with friends | Both. It depends on the mod who has to install it, and [its catalog entry says so](bring-your-mod.md#your-entry) | Both. In a game you host, only you need the script. [What was tested](https://github.com/Wobbly-CWAN/WobblyScript#what-was-tested) |
| Share it | Publish a release, add one small file to our catalog, and players install it with CWAN. [Publish your mod](publishing.md), [what we ask and promise](for-authors.md) | Zip the pack's folder and send it; the host unzips it into one folder. CWAN 1.36.5-cwan.14 and newer can install packs, but the catalog has none yet. [Sharing a pack](lua-scripts.md#sharing-a-pack) |
| Steam and Game Pass | One project builds both. Some game code needs care on Game Pass. [Steam and Game Pass](steam-and-game-pass.md) | The same script on both. [Why](steam-and-game-pass.md#lua-scripts) |
| After a game update | Can break. The catalog says which game versions your release works on, and [patch groups](examples.md#changing-the-games-own-code-with-a-way-out) keep one broken patch from taking the mod down. [More](steam-and-game-pass.md#after-a-game-update) | A script calls WobblyScript, not the game's own code. When a game update changes that code, WobblyScript is what has to be updated, and a script that uses only its calls should keep working once it is. [Why](lua-scripts.md#what-it-cant-do) |
| Today | Works. The toolkit is at 0.10, before 1.0, so its calls can still change. [What changed](https://github.com/Wobbly-CWAN/ModdingToolkit/blob/main/CHANGELOG.md), [where it's going](roadmap.md) | Works. Version 1.3 is out; CWAN installs it. [Where it's going](roadmap.md) |

**Pick C# if** you want to change how the game looks or works, or add something new to it, and you want anyone to install it with one click. Our own [Disasters](../mods/disasters/) (tornados, floods, tsunamis) and [Easy Buttons](../mods/easybuttons/) (press the red buttons with F) are C# mods.

**Pick Lua if** you want to make up games: who is "it", how long a round lasts, who wins. Tag, which comes inside WobblyScript, is one Lua script pack: one player turns green, touches someone to pass it on, and whoever stayed free the longest wins. Scripts work in your own single player world too, though a game like Tag needs a second player.

**Use both** when your game mode needs something scripts can't do yet. A C# mod can give scripts new calls, and then the game mode itself stays a short script.

### Multiplayer: pick your road

Multiplayer here goes two ways.

- **Play with everyone.** You want friends to join with the plain game: friends on a console, or friends who don't use mods. Stay on the host's side. Host Tools works that way, and so does a Lua script, [which only the host needs](lua-scripts.md#what-runs-where).
- **Build something new.** You want a custom experience where everyone who joins has the same mods and maps. That's the custom servers road. The server part isn't built yet; Map Overlay, Build Mode and WobblyScript are the pieces you can use today.

[Multiplayer: two roads](roadmap.md#multiplayer-two-roads) says more about both.

## Pick your route

<section class="route" id="csharp">

### 1. Make a C# mod

**For you if** you want to add or change something in the game and are willing to learn some C#.

**What you can make:** anything from a small helper to something big. Easy Buttons is about 500 lines. Disasters floods the island. [See real code from both](examples.md).

**How:** start from our template. It's a small mod that already works: press H in the game and a message shows. The Modding Toolkit gives you settings pages in the game's own menu, on-screen messages, console commands, map icons, multiplayer messages and more, so you don't have to work out how the game does them. One project builds for [Steam and Game Pass](steam-and-game-pass.md).

**Start here:** [Make your first mod](getting-started.md)

**State:** works today. The toolkit hasn't reached 1.0: until then a call can change between releases, and its changelog says what to use instead.

</section>

<section class="route" id="lua">

### 2. Write a Lua script

**For you if** you want custom games, for your friends or just for yourself, and would rather write a text file than set up a project.

**What you can make:** game modes and add-ons. A script can react when players join or leave, run timers, show banners, move players, colour them, add console commands, offer settings to the host and remember values for next time. With a permission from the host, it can also spawn the game's props and vehicles, respawn players, put them into vehicles, change what their camera shows, and change the time and weather. Tag is the full example, and the [Lua pages](lua-scripts.md#what-do-you-want-to-build) have shorter ones.

**How:** a script pack is a folder with a small description file and a `main.lua`. When you host, only you need WobblyScript and the pack. Friends join with the plain game. That has been tested with a second PC on the same network, not yet through a Steam or Xbox invite.

**Start here:** [Lua scripts](lua-scripts.md)

**State:** works today. WobblyScript 1.3 is out, and CWAN installs it.

</section>

<section class="route" id="extend">

### 3. Build on one of our mods

**For you if** your idea needs something one of our mods already does.

**What exists today:** [Host Tools](../mods/hosttools/) lets other mods kick, ban and read its log of what the host did ([its calls](https://github.com/Wobbly-CWAN/HostTools#for-other-mods)). Scripts can get new calls from a C# mod (comes with WobblyScript). For the other mods, their source code shows how they work inside, with no promise that it stays the same.

**Start here:** [How our mods work](mods/index.md)

**State:** Host Tools' calls are version 1. Everything else here is for reading and learning, and can change.

</section>

<section class="route" id="bring">

### 4. Bring a mod you already made

**For you if** you have a working BepInEx mod that doesn't use our toolkit.

**What you get:** one-click install and updates through CWAN, without changing your code. If you want more later: a settings page in the game's menu, and a build for Game Pass.

**Start here:** [Bring your mod to CWAN](bring-your-mod.md)

**State:** works today for Steam mods. Your repo, license and downloads stay yours.

</section>

<section class="route" id="get-listed">

### 5. Get listed

**For you if** your mod is ready and you want players to find it in CWAN and on this site.

**How:** one small text file in our catalog, sent as a pull request. Your icon and screenshots show up in the app and here, and your manual too if you wrote one.

**Start here:** [For mod authors](for-authors.md) says what we ask and what we promise. Then [Submitting a mod](https://github.com/Wobbly-CWAN/CWAN-NetKAN#submitting-a-mod).

**State:** open to any Wobbly Life mod that's yours, or whose author agreed.

</section>

## Where this is going

The game's own updates come first: when Wobbly Life changes, we bring the mod manager, the toolkit and the mods up to date before anything new. After that, a toolkit you can rely on.

Want to help, or to see what's being built? [Read the roadmap](roadmap.md).

## Look things up

- [Examples](examples.md): real code from our mods, with links to the files.
- [Reference](reference/index.md), generated from the code: the [Modding Toolkit](reference/toolkit/index.md) for C# mods, the [Lua calls](reference/wobblyscript/lua.md) for scripts.
- [Steam and Game Pass](steam-and-game-pass.md): what differs for a C# mod.
- [How our mods work](mods/index.md): every mod of ours, with links to the source.
- [What to use for what](https://github.com/Wobbly-CWAN/mod-template/blob/main/AGENTS.md#what-to-use-for-what): a table from task to toolkit call.

Stuck? [Ask the people who make mods](https://github.com/orgs/Wobbly-CWAN/discussions).
