---
title: Game versions
---

# Game versions

Which versions of Wobbly Life can your mod run on, and what is different in each? This page is for C# mods. It covers the versions CWAN works with: 0.9.6.5, 1.0.0.3, 1.1.0.0 and 1.2.0.0 on Steam, and 1.2 on PC Game Pass. The tables leave out the last two numbers.

<div class="versions">

| | 0.9 | 1.0 | 1.1 | 1.2 | 1.2 Game Pass |
|---|---|---|---|---|---|
| ModdingToolkit runs | Yes | Yes | Yes | Yes | Yes |
| Your Steam DLL loads | Yes | Yes | Yes | Yes | No |
| Unity | 2020 | 2020 | 2022 | 2022 | 2022 |
| Space | No | Yes | Yes | Yes | Yes |
| Online with the same version | Yes | Yes | Yes | Yes | Yes |
| Online with another version | No | No | No | No | No |
| Crossplay | No | No | Yes | Yes | Yes |

</div>

One DLL can cover all four Steam versions, as long as it doesn't use something an older one lacks. Game Pass needs [a second build](steam-and-game-pass.md) from the same project.

- [What the toolkit and our mods support](#what-the-toolkit-and-our-mods-support)
- [Which versions should your mod support?](#which-versions-should-your-mod-support)
- [From 0.9 to 1.0](#from-09-to-10)
- [From 1.0 to 1.1](#from-10-to-11)
- [From 1.1 to 1.2](#from-11-to-12)
- [When a new game version comes out](#when-a-new-game-version-comes-out)
- [Try your mod on an old version](#try-your-mod-on-an-old-version)

## What the toolkit and our mods support

Settings pages, menus, messages on screen, map icons, saving and network messages work on every version. These parts of the toolkit don't:

<div class="versions">

| Toolkit | 0.9 | 1.0 | 1.1 | 1.2 | 1.2 Game Pass |
|---|---|---|---|---|---|
| Trips to Space and back, [`ModWorld.Travel`](xref:ModdingToolkit.ModWorld.Travel*) | No | Yes | Yes | Yes | Yes |
| What a player plays on, [`ReportedPlatform`](xref:ModdingToolkit.ModPlayer.ReportedPlatform) | No | Yes | Yes | Yes | Yes |
| Who is in a cutscene, [`InCutscene`](xref:ModdingToolkit.ModPlayer.InCutscene) | No | Yes | Yes | Yes | Yes |
| Shaders from a bundle made with Unity 2022.3, [`ModAssets`](xref:ModdingToolkit.ModAssets) | No | No | Yes | Yes | Yes |
| An on-screen keyboard for each split-screen player | No | No | No | Yes | Yes |
| `host` and `connect` in the console | Yes | Yes | Yes | Yes | No |

</div>

Where a part is missing, the call answers "not available" or gives you an empty value. It doesn't stop your mod. Shaders work on 0.9 and 1.0 too if your mod brings [a second bundle](shaders.md#one-bundle-per-unity-version). And since 0.9 doesn't say who is in a cutscene, `Teleport` and `Respawn` move a player there even during one.

Our own mods:

<div class="versions">

| Mod | 0.9 | 1.0 | 1.1 | 1.2 | 1.2 Game Pass |
|---|---|---|---|---|---|
| Cheats Menu | Yes | Yes | Yes | Yes | Yes |
| Disasters | Yes | Yes | Yes | Yes | Zip |
| Easy Buttons | Read | Read | Yes | Yes | Zip |
| Lost and Found | Not yet | Yes | Yes | Yes | Yes |
| Multiple Houses | No | Yes | Yes | Yes | Zip |
| Playable Area Expansion | No | Yes | Yes | Yes | Zip |
| Helicopter Doors | No | No | Yes | Yes | Not yet |
| Graphics Overhaul | No | No | Yes | Yes | No |
| Build Mode | Not yet | Not yet | Not yet | Yes | Yes |
| Map Overlay | Not yet | Not yet | Not yet | Yes | Yes |
| WobblyScript | Not yet | Not yet | Not yet | Yes | Yes |
| Host Tools | Not yet | Not yet | Not yet | Yes | Zip |
| Vehicle Handling | Not yet | Not yet | Not yet | Yes | Not yet |

</div>

- **Yes:** CWAN offers it there, and this release or an earlier one ran in the game on that version.
- **Read:** CWAN offers it there. We compared the game's code, but have no in-game test there that passed completely.
- **Zip:** there's a Game Pass zip on the mod's GitHub page. CWAN doesn't list it.
- **Not yet:** we don't offer it there. It hasn't been tried enough, and we know of nothing that rules it out.
- **No:** something it needs is missing there.

Toolkit 0.8.0 went through its own in-game test on all five. On 1.2 for Steam no check failed. On the others a few did, nearly all because of the test itself. On 1.0 and 0.9 it hosted a game, but nobody has joined one there yet.

Toolkit 0.9.0 hasn't been through that full test yet, only short ones on 1.2, for Steam and for Game Pass. Here is what we know about its new parts on older versions:

- **[Game modes](game-modes.md) and the clock on the screen** haven't been tried on 1.1, 1.0 or 0.9. `ModGameMode.Available` and `ModHud.Available` are false where they can't work.
- **[The empty world](game-modes.md#play-in-the-empty-world)** ran on 1.0 and 0.9 with a build from before the release. It hasn't been tried on 1.1.
- **The fix for things that vanish** when everybody leaves a place and somebody comes straight back hasn't been tried on 1.1, 1.0 or 0.9.

Easy Buttons 1.2.0 passed its test on 1.1. On 1.0 and 0.9 most of the test passed. On 1.0, a driver's door sometimes didn't close on the second press. On 0.9, the test couldn't try the driver's door key. That's why those two still say "Read".

In the same test, a world saved on 1.2 opened on 0.9, 1.0 and 1.1. We didn't check whether anything in it was missing, so keep a copy of a world before you open it in an older version.

## Which versions should your mod support?

**Start with 1.2.** It's what Steam and the Xbox app install, so most players have it.

**Add 1.1 if you can test it.** It has the same Unity version, and 1.2 removed nothing from the game's public code. A mod for 1.2 has a good chance of running there unchanged.

**Add 1.0 and 0.9 when somebody asks for them.** Both have an older Unity, and 0.9 also lacks Space and many of the game's newer classes. Each one needs its own test, and often its own code.

You can say what you support in two places, and they do different things:

<div class="versions">

| | In your catalog file | In your code |
|---|---|---|
| What you write | A range of versions | `[TestedGameVersions]` |
| Who reads it | CWAN | The toolkit, when the game starts |
| On a version that isn't in it | CWAN doesn't offer the mod | The mod runs, and the log has a warning |
| What belongs there | All versions, except those you know don't work | The versions you've played it on |

</div>

The warning looks like this:

```text
Running game 1.0.0.3 is not in the tested versions (1.1, 1.2). This mod may misbehave.
```

In both places `1.2` covers every version that starts with 1.2, such as a small fix after 1.2.0.0. `1.2.0.0` in `[TestedGameVersions]` means only that one. [Say what you tested](testing.md#say-what-you-tested) has the lines to copy.

If your mod can't work on a version, switch it off yourself and say so. Helicopter Doors needs a part of Unity that came after 2020.3, and starts like this:

```csharp
protected override void OnModLoaded()
{
    if (!Readback.Supported())
    {
        LogSource.LogWarning($"Helicopter Doors is off: this game version runs Unity {Application.unityVersion}, which can't read the helicopter meshes. It needs game 1.1 or later. Helicopter doors stay open.");
        return;
    }
    Startup.Run(this);
}
```

From [HelicopterDoors/Plugin.cs](https://github.com/Wobbly-CWAN/HelicopterDoors/blob/v1.0.0/HelicopterDoors/Plugin.cs), Helicopter Doors 1.0.0. `Supported` reads the Unity version. Everything that uses the game is in `Startup`, a class of its own, so the plugin itself loads on every version.

## From 0.9 to 1.0

**For players:** [1.0](https://steamcommunity.com/ogg/1211020/announcements/detail/517467134669881554) came out on 18 September 2025 and ended Early Access. It added Space, with its own jobs, missions, vehicles, pets and more than 150 pieces of clothing, and reflections on water. [1.0.0.3](https://steamcommunity.com/ogg/1211020/announcements/detail/541117828155048371) followed on 3 October with fixes.

This is the biggest step for mods. We compared the public code of the two versions: about 400 classes and other types are new, more than half of them for Space, and 16 are gone.

### A class that 0.9 doesn't have

The game compiles a method the first time it runs. If the method names a class that isn't there, the whole method can fail, including the lines that have nothing to do with that class.

`VehicleSceneCollidersPerformance` is new in 1.0. It switches off the colliders of vehicles far from any player, and Disasters has to wake them before a storm can move them.

<div class="pair no">

**Fails on 0.9:**

```csharp
internal static void WakeNear(PlayerVehicle vehicle)
{
    var near = vehicle.GetComponentInChildren<VehicleSceneCollidersPerformance>();
    if (near) near.WakeUp();
}
```

</div>

<div class="pair yes">

**Do this:** put the lines that name the class in a small method of their own, and catch the error where you call it.

```csharp
private static bool _wakes = true;

[MethodImpl(MethodImplOptions.NoInlining)]
private static void WakeColliders(PlayerVehicle vehicle)
{
    var near = vehicle.GetComponentInChildren<VehicleSceneCollidersPerformance>();
    if (near) near.WakeUp();
}

internal static void WakeNear(PlayerVehicle vehicle)
{
    if (_wakes)
    {
        try { WakeColliders(vehicle); }
        catch (TypeLoadException) { _wakes = false; }
        catch (MissingMethodException) { _wakes = false; }
    }
}
```

`NoInlining` keeps .NET from folding the small method into its caller, which would bring the problem back. After the first failure `_wakes` stays `false`, and the mod goes on without this step.

From [Disasters/Weather/VehicleWake.cs](https://github.com/Wobbly-CWAN/Disasters/blob/v0.4.0/Disasters/Weather/VehicleWake.cs), Disasters 0.4.0, which ran in the game on 0.9.

</div>

Don't use such a class as the type of a field either. That can stop the class around it from loading. For patches, [write the type's name as text](patching.md#more-than-one-game-version).

### The same line, another method

A network call in the game is sent with `SendRPC`. Version 1.0 added shorter forms of it. When you build against 1.2, the compiler picks the short form, and 0.9 doesn't have that one. Your code looks the same for both, and only the finished DLL shows the difference.

<div class="pair no">

**Fails on 0.9:**

```csharp
networkObject.SendRPC(rpcIndex, RPCRecievers.All);
```

</div>

<div class="pair yes">

**Do this:** pass an empty list of values, which picks the form that all versions have.

```csharp
networkObject.SendRPC(rpcIndex, RPCRecievers.All, new object[0]);
```

This line is for Steam. On Game Pass it doesn't compile, so keep it in a file in your `Mono` folder and use the short form in `Il2Cpp`. We built both and checked them with [RefCheck](testing.md#check-other-game-versions-without-starting-them); we haven't run them in the game.

</div>

For messages between two copies of your own mod, use [`ModChannel`](xref:ModdingToolkit.ModChannel). It handles this difference for you.

### Also different

- **Clothes lists** hold the clothing pieces themselves in 0.9. From 1.0 on they hold `AssetReference`s, which you load first.
- **Job offices** take a `JobMission` in 0.9, and an `AssetReference` from 1.0 on.
- **What the Sandbox can spawn** comes from `SandboxManager.GetCategories()` in 0.9. That method is gone in 1.0; the list is in the private field `categoriesData`.
- **`PlayerCharacter.SetPlayerName`** takes the name in 0.9. From 1.0 on it has a second parameter, for the platform's icon.

## From 1.0 to 1.1

**For players:** [1.1](https://steamcommunity.com/ogg/1211020/announcements/detail/687507645965272805) came out on 27 August 2026. It added crossplay between PC, Xbox, PlayStation, Luna and Switch, and invite codes.

For mods, the change you can't see is the bigger one: the game moved from Unity 2020.3.44 to 2022.3.62.

### Newer Unity calls

Your project builds against the Unity of 1.2. A call that Unity added after 2020.3 compiles without a warning and then fails on 1.0 and 0.9. This one looks for a component on an object or anything above it, including objects that are switched off:

<div class="pair no">

**Fails on 1.0 and 0.9:**

```csharp
var window = button.GetComponentInParent<Canvas>(true);
```

</div>

<div class="pair yes">

**Do this:** write the few lines yourself. The toolkit has this for its own windows:

```csharp
internal static T InParent<T>(Component c) where T : Component
{
    for (var t = c ? c.transform : null; t; t = t.parent) { var x = t.GetComponent<T>(); if (x) return x; }
    return null;
}
```

From [UI/Kit/KitWindowChrome.cs](https://github.com/Wobbly-CWAN/ModdingToolkit/blob/v0.7.2/src/ModdingToolkit/UI/Kit/KitWindowChrome.cs), ModdingToolkit 0.7.2.

</div>

`Object.FindObjectsByType` and `Mesh.GetVertexBuffer` are missing on 1.0 and 0.9 too. RefCheck finds them all. Your own shaders and models also depend on the Unity version: see [Which Unity version?](shaders.md#which-unity-version)

### A method that gained a parameter

`WobblyNetworkManager.OnServerCreated` runs when a player starts hosting. Since 1.1 it's told whether that worked. A patch that asks for the new parameter can't be attached on 1.0, because there's nothing with that name.

<div class="pair no">

**Fails on 1.0 and 0.9:**

```csharp
private static void OnServerCreatedPostfix(bool success)
```

</div>

<div class="pair yes">

**Do this:** look at the method before you patch it, and have a version of your patch for each.

```csharp
MethodInfo created = g.Method(typeof(WobblyNetworkManager), "OnServerCreated");
bool saysResult = created.GetParameters().Length == 1;   // 1.1 and later
g.Patch(created, postfix: new HarmonyMethod(typeof(Lobby),
    saysResult ? nameof(Lobby.CreatedWithResult) : nameof(Lobby.Created)));
```

`Created` has no parameters, and `CreatedWithResult` has `bool success`. We built this, and haven't run it on 1.0.

</div>

The first form is what [Host Tools](https://github.com/Wobbly-CWAN/HostTools/blob/v0.3.0/HostTools/LobbyName.cs) has, which supports only 1.2. RefCheck doesn't notice this one: the method exists, and it doesn't compare the parameters of your patch.

### Numbers behind a name

`HawkSocketError` lists the reasons a connection can fail. In 1.1 a new reason was put near the front, and the ones after it moved up by one. `Refused` was 2 and is now 3. The compiler writes the number into your DLL, so a mod built for 1.2 takes "timed out" on 1.0 for "refused". There's no error.

<div class="pair no">

**Wrong on 1.0 and 0.9:**

```csharp
if (error == HawkSocketError.Refused)
```

</div>

<div class="pair yes">

**Do this:** compare the name, which the running game looks up.

```csharp
if (error.ToString() == "Refused")
```

</div>

### Also different

- **The main menu.** When 1.0 or 0.9 starts, the game's own check for "which world is this" answers `Invaild` (the game's spelling) at the main menu. Ask `ModWorld.Kind == WorldKind.MainMenu`, which is right on all versions. We saw this in the game.
- **Saving.** 1.0 and 0.9 ignore a request to save within 10 seconds of the last one. From 1.1 on it refuses while it's still busy with the last one. [`ModSaves.SaveNow`](xref:ModdingToolkit.ModSaves.SaveNow*) tries again until it works, and tells you.
- **Two programs.** From 1.1 on, Steam has `Wobbly Life.exe` and `Wobbly Life_EOS.exe`, the one with crossplay. Players in one can't join players in the other. The network classes differ between the two, so [try your mod with both](testing.md#versions-and-editions).

## From 1.1 to 1.2

**For players:** [1.2](https://steamcommunity.com/ogg/1211020/announcements/detail/693150463100455682), the Holiday Update, came out on 20 November 2026. It brought back the winter island with candy canes and snowmen, put the Rocket Bike in the Sandbox menu, and gave each split-screen player a keyboard for naming pets.

This is the smallest step. In the game's public code four types and four methods are new, and nothing was removed or renamed. A method that kept its name can still do something else inside, and we haven't compared that. Two things to know:

- **It's winter.** In the game's data, 1.2 on Steam is set to Christmas and the three older versions to normal. By the game's code, rain then falls as snow. If your mod changes weather or colours, look at it on 1.1 as well.
- **The keyboard for each player** is the class `UIPlayerBasedPromptKeyboard`, and only 1.2 has it. A text box in one of the toolkit's windows uses it where it exists, and the game's shared keyboard elsewhere.

We compared five of our mods that are listed for 1.2 only with the code of 1.1: Build Mode, Map Overlay, WobblyScript, Host Tools and Vehicle Handling. RefCheck found nothing missing on 1.1 that 1.2 has. That's a reason to try them there. It doesn't show that they work.

**Game Pass** has only 1.2. It has the same content as 1.2 on Steam and is built in another way: [Steam and Game Pass](steam-and-game-pass.md).

## When a new game version comes out

Your players' modded instances stay on their version until they upgrade them. On Game Pass the Xbox app updates the game itself.

1. **Make an instance with the new version** and keep your old one. When something breaks, you can compare the two.
2. **Run [RefCheck](testing.md#check-other-game-versions-without-starting-them)** on your Steam DLL and the new instance's `Managed` folder. Each `MISSING` line is a name the game no longer has. No such line means that the names are there, and you still have to play.
3. **Start the game and go to the main menu.** Then search `BepInEx/LogOutput.log` for these:

   | In the log | What it means |
   |---|---|
   | `is not in the tested versions` | Expected: you haven't added the new version yet |
   | `is off on this game version` | A [patch group](patching.md#patches-that-fail-safely) couldn't be made. The reason follows in brackets |
   | `MissingMethodException`, `MissingFieldException`, `TypeLoadException` | Code of yours, or of another mod, uses something that's gone |

   On Steam, look in [`Player.log`](debugging.md#the-two-log-files) as well. Errors that nobody caught are there.
4. **Test what depends most on the game's code:** your patches first, then loading and saving a world, then playing online as host and as guest.
5. **Say that it works.** Add the version to `[TestedGameVersions]`, raise `game_version_max` if your catalog file has one, and make a release.

If the toolkit doesn't support the new version yet, wait with your own release. CWAN warns players about that before they upgrade an instance.

## Try your mod on an old version

You need the game on Steam, about 2.4 GB of free space for each version, and the Steam app on your phone.

1. In CWAN, open the list of games and click **Create modded instance**.
2. Under **Version**, pick the one you want. Those marked "downloaded from Steam" are the old ones.
3. Give it a name with the version in it, such as "Test 1.0", and click **Create instance**.
4. Scan the QR code with the Steam app on your phone. CWAN downloads the game with your account, and installs BepInEx and ModdingToolkit.
5. Copy your mod into the instance, as in [Make your first mod](getting-started.md#4-put-it-in-the-game), with the new instance's folder as `GameDir`.
6. Press **Play** and make a new world. The instance starts with copies of your worlds, and those come from a newer version of the game. For a test you want a world that this version made itself.
7. Read the log, then go through [the list for testing by hand](testing.md#test-by-hand).

Your Steam game and its worlds stay as they are. To test online you need a second player with the same version.

Game Pass has no old versions to pick. The Xbox app always installs the current one.
