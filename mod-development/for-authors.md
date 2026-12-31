---
title: For mod authors
---

# For mod authors

CWAN is an open source mod manager and catalog for Wobbly Life. Players pick a mod, and CWAN downloads it from where you publish it and installs it with everything it needs.

The short version:

- Your mod is listed only if you agree.
- Any license is fine, closed ones too.
- Your files stay where you [publish them](publishing.md#from-your-pc-to-a-player).
- Ask to be delisted and you will be, whatever your license says.

## Permission comes first

If you open the pull request for your own mod, that's your permission. To add somebody else's, ask them first and link their answer in the pull request. A license that allows sharing doesn't replace asking.

The mod loader, BepInEx, and its settings window are in the catalog too, because mods need them. Both are open source.

## Any license

Open source, all rights reserved, or no license at all: CWAN only links to your download, so it doesn't need the right to share your mod. Put your license in the entry's `license` field, or `restricted` for all rights reserved.

The entry itself (name, description, install instructions) is under CC0, which means anyone can copy it. That never covers your mod.

[ModdingToolkit](https://github.com/Wobbly-CWAN/ModdingToolkit) is LGPL-3.0. A mod that uses it can still have any license.

## Your downloads stay yours

- Players download your file from your own release page, so your download counter counts them. Our bot fetches releases too, to check them and record their checksums.
- The bot looks for new releases on GitHub once a day. You don't have to tell us.
- Publish wherever else you like.

Images and manuals are the exception. If you give us an icon or screenshots, we resize them and serve our own copies. If your entry points to a manual in your repo, this website shows a copy of its pages under your mod, taken from your newest release. Each page says you wrote it and links to your repo. [How to add a manual](https://github.com/Wobbly-CWAN/CWAN-NetKAN#manual).

You choose the name and links shown with your mod.

## Who gets the bug reports

| The problem | Where it goes |
|---|---|
| The mod does something wrong in the game | You, at the bug tracker in your entry |
| It installs badly, or its entry is wrong | [CWAN-NetKAN issues](https://github.com/Wobbly-CWAN/CWAN-NetKAN/issues) |
| CWAN itself misbehaves | [CWAN issues](https://github.com/Wobbly-CWAN/CWAN/issues) |
| ModdingToolkit misbehaves | [ModdingToolkit issues](https://github.com/Wobbly-CWAN/ModdingToolkit/issues) |

[What to put in a bug report](debugging.md#what-to-put-in-a-bug-report) lists what to ask a player for, the two log files included.

You don't have to support CWAN. If a player brings you an install problem, send them to us.

## Leaving

Open an issue in [CWAN-NetKAN](https://github.com/Wobbly-CWAN/CWAN-NetKAN/issues) from the account that publishes the mod. You don't need to give a reason. Then:

- The mod can't be newly installed from CWAN once a player's list has refreshed. This covers Steam and Game Pass together. If you only want the Game Pass one gone, say so.
- Your entry shrinks to a stub: the mod's identifier, the date, and a note that you asked for it. The description, links, your name, the pictures and the manual pages go. The identifier stays reserved, so you can come back.
- Players who have the mod get a short note that you took it down. They can keep it or remove it; CWAN won't delete it for them.

We can't undo history. The catalog and its pictures are in public git repositories, where old versions stay visible and other people may have copies.

## Who runs CWAN

CWAN is one person's hobby project. It isn't affiliated with RubberBandGames, who make Wobbly Life, or with the CKAN team, whose mod manager it's built on. All of it is [on GitHub](https://github.com/Wobbly-CWAN).

For anything you'd rather not say in public: [wobbly-cwan@googlegroups.com](mailto:wobbly-cwan@googlegroups.com).

## What if CWAN stops?

Your mod isn't affected. It's still on your page, and what players have installed keeps working without our servers. The catalog, the mod manager and the toolkit are all open source, so anyone can carry on from a copy, and players can point CWAN at another catalog in its settings.
