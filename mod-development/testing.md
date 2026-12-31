---
title: Testing a C# mod
---

# Testing a C# mod

A mod can work for you and still break for a player who joins a friend's game, plays in split screen or has an older version of the game. This guide shows how to find that out first: by hand, on other versions and editions, and with tests that run by themselves.

- [Test by hand](#test-by-hand)
- [Versions and editions](#versions-and-editions)
- [Play it with two PCs](#play-it-with-two-pcs)
- [Unit tests for your own logic](#unit-tests-for-your-own-logic)
- [Check other game versions without starting them](#check-other-game-versions-without-starting-them)
- [Run the checks on GitHub](#run-the-checks-on-github)
- [A self-test in the game](#a-self-test-in-the-game)

Short of time? Do the list in the next section before each release.

## Test by hand

**Steam.** Make an instance only for testing. In CWAN, click **Create modded instance** again and give it a name such as "Test". It has its own worlds, so you can break them. Each instance takes about 2.4 GB.

**PC Game Pass.** There's one instance, the game itself, so test in a new world and not in one you want to keep. For a clean start, close the game and choose **File > Remove all mods...** in CWAN, then click **Add mods** again. That takes your own mod out of the game too, so copy it in again afterwards. The worlds you made with mods are kept.

Install the DLL from your release zip there, not your latest Debug build. PC Game Pass needs the zip with `IL2CPP` in its name, Steam the one without. Then go through this list:

| Try | Look for |
|---|---|
| A new world | Does it work without any settings or saves from before? |
| A world you've played in for a while | Houses, cars and money already there. Does your mod cope? |
| Load a world, go back to the main menu, load it again | Things that appear twice, or stop working the second time |
| Save, close the game, start it again | Is everything your mod stores still there? |
| Split screen, with two players | Does it act for the right player? Is text in the right half of the screen? |
| Online, once as host and once as guest | See [Play it with two PCs](#play-it-with-two-pcs) |
| Change every setting while you play | Does it take effect, or say that it needs a restart? |
| With other popular mods installed | The same keys, the same patched methods |
| Update from your last release | Are old settings still read? |
| Remove the mod, then load the world | Does the world still load, and is it as it should be? |

After each one, search both [log files](debugging.md#the-two-log-files) for `Error` and `Exception`, even when everything looked fine.

Loading a world a second time finds many bugs. Anything your mod remembers from the first world, an object or a list, is stale in the second one.

## Versions and editions

These are the ones CWAN knows and that you can test on:

| Game | Unity | How you get it |
|---|---|---|
| Steam 1.2.0.0 | 2022.3 | A modded instance of your Steam game |
| Steam 1.1.0.0 | 2022.3 | CWAN downloads it |
| Steam 1.0.0.3 | 2020.3 | CWAN downloads it |
| Steam 0.9.6.5 | 2020.3 | CWAN downloads it |
| PC Game Pass 1.2.0.0 | 2022.3, IL2CPP | The Xbox app. It always has the latest version, and CWAN can't keep an older one |

With PC Game Pass alone, you can only play the latest version. For the older ones, [check the names](#check-other-game-versions-without-starting-them), and say in your release that nobody has played them.

**To get an older Steam version**, click **Create modded instance** in CWAN and pick it under **Version**. CWAN downloads it from Steam with your own account, so you need to own the game there. You log in by scanning a QR code with the Steam app on your phone, and CWAN never sees your password. Your normal game stays on its version.

You don't have to support all of them. Most players have the latest one. Start with that, and add others if your mod can work there. [Game versions](game-versions.md) shows what is different in each.

**What usually breaks on another version:**

- A method or field you patch has another name, other parameters, or isn't there yet.
- A Unity call that's newer than Unity 2020.3 is missing on 1.0.0.3 and 0.9.6.5.
- A bundle built with a newer Unity than the game's is refused. An older one often loads. See [Shaders and bundles](shaders.md#which-unity-version).
- On Game Pass, [some kinds of code](steam-and-game-pass.md#what-you-cant-do-on-game-pass) never work.

Since 1.1, the Steam game also comes as two programs, with and without crossplay, and each has its own code. CWAN starts the crossplay one first. **File > Game command lines** shows both, so try your mod with each.

### Say what you tested

In your code, list the versions you've tried. On any other, the log gets a warning and the mod still runs:

```csharp
[TestedGameVersions("1.1.0.0", "1.2.0.0")]
```

In your catalog file, leave `game_version: any` unless you know that some versions don't work. If you do, write the range instead, and CWAN offers the mod only to players inside it:

```yaml
game_version_min: '1.1'
game_version_max: '1.2'
```

Game Pass is listed separately, after somebody has tried the mod there: [Getting listed for Game Pass](publishing.md#getting-listed-for-game-pass).

## Play it with two PCs

Host and guest run different parts of your mod, and one PC can't show you both. The most useful test is a friend who joins you. Try it in both directions, and once with a friend who doesn't have the mod. [Multiplayer in a C# mod](multiplayer.md#test-it) has a list of what to try.

**Two PCs of your own, with one Steam account.** Steam's own invites need two accounts. The toolkit has another way, for PCs on the same network. It works with the Steam game only:

1. On both PCs, use a modded instance with ModdingToolkit, and the program without crossplay, `Wobbly Life.exe`.
2. Steam lets an account play on one PC at a time. Put Steam into offline mode on the second PC before you start the game there.
3. On the first PC, at the main menu, open the console (F6) and type `host`.
4. On the second, type `connect` and the first PC's address, for example `connect 192.168.0.12`.

The game uses UDP port 27015 for this. If the second PC can't connect, check the firewall on the first one. The connection isn't encrypted or protected by a password, so use it at home and don't open the port to the internet.

It's a different connection from the one players use, so before a big release, also try a real invite between two accounts.

**With PC Game Pass.** The `host` and `connect` commands don't work there. Use the game's own invite code. Each PC needs its own account, and the other PC can have the Steam game:

1. Switch crossplay on in both games. On Steam, use the program with crossplay, which CWAN starts first.
2. On the first PC, choose **Host** in the main menu and load a world. The pause menu's **Multiplayer** page shows a code of 6 characters.
3. On the second, choose **Join** in the main menu and type the code.

While you test, look at:

- **What the guest sees** when the host does something, and the other way round. Two screens next to each other help.
- **Joining late.** The guest wasn't there when things changed. Do they see how it is now?
- **Leaving and joining again.**
- **Different versions of your mod** on the two PCs. Players don't update at the same moment.

## Unit tests for your own logic

A unit test runs a piece of your code without the game, in a second or two. That only works for code that doesn't touch the game, Unity or BepInEx. So put your rules and sums in classes of their own, and let the plugin pass in the values.

An example: a greeting that depends on the time of day. Save it as `GreetingText.cs` next to `Plugin.cs`. It uses nothing from the game:

```csharp
namespace HelloWobbly
{
    // No game types in here, so an ordinary unit test can run it.
    internal static class GreetingText
    {
        internal static string For(string name, float hour)
        {
            string part = hour < 5f || hour >= 22f ? "night" : hour < 12f ? "morning" : hour < 18f ? "afternoon" : "evening";
            return string.IsNullOrWhiteSpace(name) ? $"Good {part}!" : $"Good {part}, {name.Trim()}!";
        }
    }
}
```

The plugin calls it with real values:

```csharp
string text = GreetingText.For(player.Name, ModTime.TimeOfDay);
```

Don't name the class `Greeting`: the template's `Plugin` already has a property with that name, and inside `Plugin` the compiler would take the property.

Make a folder `HelloWobbly.Tests` next to the `HelloWobbly` folder, with two files. `HelloWobbly.Tests.csproj`:

```xml
<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <TargetFramework>net8.0</TargetFramework>
    <RollForward>Major</RollForward>
  </PropertyGroup>
  <ItemGroup>
    <!-- The files to test, by name. Nothing in them may use the game, Unity or BepInEx. -->
    <Compile Include="../HelloWobbly/GreetingText.cs" />
    <PackageReference Include="Microsoft.NET.Test.Sdk" Version="17.14.1" />
    <PackageReference Include="xunit" Version="2.9.3" />
    <PackageReference Include="xunit.runner.visualstudio" Version="3.1.4" />
  </ItemGroup>
</Project>
```

and `GreetingTextTests.cs`:

```csharp
using HelloWobbly;
using Xunit;

public class GreetingTextTests
{
    [Theory]
    [InlineData(4.9f, "Good night, Jo!")]
    [InlineData(5f, "Good morning, Jo!")]
    [InlineData(12f, "Good afternoon, Jo!")]
    [InlineData(22f, "Good night, Jo!")]
    public void Greets_by_the_hour(float hour, string expected) =>
        Assert.Equal(expected, GreetingText.For("Jo", hour));

    [Fact]
    public void Works_without_a_name() => Assert.Equal("Good morning!", GreetingText.For(" ", 8f));
}
```

Run them:

```
dotnet test HelloWobbly.Tests
```

The project takes in the source file itself instead of your mod's DLL. That way it doesn't need the game or the mod loader, and it runs on Windows and Linux.

Good things to test like this: reading and writing your save text, damaged or old save text above all; sums and limits; what happens with an empty name, zero players or a negative number. [xUnit's site](https://xunit.net/) explains the rest.

## Check other game versions without starting them

The names of the game's classes and methods for each version are on nuget.org, in the `WobblyLife.GameLibs` package. RefCheck, a small tool in the [ModdingToolkit repo](https://github.com/Wobbly-CWAN/ModdingToolkit/tree/main/tools#refcheck-refcheck), compares your DLL with them. It checks everything your code uses from the game, and also the names you give as text to `g.Method`, `AccessTools` and `[HarmonyPatch]`, as long as they're written out in the code.

Get the tool and build it, next to your own repo's folder:

```
git clone --branch v0.7.2 https://github.com/Wobbly-CWAN/ModdingToolkit
dotnet build ModdingToolkit/tools/refcheck -c Release -o refcheck
```

Then point it at your Steam build and at an instance with the version you want to know about:

```
dotnet refcheck/RefCheck.dll HelloWobbly/HelloWobbly/bin/Release/net472/HelloWobbly.dll "<that instance>/Wobbly Life_Data/Managed"
```

If all is well, the last line starts with `-- 0 unresolved`. Here is a patch on a method that doesn't exist:

```text
MISSING target UIMainMenu::Begin  (no method (have: ))  <- <>c::<Awake>b__18_1
-- 1 unresolved, 0 allowed missing, 8 resolved, 0 not checked
```

You don't need an instance of each version, or the Steam game: the packages from nuget.org will do. The one your project builds with is already on your PC. With PC Game Pass alone, run this in the Command Prompt:

```
dotnet refcheck/RefCheck.dll HelloWobbly/HelloWobbly/bin/Release/net472/HelloWobbly.dll "%USERPROFILE%\.nuget\packages\wobblylife.gamelibs\1.2.0\lib"
```

This checks your Steam build, which `dotnet build` always makes. The next section does the same for the older versions.

RefCheck tells you that the names are there. It can't tell you whether a method still does the same thing.

## Run the checks on GitHub

GitHub can do all this each time you push, and no game files have to be in your repo. Save this as `.github/workflows/tests.yml`:

```yaml
name: tests
on:
  push:
    branches: [main]
  pull_request:

permissions:
  contents: read

jobs:
  tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-dotnet@v6
        with:
          dotnet-version: 8.0.x
      - name: Unit tests
        run: dotnet test HelloWobbly.Tests
      - name: Build the mod
        run: dotnet build HelloWobbly/HelloWobbly.csproj -c Release
      - name: Check it against each game version
        run: |
          set -euo pipefail
          git clone -q --depth 1 --branch v0.7.2 https://github.com/Wobbly-CWAN/ModdingToolkit "$RUNNER_TEMP/toolkit"
          dotnet build "$RUNNER_TEMP/toolkit/tools/refcheck" -c Release -o "$RUNNER_TEMP/refcheck"
          for v in 0.9.6.5 1.0.0.3 1.1.0 1.2.0; do
            echo "Game $v"
            curl -fsSL -o "$RUNNER_TEMP/$v.zip" "https://api.nuget.org/v3-flatcontainer/wobblylife.gamelibs/$v/wobblylife.gamelibs.$v.nupkg"
            unzip -q "$RUNNER_TEMP/$v.zip" -d "$RUNNER_TEMP/game-$v"
            dotnet "$RUNNER_TEMP/refcheck/RefCheck.dll" HelloWobbly/bin/Release/net472/HelloWobbly.dll "$RUNNER_TEMP/game-$v/lib"
          done
```

Take the versions you don't support out of the `for` line. The check covers the Steam versions. For Game Pass, the build's own `CWAN` warnings do part of that job.

Never put the game's DLLs in your repo to make a build work, not even in a private one that others can see. The packages from nuget.org take their place.

## A self-test in the game

Unit tests can't tell you whether your patch runs or a message really shows. For that, the game has to be running. A self-test is code in your mod that does what you'd do by hand, checks the result, and writes `PASS` or `FAIL` to the log.

### A console command that checks your mod

This needs nothing besides ModdingToolkit, and it works on both editions. It's written for the mod from [Make your first mod](getting-started.md), with the `GreetingText` class from above. Save it as `SelfTest.cs`:

```csharp
#if DEBUG
using System.Collections;
using ModdingToolkit;
using UnityEngine;

namespace HelloWobbly
{
    // Type "hellotest" in the console (F6), in a world. The results are in BepInEx/LogOutput.log.
    internal static class SelfTest
    {
        private static int _passed, _failed;

        internal static void Register(Plugin mod) =>
            ModConsole.Add(mod, "hellotest", "hellotest: checks HelloWobbly in the game.",
                call => mod.StartCoroutine(Run(mod, call.Player)));

        private static IEnumerator Run(Plugin mod, ModPlayer player)
        {
            _passed = _failed = 0;
            Check("in a world", ModWorld.IsFreeRoam);
            Check("the menu patch is on", Plugin.MenuPatchOn);
            Check("the menu patch ran", Plugin.MainMenuStarts > 0);

            var sent = ModNotify.Show(mod, player, ModNotifyPlace.Feed, GreetingText.For(player?.Name, ModTime.TimeOfDay));
            Check("the greeting reached the player", sent == ModSendResult.RanHere, sent.ToString());

            yield return new WaitForSeconds(2f);   // give the game time to react before you look again
            Check("the player still has a body", player?.Position != null);

            Plugin.L.LogInfo($"[hellotest] RESULT {(_failed == 0 ? "PASS" : "FAIL")}: {_passed} passed, {_failed} failed");
        }

        private static void Check(string what, bool ok, string detail = "")
        {
            if (ok) _passed++; else _failed++;
            Plugin.L.LogInfo($"[hellotest] {(ok ? "PASS" : "FAIL")} {what} {detail}");
        }
    }
}
#endif
```

The test writes to the log with `Plugin.L`. So add the `L` property to `Plugin.cs` and `L = Log;` as the first line of `Awake`, both [shown here](inspecting.md#two-things-your-project-needs). Without them the command stops with an exception. At the end of `Awake`, add:

```csharp
#if DEBUG
SelfTest.Register(this);
#endif
```

Build and copy it with `-c Debug`, load a world and type `hellotest`. The last line in the log should be `[hellotest] RESULT PASS: 5 passed, 0 failed`. `MenuPatchOn` and `MainMenuStarts` are already in the template's `Plugin.cs`. For your own features, keep a counter or a last result like those, so the test has something to look at.

To make such a test useful:

- **Check what happened**, not that your code was called. After "give the player 100", read the money.
- **Wait, with a limit.** The game often needs a few frames. Look again until it's right, and give up after some seconds.
- **Put things back** at the end, so that you can run it twice.
- **Watch it fail once.** Break the feature on purpose. If the test still says `PASS`, it isn't testing that.

The code is between `#if DEBUG` and `#endif`, and your releases are built with `-c Release`. So players never get it.

### The template's self-test

The template also comes with a test in a plugin of its own, `HelloWobblySelfTest`. It's built on `ModdingToolkit.Testing`, the test kit we use for our own mods, which adds time limits, screenshots, split-screen players and more. You can use it today, with some work: the kit isn't on nuget.org yet, so you build it from the ModdingToolkit repo.

```
dotnet build ModdingToolkit/src/ModdingToolkit.Testing -c Release
dotnet build HelloWobblySelfTest/HelloWobblySelfTest.csproj -c Release -p:KitDir="<full path to ModdingToolkit/src/ModdingToolkit.Testing/bin/Release>"
```

Copy `ModdingToolkit.Testing.dll` and `HelloWobblySelfTest.dll`, both from their `net472` folders for Steam or their `net6.0` folders for PC Game Pass, into `BepInEx/plugins/` in your test instance, next to your mod. Load a world and press F10. The results are in the log, in lines with `[selftest]`. We've tried F10 on Steam only. The kit's calls can still change.

### Without anyone at the keyboard, on Linux

The ModdingToolkit repo also has the runner that starts our own tests, for Linux and the Steam edition. It's made for our setup, and its clean-up can close a game you're playing, so read [its documentation](https://github.com/Wobbly-CWAN/ModdingToolkit/tree/main/tools#readme) before you use it.

For a Lua script, see [When something goes wrong](lua-scripts.md#when-something-goes-wrong) on the Lua page.
