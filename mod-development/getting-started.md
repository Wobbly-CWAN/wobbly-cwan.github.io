---
title: Make your first Wobbly Life mod
---

# Make your first Wobbly Life mod

By the end of this page your own mod is running in the game. Press H and a message shows on screen. It has a settings page too.

You need to be able to copy a command into a terminal and change a line of text. Some C# helps later on.

## What you need

- **Wobbly Life on PC**, from Steam or from PC Game Pass. Both work for this page. Where a step differs, you'll find one part for each. The Game Pass game needs Windows.
- **[CWAN](https://github.com/Wobbly-CWAN/CWAN/releases/latest)**, the mod manager. On Windows, get `cwan-windows.exe`. Windows warns you the first time, because the file isn't signed. On Linux, get `cwan-mono.exe` and start it with `mono cwan-mono.exe`; CWAN's [README](https://github.com/Wobbly-CWAN/CWAN#download) says what Mono needs.
- **The [.NET SDK](https://dotnet.microsoft.com/download)**, version 8 or newer. It turns your code into a mod.
- **A text editor.** Visual Studio, VS Code and Rider all work.
- **[git](https://git-scm.com/downloads)**, which copies your repo to your PC and publishes your changes.

You'll meet two names. **BepInEx** is the mod loader: it starts with the game and loads what's in its `plugins` folder. **ModdingToolkit** is our library on top of it, with messages, menus and settings, so you don't have to work out how the game does them.

<a id="1-make-a-modded-copy-of-the-game"></a>

## 1. Make a modded instance of the game

An **instance** is a game with mods that CWAN looks after. What it is depends on where your game comes from:

| | Steam | PC Game Pass |
|---|---|---|
| Your instance | A separate copy of the game, about 2.4 GB | The game from the Xbox app itself. It can't be copied |
| Your worlds | The instance has its own. Your real worlds stay as they are | While mods are on you have separate worlds. Your Xbox worlds come back when you remove the mods |
| To play without mods | Start the game from Steam | In CWAN, choose **File > Remove all mods...** |

**Steam.** Open CWAN. The first time, if it finds one Steam game, it opens **Create modded instance** at once; otherwise pick your game in the list and click **Create modded instance**. Then click **Create instance**. It comes with BepInEx and ModdingToolkit.

**PC Game Pass.** Close the game. In CWAN, click **Manage instances...**, pick **Wobbly Life (Xbox app)** and click **Add mods**. CWAN explains what will change; click **Add mods** again and wait for "Mods are on!". This installs BepInEx and ModdingToolkit. Everyone who plays Wobbly Life on this PC then gets the mods.

When the list of mods opens, choose **File > Open instance folder**. You need that folder's path in step 4. On PC Game Pass it's the folder named `Content`, usually `C:\XboxGames\Wobbly Life\Content`.

## 2. Get the template and build it

Open [mod-template](https://github.com/Wobbly-CWAN/mod-template) and click **Use this template** to make your own repo. Then clone it, which copies it to your PC. Open a terminal in the folder where you keep your projects and run these two commands, with your GitHub name and your repo's name:

```
git clone https://github.com/jo/HelloWobbly.git
cd HelloWobbly
```

No GitHub account yet? Use **Code > Download ZIP**, unpack it, and open a terminal in the unpacked folder.

To open a terminal in a folder on Windows, open the folder in File Explorer, type `cmd` in the address bar and press Enter. On Linux, most file managers have **Open in Terminal** or **Open Terminal Here** in the right-click menu.

In your repo's folder, run:

```
dotnet build -c Release
```

The first build downloads what it needs, about 40 MB, which takes about 400 MB on disk. It should end with `Build succeeded`.

## 3. Give it a name

Close your editor, then run this with your own mod name, GitHub name and repo:

```
dotnet msbuild tools/rename.proj -p:ModName=HelloWobbly -p:ModRepo=jo/HelloWobbly
```

Use only letters and digits for `ModName`. If you have no repo yet, write the one you plan to make. The script works once, so check the name first. From here on, this page says `HelloWobbly`.

```text
HelloWobbly/
  HelloWobbly/Plugin.cs            your mod's code
  HelloWobbly/HelloWobbly.csproj   its name, version and toolkit version
  HelloWobbly.netkan               its entry in the catalog
  HelloWobblySelfTest/             optional tests; you can delete it
  AGENTS.md                        what to use for what
  .github/workflows/build.yml      builds the release on GitHub
```

## 4. Put it in the game

Close the game if it's running. Then run the command for your edition, with your instance's folder between the quotes. It builds the mod and copies it into the instance.

Steam:

```
dotnet build HelloWobbly/HelloWobbly.csproj -c Release -t:Deploy -p:Edition=Steam -p:GameDir="C:\path\to\your\instance"
```

PC Game Pass:

```
dotnet build HelloWobbly/HelloWobbly.csproj -c Release -t:Deploy -p:Edition=GamePass -p:GameDir="C:\XboxGames\Wobbly Life\Content"
```

On Linux the folder looks like `/home/you/...`. On Windows, don't end the path with a backslash: `\"` breaks the command.

Press **Play** in CWAN and load a world. On PC Game Pass you can also start the game from the Xbox app. The first start with mods takes a minute or more there, because BepInEx prepares its files.

A line at the left says "Press H to say hello." Press H.

Now open **Mods** from the pause menu and pick the **All worlds** tab. Your mod has a page there, with a switch and a choice of key.

That's a running mod.

<!-- preview: g01-notify-places.jpg -->

## 5. Change something

Open `HelloWobbly/Plugin.cs`. Find this line:

```csharp
Say("Hello from " + MyPluginInfo.PLUGIN_NAME + "!");
```

and make it yours:

```csharp
Say("Wobble wobble!");
```

<figure class="cwan-preview"><img src="previews/g03-big-text.jpg" alt="Wobble wobble! in large white letters across the middle of the screen, over the player." width="960" height="540" loading="lazy"></figure>

Next, add a setting that puts the message in the middle of the screen. It takes four small edits.

1. Under `private ConfigEntry<KeyCode> _key;` add:

   ```csharp
   private ConfigEntry<bool> _big;
   ```

2. In `Awake`, under the line that starts with `_key = BindConfig`, add:

   ```csharp
   _big = BindConfig("General", "BigText", false, "Show the message in the middle of the screen.");
   ```

3. Under `page.Choice("Key", _key, FreeKeys);` add:

   ```csharp
   page.Toggle("Big text", _big);
   ```

4. In `Say`, near the end, change `ModNotifyPlace.Feed` to:

   ```csharp
   _big.Value ? ModNotifyPlace.Center : ModNotifyPlace.Feed
   ```

Want to know what else these can do? Look up [`BindConfig`](xref:ModdingToolkit.ToolkitMod.BindConfig*), [`SettingsPage`](xref:ModdingToolkit.SettingsPage) and [`ModNotifyPlace`](xref:ModdingToolkit.ModNotifyPlace) in the reference.

Close the game, run the command from step 4 again, and press Play. Your new switch is on the mod's page.

<figure class="cwan-preview"><img src="previews/g02-settings-page.jpg" alt="The Mods window on HelloWobbly&#x27;s page, with three settings: Say hello is On, Key is H and Big text is Off." width="960" height="593" loading="lazy"></figure>

## When it doesn't work

There are two log files, and both are written fresh each time the game starts.

- **`BepInEx/LogOutput.log`** has the lines from the mod loader, ModdingToolkit and mods, including the errors they write there. It's in your instance's folder, the one from step 1.
- **Unity's `Player.log`** is where an exception that nobody catches goes on Steam. On PC Game Pass, it goes to `LogOutput.log` instead. On Windows, `Player.log` is in the same place for Steam, a modded instance and Game Pass: `%USERPROFILE%\AppData\LocalLow\RubberBandGames\Wobbly Life\Player.log`. On Linux it's inside Proton's folder, in your Steam library: `steamapps/compatdata/1211020/pfx/drive_c/users/steamuser/AppData/LocalLow/RubberBandGames/Wobbly Life/Player.log`. The Steam game and the instance share this file, so read it before you start either of them again.

| What you see | What to try |
|---|---|
| There's no log file | Steam: you started the game without mods. Start the instance, with **Play** in CWAN. PC Game Pass: mods are off. Open CWAN, which says what's missing |
| Your mod's name isn't in the log | Check that `BepInEx/plugins/HelloWobbly/HelloWobbly.dll` is in the instance. If not, the command from step 4 copied it to another folder |
| Your mod is there but does nothing | Look for lines with `Error` and your mod's name. None? Search for `Exception`: in `Player.log` on Steam, in `LogOutput.log` on PC Game Pass |
| The log says ModdingToolkit is missing or too old | Update ModdingToolkit in CWAN |
| The command says "No BepInEx folder" | The path between the quotes isn't your instance's. On PC Game Pass, check that it ends in `Content` and that you clicked **Add mods** in CWAN |
| The mod is in the folder and the log says nothing about it | The command had the wrong `Edition`. A Steam build doesn't load on PC Game Pass, and the other way round |
| The command can't copy the file | The game is still running |

In the game, F6 opens a console and F3 a debug screen with your position. [Debugging a C# mod](debugging.md) has more causes and what to do about each.

Still stuck? [Ask the people who make mods](https://github.com/orgs/Wobbly-CWAN/discussions).

## What next?

To see how a whole mod comes together, follow [Build a whole small mod](small-mod.md). It starts from the same template and ends with a finished mod.

The template's [AGENTS.md](https://github.com/Wobbly-CWAN/mod-template/blob/main/AGENTS.md#what-to-use-for-what) has a table of what to use for what: asking a question, an icon on the map, something to use with the player's own interact key (by default F, or Y on an Xbox pad), a setting for each world. It also lists the keys that are already taken. It was written for AI assistants and is just as useful for people.

Three things people look for first:

- **Where a player is, and which way they look.** `player.Position` is the body as three numbers in metres: `x` grows to the east, `y` grows upwards and `z` grows to the north. [Places in the world](places.md) shows on a map where zero is. `player.Yaw` is the way the body faces. For the camera, take the entry of `ModCameras.All` that belongs to that player and read `Camera.transform.forward`.
- **A line of text that stays and changes.** [`ModHints.Set`](xref:ModdingToolkit.ModHints.Set*) with an empty list of hints shows only your title, at the bottom of one player's view on this PC. It's cheap to call every frame. There's one line per player, and the last mod to call it wins. It can also [show keys](examples.md#keys-on-the-screen).
- **Messages go to the log.** Every `ModNotify.Show` also writes a line to `BepInEx/LogOutput.log`, so don't use it for text that changes all the time.

One thing to know before you build something big: ModdingToolkit hasn't reached version 1.0, and until then its calls can still change. [Will toolkit updates break my mod?](bring-your-mod.md#will-toolkit-updates-break-my-mod) explains what that means for your mod.

When the toolkit has nothing for your idea, you can change the game's own code while it runs. That's called patching, and `Plugin.cs` has a small example. Its patch is in a group, so if a game update breaks it, only that part of the mod switches off. [Patching](patching.md) builds one from start to finish, and [Find and inspect things in the game](inspecting.md) shows how to find what to patch. Read the game's code as much as you like, but don't publish its code or files. If you play on PC Game Pass or will release for it, read [what you can't do there](steam-and-game-pass.md#what-you-cant-do-on-game-pass) before you patch.

**When a new toolkit comes out,** raise `ToolkitVersion` in `HelloWobbly/HelloWobbly.csproj` and `min_version` in `HelloWobbly.netkan` to its version, and update ModdingToolkit in your instance with CWAN.

## A key for a command

A player can put your console command on a key with `bind`. [C# examples](examples.md#a-key-for-a-command) shows how.

## Where to save things

Which call keeps a setting for this PC or for one world is on [Saving in a C# mod](saving.md).

## Play with friends

What a friend sees of your mod, and who has to install it, is on [Multiplayer in a C# mod](multiplayer.md).

## Publish it

<a id="from-your-pc-to-a-player"></a>[Publish your mod](publishing.md) takes it from your PC to the catalog, where players can install it with CWAN.
