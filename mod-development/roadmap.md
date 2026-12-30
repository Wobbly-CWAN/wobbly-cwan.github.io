---
title: Roadmap
---

# Roadmap

Last updated: 30 December 2026.

This page is for you if you'd like to help, or just want to know where things are heading. It isn't a list of promises. We're a small hobby project, and nothing here has a date.

## What the core developers work on, in order

1. **Keeping up with the game.** When Wobbly Life gets an update, the mod manager, the Modding Toolkit and the listed mods are brought up to date first. Everything else waits.<br>
   *Why first:* a mod that doesn't start helps nobody.
2. **A stable Modding Toolkit.** The toolkit is at 0.7 and its calls can still change. We're reviewing all of them, and then 1.0 freezes them, so a mod you write keeps working when the toolkit updates.<br>
   *Why before the rest:* every C# mod stands on it, ours and yours.
3. **Stable infrastructure.** The mod manager (a simpler window with pictures and an update queue is being built), the catalog, both editions of the game, a signed Windows app, and this site with its docs.<br>
   *Why before new mods:* players have to be able to install a mod before a new one is worth making.
4. **Tools for hosts and game modes.** Host Tools on its way to 1.0, and WobblyScript, whose first release (1.0, with Tag) is out. Its calls can still change until 2.0, which freezes them. <br>
   *Why next:* they let other people make things without us.
5. **Game Pass versions of our mods** that are Steam-only today.
6. **Our own mods:** more disasters, Build Mode, the graphics overhaul.

**How the order is decided.** What unblocks the most people comes first: the game's own updates, then a toolkit and tools you can rely on. After that we look at what's asked for most in [Discussions](https://github.com/orgs/Wobbly-CWAN/discussions). A thumbs-up on an idea helps us see that, and it doesn't bind anyone. Maybe you want one mod and somebody else wants another one more; we can't make both at once. You're free to build what we aren't getting to, and the rest of this page is about that.

## Multiplayer: two roads

Multiplayer mods here go two ways on purpose, like a fork in the road.

**Host Tools: play with everyone.** A lot of people want to play with friends who are on a console, or who don't know how to mod the game. Host Tools is for them. Only the host installs it, and it adds as much as it can on the host's side, so every player in the game benefits, with mods or without.

**Custom servers: build something new.** This is the opposite road: new server infrastructure built around custom experiences, where everyone who joins has the same mods and maps. The server part isn't built yet. The pieces it will stand on are being built now, and you can use them today:

- **Map Overlay** is the base for custom maps: maps that sit on top of the game's own island.
- **Build Mode** edits the map. Today it works in single player and split screen.
- **WobblyScript** runs game modes written as Lua scripts.

*Help that fits:* host games with Host Tools and tell us what a host still can't do; build maps and game modes and tell us what's missing; if you know networking in Unity games, talk to us. *Start:* [Discussions](https://github.com/orgs/Wobbly-CWAN/discussions).

## Where help is wanted

### Good places to start

- **Make a small mod and tell us where the guide lost you.** *State:* the guide is new and few people have followed it.<br>*Help that fits:* an hour of your time and honest notes.<br>*Start:* [Make your first mod](getting-started.md), then post in [Discussions](https://github.com/orgs/Wobbly-CWAN/discussions).
- **List a mod you already made.** *State:* open, and no mod from outside the project has gone through it yet, so you'd be testing the path for everyone after you.<br>*Help that fits:* your mod, and patience with us.<br>*Start:* [Bring your mod to CWAN](bring-your-mod.md).
- **Pictures.** *State:* some mods in the catalog have no icon or screenshots, and they look empty in the app and on this site.<br>*Help that fits:* screenshots of a mod in the game, taken the way [the template describes](https://github.com/Wobbly-CWAN/mod-template#icon-and-screenshots).<br>*Start:* a pull request to [CWAN-NetKAN](https://github.com/Wobbly-CWAN/CWAN-NetKAN#images-icon-and-screenshots), with the author's OK.

### Being built: try it and tell us

- **Mods on PC Game Pass.** *State:* the toolkit and a few mods are listed for Game Pass; others build for it and nobody has played them there.<br>*Help that fits:* you have Game Pass, you install a mod's Game Pass zip and report what works.<br>*Start:* [Steam and Game Pass](steam-and-game-pass.md), then the mod's issue tracker.
- **Host Tools with real friends.** *State:* released for Steam; tested by programs on two PCs, less by people. Joining from a console hasn't been tried.<br>*Help that fits:* host a game for more than four, with friends on other platforms if you have them, and report.<br>*Start:* [Host Tools](../mods/hosttools/), issues to [its tracker](https://github.com/Wobbly-CWAN/HostTools/issues). Why only the host needs it: [Multiplayer: two roads](#multiplayer-two-roads).
- **WobblyScript.** *State:* version 1.0 is out, tested by programs more than by people. Joining through a Steam or Xbox invite hasn't been tried.<br>*Help that fits:* install it with CWAN, play Tag with friends and tell us what happens; write a pack and tell us which calls your game mode misses.<br>*Start:* [Lua scripts](lua-scripts.md), issues to [its tracker](https://github.com/Wobbly-CWAN/WobblyScript/issues).
- **The toolkit's calls, before they freeze.** *State:* being reviewed for 1.0.<br>*Help that fits:* you've written a mod with the toolkit and something felt awkward or missing. Say so now; after 1.0 it's much harder to change.<br>*Start:* [the reference](reference/index.md), then Discussions. Bugs go to the [toolkit's tracker](https://github.com/Wobbly-CWAN/ModdingToolkit/issues).
- **Script packs in the catalog.** *State:* being designed. The catalog's format fits; the mod manager needs a change.<br>*Help that fits:* an opinion on how you'd want to find and install a pack; C# in the mod manager's repo.<br>*Start:* Discussions, and [CWAN](https://github.com/Wobbly-CWAN/CWAN).

Have an idea that isn't here? Mod ideas go in the [Ideas category](https://github.com/orgs/Wobbly-CWAN/discussions/categories/ideas).

## How contributing works here

- **Talk first for anything big.** A post in [Discussions](https://github.com/orgs/Wobbly-CWAN/discussions) before you start saves you from building something that's already half done, or that we'd do differently.
- **Bugs go to the issue tracker** of the repo they're in. Stuck while making a mod? That's a question for Discussions.
- **Pull requests are welcome** on the public repos. Each repo's `LICENSE` file says under which license your change goes in.
