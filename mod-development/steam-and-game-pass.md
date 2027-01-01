---
title: Steam and Game Pass
---

# Steam and Game Pass

Wobbly Life on PC comes in two editions, and the two are built differently inside. This page is for C# mod makers: what that means for your code, and how one project covers both. Script writers can skip to [the end](#lua-scripts).

## Two games that look the same

| | Steam | PC Game Pass |
|---|---|---|
| The game's code | Ordinary .NET code (Mono) | Compiled to native code (IL2CPP) |
| Mod loader | BepInEx 5 | BepInEx 6 |
| Your build | `bin/Release/net472/` | `bin/Release/net6.0/` |
| Release zip | `MyMod-1.0.0.zip` | `MyMod-IL2CPP-1.0.0.zip` |
| Catalog entry | `MyMod` | `MyMod-IL2CPP`, made for you |

A DLL built for one doesn't load in the other. That's why there are two zips.

What the words mean. On Steam the game ships as .NET DLLs: lists of instructions that a runtime called Mono reads while the game runs, and that a mod can read and change too. For Game Pass, a Unity tool called [IL2CPP](https://docs.unity3d.com/2022.3/Documentation/Manual/IL2CPP.html) turned those instructions into machine code before the game shipped. "Native code" means that machine code. BepInEx 6 then builds a set of "interop" DLLs: thin C# classes with the game's names, which pass every call on to the machine code. Your mod compiles against those.

## What's the same

Nearly everything you write. A project made from [our template](https://github.com/Wobbly-CWAN/mod-template) builds both editions with one `dotnet build`, from the same source files.

The Modding Toolkit has the same calls on both. We compared the two builds of toolkit 0.7.1: about 1,250 public types and members each, with the same names apart from `UnityPlugin`, the plugin base class for Game Pass, and `ToolkitMod.Log`, which only the Steam build declares. So code that only talks to the toolkit builds for both without a change. Settings pages, menus, messages on screen, console commands, map icons and network messages all fall under that.

## What differs

**The plugin's base type.** On Steam a plugin is BepInEx's [`BaseUnityPlugin`](https://docs.bepinex.dev/articles/dev_guide/plugin_tutorial/2_plugin_start.html). BepInEx 6 has no such class, so on Game Pass the toolkit supplies its own, [`UnityPlugin`](xref:ModdingToolkit.UnityPlugin), and the build lets you keep writing `BaseUnityPlugin`. If you derive from [`ToolkitMod`](xref:ModdingToolkit.ToolkitMod), as the template does, you never see the difference.

Unity calls some methods of a plugin by their name. [`Awake`](https://docs.unity3d.com/2022.3/Documentation/ScriptReference/MonoBehaviour.Awake.html), [`Update`](https://docs.unity3d.com/2022.3/Documentation/ScriptReference/MonoBehaviour.Update.html), [`OnGUI`](https://docs.unity3d.com/2022.3/Documentation/ScriptReference/MonoBehaviour.OnGUI.html) and [coroutines](https://docs.unity3d.com/2022.3/Documentation/Manual/Coroutines.html) work as you expect. So do `Start`, `LateUpdate`, `FixedUpdate`, `OnEnable`, `OnDisable`, `OnDestroy` and `OnApplicationQuit`. Any other one isn't passed on to a Game Pass plugin, and the log tells you when you've declared one.

**Game types with two shapes.** A handful of types differ, and the build gives you one name for both. The one you'll meet is [`GameGuid`](https://github.com/Wobbly-CWAN/WobblyCWAN.Sdk#what-the-sdk-does), the type the game uses for IDs. On Steam it's .NET's [`System.Guid`](https://learn.microsoft.com/dotnet/api/system.guid). On Game Pass it's `Il2CppSystem.Guid`, the game's own copy of that type. To turn one into the other, the toolkit has [`ToGuid`](xref:ModdingToolkit.ModInterop.ToGuid*) and [`ToGame`](xref:ModdingToolkit.ModInterop.ToGame*).

**Code for one edition only.** Files in a folder named `Mono` build for Steam only, files in a folder named `Il2Cpp` for Game Pass only. Use that when two short versions are clearer than one clever one. Inside a file, [`#if IL2CPP`](https://learn.microsoft.com/dotnet/csharp/language-reference/preprocessor-directives) works too: the lines between it and `#endif` are only compiled for Game Pass.

The exact lists are generated, and we don't retype them here: [what differs between Steam and Game Pass](xref:toolkit-editions) names every type and method. The [SDK's README](https://github.com/Wobbly-CWAN/WobblyCWAN.Sdk#what-the-sdk-does) says what the build sets up for each edition.

## What you can't do on Game Pass

On Game Pass the game isn't .NET code any more, and some habits from Steam modding stop working. Most of them still compile. Then they fail in the game, sometimes without an error.

Each one below shows the code that fails and code that works. The working code is copied from our own mods and tests, which run on both editions, with a link to the file.

Several are about patches, methods of yours that run before or after one of the game's methods. [Patching](patching.md) explains them.

### Transpilers

A [transpiler](https://harmony.pardeike.net/articles/patching-transpiler.html) is a patch that rewrites the instructions inside a game method: swap a number, drop a call. On Steam those instructions are in the game's DLLs. On Game Pass they were turned into machine code before the game shipped, so there's nothing left for a transpiler to rewrite.

<div class="pair no">

**Won't work on Game Pass:**

```csharp
// Doesn't work on Game Pass
[HarmonyTranspiler]
static IEnumerable<CodeInstruction> NoKnockout(IEnumerable<CodeInstruction> instructions)
{
    // ...look through the instructions and change some of them
}
```

On Game Pass the loader doesn't refuse the patch, but your transpiler only sees the thin C# wrapper that calls the game's code, so the game's code stays as it was.

</div>

<div class="pair yes">

**Do this:** patch the whole method. A [prefix](https://harmony.pardeike.net/articles/patching-prefix.html) runs before the game's method. It can change the arguments, or return `false`, and then the game's method doesn't run at all. A [postfix](https://harmony.pardeike.net/articles/patching-postfix.html) runs after it and can change the result. Ask what your transpiler was for:

- To stop something from happening: return `false` from a prefix.
- To change what goes in or what comes out: change the arguments in a prefix, or [`__result`](https://harmony.pardeike.net/articles/patching-injections.html) in a postfix.
- To change one line in the middle: return `false` from a prefix and do the method's job your own way in it.

Cheats Menu's "no knockout" is the first kind:

```csharp
private static bool Prefix()
{
    try { return !Rules.On(Rule.NoKnockout); }
    catch (Exception e)
    {
        if (!logged) { logged = true; Plugin.L.LogError($"Knockout: prefix failed: {e}"); }
        return true;
    }
}
```

While the rule is on, it returns `false` and the game's `RagdollController.Knockout()` is skipped. The `try` and `catch` keep a bug in the mod away from the game: after an error it returns `true`, and the game carries on as if the mod weren't there.

From [CheatsMenu/Gameplay/Knockout.cs](https://github.com/Wobbly-CWAN/CheatsMenu/blob/v0.6.1/CheatsMenu/Gameplay/Knockout.cs), Cheats Menu 0.6.1. The lines above it in the file attach the prefix to the game's method.

The same warning, [CWAN002](https://github.com/Wobbly-CWAN/WobblyCWAN.Sdk#analyzer-cwan002), covers patches on generic game methods, the ones with a `<T>` after their name. Patch an ordinary method that calls it.

</div>

### Looking up a game field by its name

[`AccessTools.Field`](https://harmony.pardeike.net/api/HarmonyLib.AccessTools.html), [`Traverse`](https://harmony.pardeike.net/api/HarmonyLib.Traverse.html) and a [`___field`](https://harmony.pardeike.net/articles/patching-injections.html) parameter in a patch all do one thing: find a private field of a game class by its name, written as text. On Game Pass the game's classes have no fields you can find that way. Each one is a property that fetches the value from the game. So the lookup finds nothing, and the feature built on it switches off without an error.

<div class="pair no">

**Won't work on Game Pass:**

```csharp
// Doesn't work on Game Pass
var field = AccessTools.Field(typeof(PlayerController), "playerControllerInteractor");
```

</div>

<div class="pair yes">

**Do this:** write the field like any other. The build makes the game's private members reachable, on both editions. Cheats Menu's "no water death" switches off a private field of the game:

```csharp
[System.Runtime.CompilerServices.MethodImpl(System.Runtime.CompilerServices.MethodImplOptions.NoInlining)]
private static void Reset(PlayerCharacterMovement m) { if (m != null) m.bDrowning = false; }
```

The fix itself is `m.bDrowning`. The rest guards against a game update: the line sits in a small method of its own, marked [`NoInlining`](https://learn.microsoft.com/dotnet/api/system.runtime.compilerservices.methodimploptions), which keeps .NET from folding it into the method that calls it. If a game update removes the field, only that small method fails. Cheats Menu calls `Reset(null)` once when it starts, so it finds out then and leaves the feature off.

From [CheatsMenu/Gameplay/Water.cs](https://github.com/Wobbly-CWAN/CheatsMenu/blob/v0.6.1/CheatsMenu/Gameplay/Water.cs), Cheats Menu 0.6.1. Warning [CWAN006](https://github.com/Wobbly-CWAN/WobblyCWAN.Sdk#analyzer-cwan006).

</div>

### Patching a method that passes a small struct

Some game methods take a very small struct as a parameter. The one you'll meet is `HawkRPCInfo`. The game's network call handlers take it: the methods that run when a message from another player arrives. On Game Pass, BepInEx 6 damages such a value on its way through a patch, and the game crashes or reads wrong values. You don't have to work out which structs count. Warning [CWAN001](https://github.com/Wobbly-CWAN/WobblyCWAN.Sdk#analyzer-cwan001) names the method.

<div class="pair no">

**Won't work on Game Pass:**

```csharp
// Doesn't work on Game Pass
[HarmonyPatch(typeof(SandboxManager), "ServerSpawnProp")]
static class SpawnPatch
{
    static bool Prefix() => Allowed();
}
```

</div>

<div class="pair yes">

**Do this:** for a network call handler, use [`ModRpc.Guard`](xref:ModdingToolkit.ModRpc.Guard*). Cheats Menu guards the same handler like this:

```csharp
/// <summary>Guards one RPC handler. Throws when it can't (the handler is gone, or ModRpc can't hook this game), so the feature is off.</summary>
private static void Handler(string name, Rule rule)
{
    if (!ModRpc.Guard<SandboxManager>(name, (sm, call) => { Enter(rule, call); return true; }))
        throw new MissingMethodException(nameof(SandboxManager), name + " (an RPC handler ModRpc.Guard can watch)");
}
```

Your function runs before every call that arrives for that handler. Return `true` to let the call through, `false` to drop it. `call` is a [`ModRpcCall`](xref:ModdingToolkit.ModRpcCall), which tells you who sent it. `Guard` itself returns `false` when it couldn't set the guard up, and this mod then leaves the feature off.

From [CheatsMenu/Sandbox/SandboxGate.cs](https://github.com/Wobbly-CWAN/CheatsMenu/blob/v0.6.1/CheatsMenu/Sandbox/SandboxGate.cs), Cheats Menu 0.6.1.

Not a network handler? Patch a method that calls it, or one it calls, that doesn't take the struct.

</div>

### Casting to a game interface

This is about `is`, `as` and casts like `(ISomething)thing`, where `ISomething` is an interface the game declares. On Game Pass a game interface is a class of its own that the game's objects don't belong to. The test is always false, and the cast throws.

<div class="pair no">

**Won't work on Game Pass:**

```csharp
// Doesn't work on Game Pass
if (thing is IActionEnterExitInteract seat)
{
    // never gets here
}
```

</div>

<div class="pair yes">

**Do this:** ask the toolkit. This line is from its own test:

```csharp
var iface = ModInterop.As<IActionEnterExitInteract>(seat);
```

[`ModInterop.As`](xref:ModdingToolkit.ModInterop.As*) gives you the object as that type, or `null` when it isn't one. It works on both editions and never throws. To find every component on an object that has a game interface, there's [`ModInterop.Components`](xref:ModdingToolkit.ModInterop.Components*). And if you know the real game class behind the interface, testing for that class works too.

From [tests/ToolkitSelfTest/SelfTest050.cs](https://github.com/Wobbly-CWAN/ModdingToolkit/blob/v0.7.0/tests/ToolkitSelfTest/SelfTest050.cs), ModdingToolkit 0.7.0. Warning [CWAN005](https://github.com/Wobbly-CWAN/WobblyCWAN.Sdk#analyzer-cwan005).

</div>

### Adding a component of your own

A component of your own is a class you wrote that derives from `MonoBehaviour`. On Steam, [`gameObject.AddComponent<MyTicker>()`](https://docs.unity3d.com/2022.3/Documentation/ScriptReference/GameObject.AddComponent.html) puts one on an object. On Game Pass the game doesn't know your class. It has to be [registered](https://github.com/BepInEx/Il2CppInterop/blob/master/Documentation/Class-Injection.md) first, and the plain call skips that. The build has no warning for this one.

<div class="pair no">

**Won't work on Game Pass:**

```csharp
// Doesn't work on Game Pass
var ticker = gameObject.AddComponent<MyTicker>();
```

On Game Pass this throws a `TypeInitializationException` that names `MethodInfoStoreGeneric_AddComponent` and not your class.

</div>

<div class="pair yes">

**Do this:** let the toolkit add it. From its own test, where `St5Ticker` is an ordinary `MonoBehaviour` and `a` is a `GameObject`:

```csharp
var ta = ModInterop.AddComponent<St5Ticker>(a);
```

[`ModInterop.AddComponent`](xref:ModdingToolkit.ModInterop.AddComponent*) registers the class the first time and then adds it. On Steam it's the plain call. It returns `null` when the class can't be registered, and says why in the log. If Unity creates your component by itself, on a prefab you built for example, call [`ModInterop.Register`](xref:ModdingToolkit.ModInterop.Register*) once before that.

From [tests/ToolkitSelfTest/SelfTest050.cs](https://github.com/Wobbly-CWAN/ModdingToolkit/blob/v0.7.0/tests/ToolkitSelfTest/SelfTest050.cs), ModdingToolkit 0.7.0.

</div>

### Windows drawn with GUILayout.Window

Many Steam mods draw their own window in `OnGUI` with [`GUILayout.Window`](https://docs.unity3d.com/2022.3/Documentation/ScriptReference/GUILayout.Window.html). This one doesn't compile for Game Pass: the compiler stops with error CS1503, `cannot convert from 'method group' to 'UnityEngine.GUI.WindowFunction'`.

<div class="pair no">

**Won't work on Game Pass:**

```csharp
// Doesn't work on Game Pass
void OnGUI()
{
    _rect = GUILayout.Window(1234, _rect, DrawWindow, "My Mod");
}
```

</div>

<div class="pair yes">

**Do this:** describe what you want shown and let the toolkit draw it. Lost and Found's whole settings page:

```csharp
ModSettings.AddPage(mod, Texts.PageTitle, page =>
{
    if (!Plugin.Ready) page.Note(Texts.OffNote);
    page.Toggle(Texts.EnabledLabel, Plugin.Enabled);
    page.Slider(Texts.TimeoutLabel, Plugin.TimeoutMinutes, 1, 30);
    page.Note(Texts.PageNote);
});
```

The same code runs on both editions, and the page works with a mouse and with a controller. [`ModSettings.AddPage`](xref:ModdingToolkit.ModSettings.AddPage*) is for settings. For buttons that do something, use the in-game mod menu, [`ModMenu`](xref:ModdingToolkit.ModMenu): [the Examples page has one](examples.md#a-menu-entry-and-console-commands). It also has [a window of its own](examples.md#a-window-full-of-pictures).

From [LostAndFound/Page.cs](https://github.com/Wobbly-CWAN/LostAndFound/blob/v0.1.1/LostAndFound/Page.cs), Lost and Found 0.1.1.

</div>

### The build tells you

You don't have to remember this list. The build warns about most of it, on the Steam build too, so you see a problem before a Game Pass player does. Each warning names the fix.

| Warning | What it found |
|---|---|
| [CWAN001](https://github.com/Wobbly-CWAN/WobblyCWAN.Sdk#analyzer-cwan001) | A patch on a method that passes a small struct |
| [CWAN002](https://github.com/Wobbly-CWAN/WobblyCWAN.Sdk#analyzer-cwan002) | A transpiler, or a patch on a generic method |
| [CWAN003](https://github.com/Wobbly-CWAN/WobblyCWAN.Sdk#analyzer-cwan003) | `ref` or `out` on a field of a game struct, or a write into part of one |
| [CWAN004](https://github.com/Wobbly-CWAN/WobblyCWAN.Sdk#analyzer-cwan004) | Your method given to the game as a callback that takes a struct |
| [CWAN005](https://github.com/Wobbly-CWAN/WobblyCWAN.Sdk#analyzer-cwan005) | A cast or test for a game interface |
| [CWAN006](https://github.com/Wobbly-CWAN/WobblyCWAN.Sdk#analyzer-cwan006) | A game field looked up by its name |

CWAN003 and CWAN004 are rarer and have no example here yet. For CWAN003, read the struct into a variable, change it, and assign it back. For CWAN004, patch the game method that makes the callback. The SDK's README has a paragraph on each.

Not ready for Game Pass? Put `<Editions>Steam</Editions>` in your project file (the `.csproj`), inside its `<PropertyGroup>`, and come back to it later.

## Trying each edition

**Steam.** CWAN makes a modded instance, a separate copy of the game for mods, with its own saves, and your Steam game stays as it is.

**Game Pass.** CWAN adds the mods to the Game Pass game itself, and the toolkit keeps modded worlds apart from your Xbox saves. In CWAN, click **Add mods** for that game first. Its folder is the one named `Content` inside the game's folder in `XboxGames`, for example `C:\XboxGames\Wobbly Life\Content`. It has a file called `MicrosoftGame.config` in it.

Close the game, then build and copy your mod into it:

Steam:

```
dotnet build MyMod.csproj -c Release -t:Deploy -p:Edition=Steam -p:GameDir="C:\path\to\your\instance"
```

PC Game Pass:

```
dotnet build MyMod.csproj -c Release -t:Deploy -p:Edition=GamePass -p:GameDir="C:\XboxGames\Wobbly Life\Content"
```

[Make your first mod](getting-started.md#4-put-it-in-the-game) walks through it.

A build without warnings doesn't prove a mod works on Game Pass. Somebody has to play it there. [Testing a C# mod](testing.md#versions-and-editions) lists the versions and editions to try.

If you only have one edition, say so when you [ask for a listing](publishing.md#getting-listed-for-game-pass). Someone with the other edition may be able to try it for you; [ask in Discussions](https://github.com/orgs/Wobbly-CWAN/discussions).

## How the catalog lists the two

You write one catalog file, for the Steam zip. When your release also has a `MyMod-IL2CPP-<version>.zip`, and somebody has tried it in the Game Pass game, a maintainer adds one line to your file and the catalog makes the Game Pass entry from it. Each player then sees the one that fits their game.

Two conditions: your mod depends on ModdingToolkit (on Game Pass the toolkit is what keeps modded saves away from the Xbox cloud saves), and your zips are named the way the template names them. [CWAN-NetKAN's README](https://github.com/Wobbly-CWAN/CWAN-NetKAN#pc-game-pass-il2cpp-builds) has the details.

## After a game update

[When a new game version comes out](game-versions.md#when-a-new-game-version-comes-out) has the steps, in order.

Your catalog entry says which game versions a release works on, and CWAN only offers it to players on those. Put your patches in [named groups](examples.md#changing-the-games-own-code-with-a-way-out), so that an update which breaks one switches off that feature and not the whole mod. You can also [check your mod against a game version without starting the game](testing.md#check-other-game-versions-without-starting-them).

## Lua scripts

None of this applies to scripts. A script calls WobblyScript, not the game's own code, so the same pack runs on both editions; WobblyScript handles the difference between them. Hosting a pack was tested on Steam and on Game Pass with version 1.0.0. Some of what 1.1.0 added, among it areas and respawning, hasn't been run on Game Pass yet, and 1.2.0 hasn't been tried there.
<!-- WAITS: the Game Pass run of 1.2.0. -->
See [Lua scripts](lua-scripts.md).
