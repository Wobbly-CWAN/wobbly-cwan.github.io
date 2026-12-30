---
title: Make your first Wobbly Life mod
---

# Make your first Wobbly Life mod

By the end of this page your own mod is running in the game. Press H and a message shows on screen. It has a settings page too.

You need to be able to copy a command into a terminal and change a line of text. Some C# helps later on.

## What you need

- **Wobbly Life on Steam.** Mods work on PC Game Pass too, but this page uses Steam, where CWAN can give you a separate copy of the game to experiment in.
- **[CWAN](https://github.com/Wobbly-CWAN/CWAN/releases/latest)**, the mod manager. On Windows, get `cwan-windows.exe`. Windows warns you the first time, because the file isn't signed. On Linux, get `cwan-mono.exe` and start it with `mono cwan-mono.exe`; CWAN's [README](https://github.com/Wobbly-CWAN/CWAN#download) says what Mono needs.
- **The [.NET SDK](https://dotnet.microsoft.com/download)**, version 8 or newer. It turns your code into a mod.
- **A text editor.** Visual Studio, VS Code and Rider all work.

You'll meet two names. **BepInEx** is the mod loader: it starts with the game and loads what's in its `plugins` folder. **ModdingToolkit** is our library on top of it, with messages, menus and settings, so you don't have to work out how the game does them.

## 1. Make a modded copy of the game

Open CWAN. The first time, it lists the Wobbly Life installs it found. Pick your game and click **Create modded instance**, then **Create instance**. It takes about 2.4 GB and comes with BepInEx and ModdingToolkit. The copy has its own saves, so nothing you break touches your real worlds.

When the list of mods opens, choose **File > Open instance folder**. You need that folder's path in step 4.

## 2. Get the template and build it

Open [mod-template](https://github.com/Wobbly-CWAN/mod-template) and click **Use this template** to make your own repo, then clone it. No GitHub account yet? Use **Code > Download ZIP** and unpack it.

Open a terminal in that folder and run:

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

## 4. Put it in the game

Close the game if it's running. Then, with your copy's folder between the quotes:

```
dotnet build HelloWobbly/HelloWobbly.csproj -c Release -t:Deploy -p:Edition=Steam -p:GameDir="C:\path\to\your\modded copy"
```

On Linux the folder looks like `/home/you/...`. On Windows, don't end the path with a backslash: `\"` breaks the command.

Press **Play** in CWAN and load a world. A line at the left says "Press H to say hello." Press H.

Now open **Mods** from the pause menu and pick the **All worlds** tab. Your mod has a page there, with a switch and a choice of key.

That's a running mod.

## 5. Change something

Open `HelloWobbly/Plugin.cs`. Find this line:

```csharp
Say("Hello from " + MyPluginInfo.PLUGIN_NAME + "!");
```

and make it yours:

```csharp
Say("Wobble wobble!");
```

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

## When it doesn't work

Look in `BepInEx/LogOutput.log` in the copy's folder. It's written fresh each time the game starts.

| What you see | What to try |
|---|---|
| There's no log file | You started the Steam game. Start the copy, with **Play** in CWAN |
| Your mod's name isn't in the log | Check that `BepInEx/plugins/HelloWobbly/HelloWobbly.dll` is in the copy. If not, step 4 went to another folder |
| Your mod is there but does nothing | Look for lines with `Error` and your mod's name |
| The log says ModdingToolkit is missing or too old | Update ModdingToolkit in CWAN |
| Step 4 says "No BepInEx folder" | The path between the quotes isn't the modded copy's |
| Step 4 can't copy the file | The game is still running |

In the game, F6 opens a console and F3 a debug screen.

Still stuck? [Ask the people who make mods](https://github.com/orgs/Wobbly-CWAN/discussions).

## What next?

The template's [AGENTS.md](https://github.com/Wobbly-CWAN/mod-template/blob/main/AGENTS.md#what-to-use-for-what) has a table of what to use for what: asking a question, an icon on the map, something to press F on, a setting for each world. It also lists the keys that are already taken. It was written for AI assistants and is just as useful for people.

One thing to know before you build something big: ModdingToolkit hasn't reached version 1.0, and until then its calls can still change. [Will toolkit updates break my mod?](bring-your-mod.md#will-toolkit-updates-break-my-mod) explains what that means for your mod.

When the toolkit has nothing for your idea, you can change the game's own code while it runs. That's called patching, and `Plugin.cs` has a small example: one patch in a group of its own. [Examples shows a bigger one](examples.md#changing-the-games-own-code-with-a-way-out). To see what there is to patch, open `Wobbly Life_Data/Managed/Game.dll` from the copy's folder in [ILSpy](https://github.com/icsharpcode/ILSpy). Read it as much as you like, but don't publish the game's code or files. If you'll release for Game Pass too, read [what you can't do there](steam-and-game-pass.md#what-you-cant-do-on-game-pass) before you patch.

## Publish it

You need a public GitHub repo with your mod in it. If it isn't the one you named in step 3, correct the three links and the `$kref` line in `HelloWobbly.netkan` first.

1. Write a one-line description in `HelloWobbly.netkan`. That file is your mod's entry in the catalog, and the template has filled in the rest.
2. Commit, then push a tag such as `v0.1.0`. GitHub builds the mod, makes a release with a zip for each edition, and tests your entry against it.
3. When the build has passed, open a pull request in [CWAN-NetKAN](https://github.com/Wobbly-CWAN/CWAN-NetKAN) that adds the file under `NetKAN/`.

On your first pull request the checks wait until we start them, so don't worry when nothing happens at first. Once it's merged, players see your mod when they refresh CWAN. Later releases are picked up once a day.

That makes it available on Steam. For Game Pass, somebody has to try the Game Pass zip in the game first; [Bring your mod](bring-your-mod.md#getting-listed-for-game-pass) explains how that goes.

Before you publish, read [For mod authors](for-authors.md). Want an icon and screenshots? [Here's how](https://github.com/Wobbly-CWAN/mod-template#icon-and-screenshots).
