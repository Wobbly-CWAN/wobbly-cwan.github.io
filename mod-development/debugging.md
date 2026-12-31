---
title: Debugging a C# mod
---

# Debugging a C# mod

Your mod doesn't load, does nothing, or breaks something. This guide goes from the quickest check to the most thorough one: the log first, then a debugger, a program that stops the game in the middle of your code.

- [Which problem do you have?](#which-problem-do-you-have)
- [The two log files](#the-two-log-files)
- [Write to the log](#write-to-the-log)
- [Read an exception](#read-an-exception)
- [The mod doesn't load](#the-mod-doesnt-load)
- [A patch doesn't run](#a-patch-doesnt-run)
- [It works on one edition or version only](#it-works-on-one-edition-or-version-only)
- [Attach a debugger](#attach-a-debugger)
- [What to put in a bug report](#what-to-put-in-a-bug-report)

## Which problem do you have?

| What you see | Start here |
|---|---|
| There's no new `LogOutput.log` after starting the game | BepInEx didn't start. Did you start your instance, with **Play** in CWAN? On PC Game Pass, open CWAN first: if mods are off, it says so and can turn them on. Then check that `winhttp.dll` is in its folder. An antivirus sometimes removes it |
| The log doesn't have a `Loading [Your Mod ...]` line | [The mod doesn't load](#the-mod-doesnt-load) |
| It loads, and one feature does nothing | [A patch doesn't run](#a-patch-doesnt-run) |
| It stops working after a while, or `Update` seems dead | Look for an exception, in [the log file for your edition](#where-an-uncaught-exception-goes) |
| It works for you and not for somebody else | [One edition or version only](#it-works-on-one-edition-or-version-only) |
| It runs, and the result is wrong | [Log the values](#write-to-the-log), or [attach a debugger](#attach-a-debugger) |

## The two log files

**`BepInEx/LogOutput.log`**, in the folder of the game you play with mods, is BepInEx's log. It has the list of plugins and everything mods write. It starts empty each time the game starts.

In CWAN, **File > Open instance folder** opens that folder. On PC Game Pass it's the `Content` folder of the game, usually `C:\XboxGames\Wobbly Life\Content`.

**`Player.log`** is Unity's own log.

- Windows, both editions: `%USERPROFILE%\AppData\LocalLow\RubberBandGames\Wobbly Life\Player.log`. Paste that into the Explorer's address bar.
- Linux: `steamapps/compatdata/1211020/pfx/drive_c/users/steamuser/AppData/LocalLow/RubberBandGames/Wobbly Life/Player.log`, in the Steam library that has the game.

`Player-prev.log` next to it is from the time before. All your instances and the normal game share these two files, so copy one you want to keep before you start the game again.

### Where an uncaught exception goes

An exception that your code doesn't catch ends up in a different file on each edition:

| Edition | Look in |
|---|---|
| Steam | `Player.log`. There's nothing about it in `LogOutput.log` |
| PC Game Pass | `BepInEx/LogOutput.log`. There's nothing about it in `Player.log` |

We tried this on game 1.2 with exceptions in `Awake`, in `Update`, in a patch and in a coroutine. All four went to the same file.

On Steam, you can have everything in one file. On PC Game Pass you don't need this for exceptions, and we haven't tried it there. Close the game, open `BepInEx/config/BepInEx.cfg` in your instance, and set this under `[Logging.Disk]`:

```ini
WriteUnityLog = true
```

From then on Unity's messages are in `LogOutput.log` too. The game writes many lines of its own, so switch it on only in the instance you develop in.

On both editions you can also have the log in a window next to the game: `Enabled = true` under `[Logging.Console]` in the same file. Clicking into that window selects text, and Windows then holds the game until you press Esc or Enter. If the game seems frozen, check that first.

## Write to the log

A class that derives from `ToolkitMod` has `Log`. Your other classes use [`Plugin.L`](inspecting.md#two-things-your-project-needs).

```csharp
Log.LogInfo($"price {house.houseCost} for {player.Name}");
Log.LogWarning("no house here, skipping");
Log.LogError("couldn't read the list: " + e);
```

- **Write the values.** "got here" helps once. "got here, speed 12.4, grounded False" often answers the question.
- **Write the whole exception**, `e` and not `e.Message`. The message alone doesn't say where it happened.
- **Not every frame.** At 60 frames a second, a line in `Update` fills the log. Log when a value changes, or use `Log.LogOnce("key", "message")`, which writes the same key once.
- **`LogDebug` isn't in the file** unless you add `Debug` to `LogLevels` under `[Logging.Disk]` in `BepInEx.cfg`. That makes it good for lines you want to leave in.
- **For a value that changes all the time**, use [the debug screen](inspecting.md#what-the-toolkit-shows-you) instead of the log.

Wrap code the game calls, such as the body of a patch, in [`ModSafe.Run`](xref:ModdingToolkit.ModSafe.Run*). An error then stays in your mod, and the toolkit logs the first one of each kind with its details.

Leave names and account numbers of players out of your log lines. People post their logs in public.

## Read an exception

An exception in the log looks like this. The mod and its methods are made up; the layout is what the Steam edition writes.

```text
NullReferenceException: Object reference not set to an instance of an object
  at HelloWobbly.PriceTag.TextFor (BuyHouseSign sign) [0x00012] in <5f0c2d6e...>:0
  at HelloWobbly.PriceTag.Refresh () [0x00021] in <5f0c2d6e...>:0
  at HelloWobbly.Plugin.Update () [0x0000a] in <5f0c2d6e...>:0
```

1. **The first line** says what went wrong. This one means: something was `null`, and the code used it anyway.
2. **The line below it** says where: in `TextFor`.
3. **The lines after that** say how the game got there, latest first. `Update` called `Refresh`, which called `TextFor`.
4. **Find the first line with your mod's name.** If the top lines are the game's or Unity's, your code probably gave them something they couldn't use.

So: what in `TextFor` can be `null`? `sign`, or the house the sign belongs to. A sign without a house explains it. Check for that, and log it when it happens.

The numbers in brackets are positions in the compiled code. On Steam you get file names and line numbers instead if the `.pdb` file is next to your DLL. `-t:Deploy` copies it for you. We haven't tried that on Game Pass. There, the method names in the exception show you where to look.

On Game Pass the first line looks different. It starts with your mod's name, and for `Awake`, `Update` and the like it names the method:

```text
[Error  :Hello Wobbly] Awake threw: System.InvalidOperationException: ...
```

An exception in a coroutine has `Exception in IL2CPP-to-Managed trampoline` in front of it, under the name `Il2CppInterop`.

Some more things you may meet:

- **`(wrapper dynamic-method)` and `DMD<...>`** in a line mean that the method is patched, by you or by another mod.
- **`<Something>d__12.MoveNext`** is a coroutine or an `async` method called `Something`.
- **`Il2CppException`** on Game Pass has the game's own error inside, between `BEGIN IL2CPP STACK TRACE` and `END`.

| Exception | What it usually means here |
|---|---|
| `NullReferenceException` | Something wasn't there: no world loaded yet, the player has no body right now, or the game destroyed the object |
| `MissingMethodException`, `MissingFieldException`, `TypeLoadException` | Your mod uses something this version of the game, or of the toolkit, doesn't have |
| `MissingMemberException: not found on this game version` | The toolkit's `g.Method` or `g.Field` didn't find what you named |
| `FileNotFoundException: Could not load file or assembly` | A DLL your mod needs isn't installed |
| `TypeInitializationException` | Code that sets up a `static` field failed. The real reason is in the inner exception, below it |

Not every exception is yours. The game has a few of its own. One example: when you leave a world, `Player.log` can show a `NullReferenceException` in `WobblyTerrain.OnApplySettings`, with or without your mod. If you aren't sure, take your mod out and do the same thing again.

## The mod doesn't load

A mod that loads has this line in `LogOutput.log`:

```text
[Info   :   BepInEx] Loading [Hello Wobbly 0.1.0]
```

If it isn't there, look for one of these:

| In the log | What to do |
|---|---|
| `Could not load [Hello Wobbly 0.1.0] because it has missing dependencies: cwan.moddingtoolkit (v0.7.2 or newer)` | ModdingToolkit is missing or too old. Update it in CWAN |
| `Skipping [...] because it has a dependency that was not loaded` | Another mod it needs has a problem. Its own line is further up |
| `Skipping [...] because a newer version exists` | There are two copies of your DLL in `BepInEx/plugins`. Delete the old one |
| `Skipping type [...] because its version is invalid` | On Steam, `[BepInPlugin]` needs a plain version such as `0.1.0`. BepInEx 5 doesn't accept `0.1.0-beta` |
| `Error loading [...]` | Your plugin failed while it was starting. The reason is on that line and below it |
| `the following dependencies are installed with an incompatible version` (Game Pass) | BepInEx 6 reads a plain version as "exactly this one". Write `MyPluginInfo.TOOLKIT_MIN`, as the template does |

If your mod isn't mentioned at all, check these:

- Is the DLL in `BepInEx/plugins/<YourMod>/` of the instance you started?
- Is it the right build? `bin/.../net472` is for Steam, `bin/.../net6.0` for Game Pass.
- Is `[BepInPlugin]` on the class itself, and not only on a class it derives from?

If it loads and `Awake` stops halfway, there's an exception in it. Look in `Player.log` on Steam and in `LogOutput.log` on Game Pass.

## A patch doesn't run

First find out which of two things is true: the patch isn't attached, or it's attached and the method never runs.

**1. Is it attached?** Type `mods` in the console (F6). A [patch group](examples.md#changing-the-games-own-code-with-a-way-out) that failed is listed under your mod as `off`, with the reason. The log has it too:

```text
[Error  :ModdingToolkit] [Hello Wobbly] MainMenu is off on this game version (MissingMemberException: not found on this game version: UIMainMenu.Begin); the rest of the mod keeps working.
```

Here the game has no method `Begin` in `UIMainMenu`. Look up the name [in the game's code](inspecting.md#read-the-games-code) for the version you're running.

To see every patch on a method, yours and other mods', write them to the log:

```csharp
MethodInfo method = AccessTools.Method(typeof(RagdollController), "Knockout");
Patches patches = Harmony.GetPatchInfo(method);
Log.LogInfo(patches == null ? "no patches" : "patched by " + string.Join(", ", patches.Owners));
```

Your mod shows up under its GUID followed by the group's name, for example `patched by yourname.knockoutcounter.knockout-counter`. The code needs `using System.Reflection;` and `using HarmonyLib;`.

**2. Does it run?** Make this the first line of the patch, before any `if`. `Plugin.L` is [the log for your other classes](inspecting.md#two-things-your-project-needs):

```csharp
Plugin.L.LogOnce("signpatch", "the sign patch ran");
```

No line in the log means that the game never called the method, or not through your patch:

- **Another method does the work.** Check with **Analyze** in ILSpy what really calls the one you patched.
- **A subclass has its own version.** If `PlayerCar` overrides a method of `PlayerVehicle`, a patch on `PlayerVehicle` doesn't run for cars, unless the car's version calls the base one.
- **It ran before you patched it.** An object's `Awake` or `Start` runs once. Patch in your plugin's `Awake`, before a world loads.
- **It only runs on the host.** Many of the game's methods stop at once for a guest, or are never called there.
- **It's a constant.** A `const` is copied into the code that uses it, so changing it does nothing. Patch the method that uses it.
- **The method was built into its caller.** Short methods can be copied into the code that calls them, so the original never runs. This happens most on Game Pass. Patch the caller.

**3. It runs, and nothing changes?** Log the value before and after. A postfix that changes a result needs `ref` in front of `__result`. A value you set may also be set again a moment later by something else. Another mod's prefix may skip the game's method, so try with only your mod installed.

The [patching guide](patching.md) explains the kinds of patches.

## It works on one edition or version only

**Works on Steam, not on Game Pass.**

1. Build again and read the warnings, `CWAN001` to `CWAN006`. Each names a pattern that compiles and then fails on Game Pass, and says what to write instead.
2. Compare with the list of [what you can't do on Game Pass](steam-and-game-pass.md#what-you-cant-do-on-game-pass). A missing error message fits well: a lookup by field name finds nothing there, and a cast to a game interface is always false.
3. Look for `Refusing to patch` in the log. On Game Pass, methods with identical code can be stored once and shared, and a patch would then hit all of them. The loader CWAN installs refuses that and says so. Patch a caller instead.
4. Don't touch the game or Unity from another thread or a `Task`. On Steam it sometimes works. On Game Pass the game crashes.

**Works on one version of the game, not on another.**

- The log names the version it's running on: the template writes `Running on game 1.2.0.0`.
- Look for `is off on this game version` and for `MissingMethodException`.
- Game versions 1.1 and 1.2 use Unity 2022.3. Versions 1.0.0.3 and 0.9.6.5 use Unity 2020.3, so a Unity call that was added in between doesn't exist there.
- You can check the game members your mod uses against older versions [without starting the game](testing.md#check-other-game-versions-without-starting-them).

**Works alone, not with friends.** Log [`Net.IsAuthority`](xref:ModdingToolkit.Net.IsAuthority) next to your values. It's true on the host and offline, false for a guest. Compare the logs of both PCs.

**Works in your instance, not for a player.** Install your release with CWAN into a fresh instance. A file you copied by hand months ago may be what makes yours work. On PC Game Pass you can't make a second instance. Close the game, delete your mod's folder from `BepInEx/plugins/`, look there for other files you copied by hand, and install the release.

## Attach a debugger

The steps are different for [Steam on Windows](#steam-on-windows), [Steam on Linux](#steam-on-linux) and [Game Pass](#game-pass).

A debugger stops the game at a line you choose, a **breakpoint**. You can then read every variable and go on line by line. The whole game stands still meanwhile, so do this in a world of your own and not while others are connected.

> [!NOTE]
> We haven't tried the steps in this section with Wobbly Life, on Steam or on Game Pass. They come from the documentation of BepInEx, Doorstop and the editors. If a step is different for you, [tell us](https://github.com/orgs/Wobbly-CWAN/discussions).

### Steam, on Windows

Older guides tell you to replace one of the game's files, `mono-2.0-bdwgc.dll`, or to turn the game into a "debug build". You don't need that. The BepInEx that CWAN installs includes Doorstop 4, which can switch on the debugger that's already in the game's Mono runtime.

**1. Switch it on.** Close the game. Open `doorstop_config.ini` in your instance's folder and change one line under `[UnityMono]`:

```ini
debug_enabled = true
```

The two lines below it can stay as they are. `debug_address = 127.0.0.1:10000` is where the debugger connects; only programs on your own PC can reach that address. With `debug_suspend = true` the game waits at the start until a debugger is attached, which you need for a problem in `Awake`.

**2. Build for debugging.** Use `-c Debug`, and keep the `.pdb` file next to the DLL. `-t:Deploy` copies both:

```
dotnet build HelloWobbly/HelloWobbly.csproj -c Debug -t:Deploy -p:Edition=Steam -p:GameDir="<your instance>"
```

**3. Start the game** with **Play** in CWAN.

**4. Attach.** Open your mod's project, then:

| Editor | What to do |
|---|---|
| Rider | **Run > Attach to Unity Process**, then **Add player address manually**: host `127.0.0.1`, port `10000` |
| Visual Studio, with the Unity tools installed | **Debug > Attach Unity Debugger**, then **Input IP**: `127.0.0.1` and `10000` |
| [dnSpyEx](https://github.com/dnSpyEx/dnSpy) | **Debug > Start Debugging**, debug engine **Unity (Connect)**, IP address `127.0.0.1`, port `10000` |

**5. Set a breakpoint** in your code, by clicking in the margin next to a line, and do the thing in the game that runs it. The game stops there, and the editor shows the values.

If the breakpoint stays hollow or is never hit, the DLL in the game isn't the one you built from this code. Build and copy again, with the game closed.

**6. Switch it off again** when you're done: `debug_enabled = false`.

**dnSpyEx can also stop inside the game's own code**, because it shows a decompiled DLL and lets you set breakpoints in it. Open `Game.dll` from the instance, find the method, right-click a line and choose **Add breakpoint**. dnSpyEx is the version that's still developed (GPL-3.0). The original dnSpy was archived in 2020.

### Steam, on Linux

The game runs through Proton there. The setting in `doorstop_config.ini` is the same, and Rider runs on Linux and has the same menu. We found no report of anyone doing this with a game under Proton, so treat it as an experiment. dnSpyEx is a Windows program.

If it doesn't connect, log lines and [an inspector](inspecting.md#an-inspector-in-the-game) show you the same values.

### Game Pass

Here your mod doesn't run in Mono. BepInEx 6 runs it in .NET, next to the game, so you use an ordinary .NET debugger, and there's nothing to switch on. In Visual Studio that's **Debug > Attach to Process**, in Rider **Run > Attach to Process**. Pick `Wobbly Life.exe`.

Build with `-c Debug` first, and keep the `.pdb` file next to the DLL. `-t:Deploy` copies both:

```
dotnet build HelloWobbly/HelloWobbly.csproj -c Debug -t:Deploy -p:Edition=GamePass -p:GameDir="C:\XboxGames\Wobbly Life\Content"
```

According to Doorstop's documentation this works for any game of this kind. You can step through your own code only: the game's is machine code, and dnSpyEx can't stop in it either. To see what the game does there, patch the method and [log the values](#write-to-the-log).

For a Lua script, see [When something goes wrong](lua-scripts.md#when-something-goes-wrong) on the Lua page.

## What to put in a bug report

For a mod's bug tracker, [ours](for-authors.md#who-gets-the-bug-reports) or somebody else's:

- **What you did, what you expected, and what happened.** The shortest list of steps that makes it happen again is worth more than anything else.
- **Versions**: the game (F3 shows it), Steam or Game Pass, the mod, and ModdingToolkit. `mods` in the console lists them all.
- **Alone, split screen, host or guest?**
- **Does it still happen with only this mod and what it needs?**
- **`LogOutput.log` and `Player.log`, as whole files**, copied right after it happened and before you start the game again. One line cut out of a log often misses the cause, which is further up.

Look through the files before you post them. They can contain your Windows user name, in folder paths, and names of players.

As an author, ask for exactly these in your repo's issue template. If you can't make the problem happen yourself, send back a build with more log lines, and say which steps to repeat.
