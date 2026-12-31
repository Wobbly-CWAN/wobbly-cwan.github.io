---
title: Make your first Wobbly Life mod
---

# Make your first Wobbly Life mod

By the end of this page your own mod is running in the game. Press H and a message shows on screen. It has a settings page too.

You need to be able to copy a command into a terminal and change a line of text. Some C# helps later on.

## What you need

- **Wobbly Life on Steam.** Mods work on PC Game Pass too, but this page uses Steam, where CWAN can give you a modded instance, a separate copy of the game to experiment in.
- **[CWAN](https://github.com/Wobbly-CWAN/CWAN/releases/latest)**, the mod manager. On Windows, get `cwan-windows.exe`. Windows warns you the first time, because the file isn't signed. On Linux, get `cwan-mono.exe` and start it with `mono cwan-mono.exe`; CWAN's [README](https://github.com/Wobbly-CWAN/CWAN#download) says what Mono needs.
- **The [.NET SDK](https://dotnet.microsoft.com/download)**, version 8 or newer. It turns your code into a mod.
- **A text editor.** Visual Studio, VS Code and Rider all work.

You'll meet two names. **BepInEx** is the mod loader: it starts with the game and loads what's in its `plugins` folder. **ModdingToolkit** is our library on top of it, with messages, menus and settings, so you don't have to work out how the game does them.

<a id="1-make-a-modded-copy-of-the-game"></a>

## 1. Make a modded instance of the game

Open CWAN. The first time, if it finds one Steam game, it opens **Create modded instance** at once; otherwise pick your game in the list and click **Create modded instance**. Then click **Create instance**. It takes about 2.4 GB and comes with BepInEx and ModdingToolkit. The instance has its own saves, so nothing you break touches your real worlds.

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

Close the game if it's running. Then, with your instance's folder between the quotes:

```
dotnet build HelloWobbly/HelloWobbly.csproj -c Release -t:Deploy -p:Edition=Steam -p:GameDir="C:\path\to\your\modded instance"
```

On Linux the folder looks like `/home/you/...`. On Windows, don't end the path with a backslash: `\"` breaks the command.

Press **Play** in CWAN and load a world. A line at the left says "Press H to say hello." Press H.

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

- **`BepInEx/LogOutput.log`** has the lines from the mod loader, ModdingToolkit and mods, including the errors they write there. It's in the instance's folder. On PC Game Pass it's in the game's folder, usually `C:\XboxGames\Wobbly Life\Content`.
- **Unity's `Player.log`** is the only one that has an exception nobody catches. On Windows, for Steam, a modded instance and Game Pass alike, it's `%USERPROFILE%\AppData\LocalLow\RubberBandGames\Wobbly Life\Player.log`. On Linux it's inside Proton's folder, in your Steam library: `steamapps/compatdata/1211020/pfx/drive_c/users/steamuser/AppData/LocalLow/RubberBandGames/Wobbly Life/Player.log`. The Steam game and the instance share this file, so read it before you start either of them again.

| What you see | What to try |
|---|---|
| There's no log file | You started the Steam game. Start the instance, with **Play** in CWAN |
| Your mod's name isn't in the log | Check that `BepInEx/plugins/HelloWobbly/HelloWobbly.dll` is in the instance. If not, step 4 went to another folder |
| Your mod is there but does nothing | Look for lines with `Error` and your mod's name. None? Search `Player.log` for `Exception` |
| The log says ModdingToolkit is missing or too old | Update ModdingToolkit in CWAN |
| Step 4 says "No BepInEx folder" | The path between the quotes isn't the modded instance's |
| Step 4 can't copy the file | The game is still running |

In the game, F6 opens a console and F3 a debug screen with your position.

Still stuck? [Ask the people who make mods](https://github.com/orgs/Wobbly-CWAN/discussions).

## What next?

The template's [AGENTS.md](https://github.com/Wobbly-CWAN/mod-template/blob/main/AGENTS.md#what-to-use-for-what) has a table of what to use for what: asking a question, an icon on the map, something to use with the player's own interact key (by default F, or Y on an Xbox pad), a setting for each world. It also lists the keys that are already taken. It was written for AI assistants and is just as useful for people.

Three things people look for first:

- **Where a player is, and which way they look.** `player.Position` is the body as three numbers in metres: `x` and `z` say where it is on the ground, and `y` is how high up it is. `player.Yaw` is the way the body faces. For the camera, take the entry of `ModCameras.All` that belongs to that player and read `Camera.transform.forward`.
- **A line of text that stays and changes.** [`ModHints.Set`](xref:ModdingToolkit.ModHints.Set*) with an empty list of hints shows only your title, at the bottom of one player's view on this PC. It's cheap to call every frame. There's one line per player, and the last mod to call it wins.
- **Messages go to the log.** Every `ModNotify.Show` also writes a line to `BepInEx/LogOutput.log`, so don't use it for text that changes all the time.

One thing to know before you build something big: ModdingToolkit hasn't reached version 1.0, and until then its calls can still change. [Will toolkit updates break my mod?](bring-your-mod.md#will-toolkit-updates-break-my-mod) explains what that means for your mod.

When the toolkit has nothing for your idea, you can change the game's own code while it runs. That's called patching, and `Plugin.cs` has a small example: one patch in a group of its own. [Examples shows a bigger one](examples.md#changing-the-games-own-code-with-a-way-out). To see what there is to patch, open `Wobbly Life_Data/Managed/Game.dll` from the instance's folder in [ILSpy](https://github.com/icsharpcode/ILSpy). Read it as much as you like, but don't publish the game's code or files. If you'll release for Game Pass too, read [what you can't do there](steam-and-game-pass.md#what-you-cant-do-on-game-pass) before you patch.

**When a new toolkit comes out,** raise `ToolkitVersion` in `HelloWobbly/HelloWobbly.csproj` and `min_version` in `HelloWobbly.netkan` to its version, and update ModdingToolkit in your instance with CWAN.

## A key for a command

Your mod doesn't need a key of its own for everything. Add a console command:

```csharp
ModConsole.Add(this, "hello", "hello: says hello.",
    call => ModNotify.Show(this, call.Player, ModNotifyPlace.Feed, "Hello!"));
```

The player opens the console with F6 and types `hello`. To put it on a key:

```
bind K hello
```

<figure class="cwan-preview"><img src="previews/g07-console-bind.jpg" alt="The console listing commands and what they do, with bind K hello typed on the input line." width="960" height="178" loading="lazy"></figure>

`bind K` shows what K does, `unbind K` takes it off, and `binds` lists them all. They stay after a restart.

- **Which keys:** Unity's key names, such as `K`, `F7`, `5` or `Keypad5`, with `ctrl+`, `shift+` and `alt+` in front, in that order. Esc, F2, F3 and F6 are refused, and so is Ctrl, Shift or Alt alone.
- **When it does nothing:** outside a world, while you type, and while a menu or a toolkit window is open. In the game's own shop, wardrobe and map screens it still works.
- **Taken keys:** `bind` tells you when the game uses the key too, and then both happen. It also finds most mods' key settings, but not one stored as a `KeyCode`, like the H in the template.
- In split screen it acts for player 1, unless the line ends with `p2`, `p3` or `p4`.

**Handle the key yourself,** as the template does, when the key is a main part of your mod and has to work for someone who never opens the console, when you need to know how long it's held, or when it should have a row on your settings page.

## Where to save things

| What you save | Use | A player who joined someone's game |
|---|---|---|
| A setting for this PC, in every world | [`BindConfig`](xref:ModdingToolkit.ToolkitMod.BindConfig*) | Has their own |
| A setting for one world | [`WorldConfig`](xref:ModdingToolkit.WorldConfig) | Reads the host's. What they set is ignored |
| More text for one world, such as a list | [`ModWorldStore`](xref:ModdingToolkit.ModWorldStore) | Nothing is loaded, and `Save` returns `false` |
| Something of a guest's own, for one world | There's no call for this yet | Keep it in memory, or in a setting for this PC |

If the host doesn't have your mod, a world setting has its default value.

You make a world setting with `WorldConfig.For(this).Bind(...)`. While no world is loaded, it isn't stored either. It doesn't throw: the log gets one warning per setting. Check `CanEdit` on `WorldConfig.For(this)` first. For `ModWorldStore`, check `CanSave`.

A setting can be on/off, a number, text or an enum. For a place, use three number settings.

## Publish it

<figure class="dia" id="from-your-pc-to-a-player">
<svg viewBox="0 0 360 338" role="img" aria-label="Four steps: you build and try the mod on your PC, a tag makes a GitHub release, one file goes into the catalog by pull request, and players install it with CWAN.">
<rect class="b" x="10" y="10" width="340" height="60" rx="10"/>
<text x="24" y="35">Your PC</text><text class="s" x="24" y="56">Build it and try it in the modded instance</text>
<path class="l" d="M180 70V84"/><path class="a" d="M180 95l-7-11h14z"/>
<rect class="b" x="10" y="96" width="340" height="60" rx="10"/>
<text x="24" y="121">Your GitHub release</text><text class="s" x="24" y="142">Push a tag; GitHub makes the zips</text>
<path class="l" d="M180 156V170"/><path class="a" d="M180 181l-7-11h14z"/>
<rect class="b" x="10" y="182" width="340" height="60" rx="10"/>
<text x="24" y="207">The catalog</text><text class="s" x="24" y="228">One small file, by pull request</text>
<path class="l" d="M180 242V256"/><path class="a" d="M180 267l-7-11h14z"/>
<rect class="hi" x="10" y="268" width="340" height="60" rx="10"/>
<text x="24" y="293">CWAN</text><text class="s" x="24" y="314">Players find your mod and install it</text>
</svg>
</figure>

You need a public GitHub repo with your mod in it. If it isn't the one you named in step 3, correct the three links and the `$kref` line in `HelloWobbly.netkan` first.

If you downloaded the ZIP, make an empty repo on GitHub. Then run `git init -b main`, `git add .`, `git commit -m "First version"`, `git remote add origin <your repo's address>` and `git push -u origin main` in the folder.

1. Write a one-line description in `HelloWobbly.netkan`. That file is your mod's entry in the catalog, and the template has filled in the rest.
2. Commit, then push a tag such as `v0.1.0`. GitHub builds the mod, makes a release with a zip for each edition, and tests your entry against it.
3. When the build has passed, open a pull request in [CWAN-NetKAN](https://github.com/Wobbly-CWAN/CWAN-NetKAN) that adds the file under `NetKAN/`.

On your first pull request the checks wait until we start them, so nothing happens at first. Once it's merged, players see your mod when they refresh CWAN. Later releases are picked up once a day.

That makes it available on Steam. For Game Pass, somebody has to try the Game Pass zip in the game first; [Bring your mod](bring-your-mod.md#getting-listed-for-game-pass) explains how that goes.

Before you publish, read [For mod authors](for-authors.md). Want an icon and screenshots? [Here's how](https://github.com/Wobbly-CWAN/mod-template#icon-and-screenshots).
