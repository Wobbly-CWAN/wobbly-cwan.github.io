---
title: Patching
---

# Patching

A patch is a method of yours that runs before or after one of the game's methods. With it you can react to something the game does, change it, or stop it. This page builds one patch from start to finish and then covers the cases you'll meet after that.

You need a mod that runs; [Make your first mod](getting-started.md) gets you there. The library that does the work is called Harmony. It comes with BepInEx, so there's nothing to install.

<figure class="dia">
<svg viewBox="0 0 360 252" role="img" aria-label="The order when the game calls a patched method: first your prefix, which can skip the game's method, then the game's own method, then your postfix.">
<rect class="hi" x="10" y="10" width="340" height="60" rx="10"/>
<text x="24" y="35">Your prefix</text><text class="s" x="24" y="56">Runs first; can skip the game's method</text>
<path class="l" d="M180 70V84"/><path class="a" d="M180 95l-7-11h14z"/>
<rect class="b" x="10" y="96" width="340" height="60" rx="10"/>
<text x="24" y="121">The game's method</text><text class="s" x="24" y="142">Does what it always does</text>
<path class="l" d="M180 156V170"/><path class="a" d="M180 181l-7-11h14z"/>
<rect class="hi" x="10" y="182" width="340" height="60" rx="10"/>
<text x="24" y="207">Your postfix</text><text class="s" x="24" y="228">Runs last; can change the result</text>
</svg>
</figure>

## Do you need a patch?

A patch depends on the game's own code, and a game update can change that code. Look for something steadier first:

| You want to | Try this first |
|---|---|
| Know when a world has loaded or is about to go | [`ModWorld.Loaded` and `ModWorld.Unloading`](xref:ModdingToolkit.ModWorld) |
| Know where a player is, or whether they're seated or knocked out | [`ModPlayer`](xref:ModdingToolkit.ModPlayer) |
| Check or refuse a network call | [`ModRpc.Guard`](xref:ModdingToolkit.ModRpc.Guard*) |
| Show a message, menu or setting | The toolkit; [the template's table](https://github.com/Wobbly-CWAN/mod-template/blob/main/AGENTS.md#what-to-use-for-what) lists what it has |
| React when one object you already have does something | An event of the game, if it has one |

### Using one of the game's events

Many game classes have fields that start with `on`, such as `RagdollController.onServerKnockout`. The game calls every method that was added to them. [`ModInterop.Hook`](xref:ModdingToolkit.ModInterop.Hook*) adds your method, on Steam and on Game Pass:

<!-- UNVERIFIED: P-hook. In game the hook logged the first knockout; that it hears every later one too, and stops after Dispose, waits for the rerun. -->

```csharp
ModHook hook = ModInterop.Hook(this, character.GetRagdollController(), "onServerKnockout",
    new Action(() => Log.LogInfo("Knocked out")));

// When you no longer need it:
hook.Dispose();
```

`character` is the `PlayerCharacter` you want to listen to. An event belongs to one object. If you want to hear from every player, including those who join later, you have to add your method to each new object. One patch covers them all, because it sits on the class.

## A patch from start to finish

The goal: each time a player on this PC is knocked out, a message counts it.

### 1. Find the method

Open the game's `Game.dll` in ILSpy ([how](inspecting.md#read-the-games-code)) and search for the word you'd use yourself, here "knockout". The class `RagdollController` has these two, among others:

```csharp
public void Knockout()
public bool IsKnockedout()
```

Before you patch a method, answer three questions in ILSpy:

- **Who calls it?** Right-click it and choose **Analyze**. `Knockout` is called from several places, such as a hard fall. Patch the method and you catch them all.
- **Does it always do something?** `Knockout` can return without a knockout, for example when the player is already down. So "the method was called" and "someone was knocked out" are different things.
- **On which PC does it work?** `Knockout` only acts on the host. In someone else's game, your patch may run and nothing has happened.

The second and third answers shape the patch: it has to compare before and after.

### 2. Write the patch

The project needs [the reference to the game's code](inspecting.md#two-things-your-project-needs).

The patch is two methods in a class of their own:

```csharp
internal static class KnockoutPatch
{
    internal static void Prefix(RagdollController __instance, out bool __state)
    {
        __state = true;   // "already knocked out": if the next line fails, nothing is counted
        try { __state = __instance.IsKnockedout(); }
        catch (Exception e) { ModSafe.Report(Plugin.Instance, "Knockout prefix", e); }
    }

    internal static void Postfix(RagdollController __instance, bool __state)
    {
        try
        {
            if (__state || !__instance.IsKnockedout()) return;
            var character = __instance.GetComponent<PlayerCharacter>();
            if (character == null) return;
            ModPlayer player = Net.PlayerFor(character.GetPlayerController());
            if (player == null || !player.IsLocal) return;
            Plugin.Count++;
            ModNotify.Show(Plugin.Instance, player, ModNotifyPlace.Feed, "Ouch! Knockout number " + Plugin.Count);
        }
        catch (Exception e) { ModSafe.Report(Plugin.Instance, "Knockout postfix", e); }
    }
}
```

The **prefix** runs before the game's method and the **postfix** after it. Harmony fills in the parameters by their names. `__instance` is the object the method was called on. `__state` is a note from the prefix to the postfix. Both start with two underscores.

### 3. Attach it

```csharp
[BepInPlugin(MyPluginInfo.PLUGIN_GUID, MyPluginInfo.PLUGIN_NAME, MyPluginInfo.PLUGIN_VERSION)]
[BepInDependency(ModdingToolkitPlugin.PluginGuid, MyPluginInfo.TOOLKIT_MIN)]
[ModNetwork(NetworkSide.Host)]
public class Plugin : ToolkitMod
{
    internal static Plugin Instance { get; private set; }
    internal static int Count;

    private void Awake()
    {
        Instance = this;
        PatchGroup group = ModPatches.Group(this, "Knockout counter", g =>
            g.Patch(g.MethodNoArgs(typeof(RagdollController), "Knockout"),
                prefix: new HarmonyMethod(typeof(KnockoutPatch), nameof(KnockoutPatch.Prefix)),
                postfix: new HarmonyMethod(typeof(KnockoutPatch), nameof(KnockoutPatch.Postfix))));
        if (!group.Active) Log.LogWarning("Knockouts aren't counted: " + group.Error);
    }
}
```

At the top of the file you need `using System;`, `using BepInEx;`, `using HarmonyLib;` and `using ModdingToolkit;`.

`g.MethodNoArgs` looks the method up and throws a clear error if the game no longer has it. The [group](xref:ModdingToolkit.ModPatches) catches that error, removes the patches it had made and stays off. The rest of your mod goes on.

### 4. Try it

[Build it and put it in your instance](getting-started.md#4-put-it-in-the-game), load your own world, and jump off something high. A message at the left says "Ouch! Knockout number 1".

<figure class="cwan-preview"><img src="previews/b03-knockout-message.jpg" alt="A player lies knocked out on a slope. At the left it says: Ouch! Knockout number 1." width="960" height="277" loading="lazy"></figure>

<!-- UNVERIFIED: P-once. The first knockout counted once on both editions; that a second one counts to 2, and that a knockout of a player who is already down isn't counted, waits for the rerun. -->

Nothing happened? Go to [Did my patch run?](#did-my-patch-run)

## What a patch method can ask for

| Parameter | What you get |
|---|---|
| `__instance` | The object the method was called on. A static method has none |
| `newTime`, or any name the game's method uses | That argument. The name has to match exactly |
| `__0`, `__1` | The first argument, the second, and so on. Helpful when a name differs between game versions |
| `__result` | What the method returns. In a postfix it's the finished answer |
| `__state` | Your own value, from the prefix to the postfix in the same class |
| `___speed` | The private field `speed`. Three underscores, and Steam only: [use `__instance.speed`](steam-and-game-pass.md#looking-up-a-game-field-by-its-name) |
| `__runOriginal` | In a postfix, whether the game's method ran or was skipped |

Add `ref` to change a value. Without it you change your own copy, and the game never sees it. [Harmony's list](https://harmony.pardeike.net/articles/patching-injections.html) has the rest.

### Changing an argument

Host Tools locks the weather by swapping the number the game is about to use:

```csharp
private static void WeatherPrefix(ref int weatherIndex)
{
    try
    {
        if (_bypass || !WeatherLocked) return;
        int locked = LockedWeatherIndex();
        if (locked >= 0) weatherIndex = locked;
    }
    catch (Exception e) { ModSafe.Report(HostToolsPlugin.Instance, "weather lock", e); }
}
```

From [HostTools/WorldLocks.cs](https://github.com/Wobbly-CWAN/HostTools/blob/v0.3.0/HostTools/WorldLocks.cs), Host Tools 0.3.0. `_bypass` is a switch the mod turns on when it calls the game's method itself, so its own call goes through unchanged. On Game Pass the mod leaves this patch out and sets the weather again twice a second. Checking now and then is sometimes the better answer.

### Changing a result

`DayNightCycle.CalculateTimeString` turns the time of day into text. A postfix can write its own:

```csharp
private static void ClockPostfix(float timeOfDay, ref string __result)
{
    // The game counts in degrees: 0 is 6 am, 90 is noon.
    int minutes = (int)((timeOfDay / 15f + 6f) % 24f * 60f);
    __result = (minutes / 60).ToString("00") + ":" + (minutes % 60).ToString("00");
}
```

The game also calls this method from a second thread. Unity's own calls only work on the main thread, so a patch like this one has to stay with numbers and text.

### Skipping the game's method

A prefix that returns `bool` decides whether the game's method runs. `false` skips it. [Steam and Game Pass](steam-and-game-pass.md#transpilers) shows Cheats Menu's "no knockout" doing that.

Before you skip a method, read all of it. `DayNightCycle.SetTimeOfDay` moves the clock, and it also starts the next day. Skip it to freeze the time, and new days stop too. Host Tools had to start them itself.

When you skip a method that returns something, set `__result` as well. Otherwise the caller gets `null`, `0` or `false`.

## Choosing the right method: harder cases

### Several methods with one name

`PlayerVehicle` has two methods called `IsPersonalVehicle`. Say which one you mean by its parameter types:

```csharp
MethodInfo noArguments = g.MethodNoArgs(typeof(PlayerVehicle), "IsPersonalVehicle");
MethodInfo withPlayer = g.Method(typeof(PlayerVehicle), "IsPersonalVehicle", typeof(PlayerController));
```

`g.Method` with only a name works when the name is unique. If it isn't, the lookup fails and the group is off.

### Methods in a base class

A method marked `virtual` can have a second version in a class further down, marked `override`. If you patch the base version and the game calls the override, your patch runs only if the override calls `base`. Look in ILSpy for overrides and patch the one that's used. Host Tools ran into this: `HostServer` is in `WobblyNetworkManager`, and the Steam version of the game has its own in `WobblyNetworkManagerSteam` that doesn't call the first.

### Properties

A property is one or two methods. Get the one you want from the property:

```csharp
MethodInfo getter = g.Need(g.Property(typeof(SomeGameClass), "Speed").GetGetMethod(true), "SomeGameClass.Speed");
```

For the other half, use `GetSetMethod(true)`. Many getters are a single line, and those are the ones most likely to give trouble on [Game Pass](#on-game-pass).

### Coroutines

A coroutine is a method that returns `IEnumerator` and pauses at each `yield`. Calling it only prepares it. A postfix on it therefore runs before the first line of the coroutine, not after the last.

To do something at the end, wrap what it returns. `WorldManagerSleep.SleepProcess` is the coroutine that runs when everyone goes to bed:

```csharp
internal static void Postfix(ref IEnumerator __result) => __result = Then(__result);

private static IEnumerator Then(IEnumerator original)
{
    while (original.MoveNext()) yield return original.Current;
    // The coroutine is done. Your own code goes here.
}
```

This is for Steam. On Game Pass the game's `IEnumerator` is a different type, and this code doesn't compile. A way that works on both is to patch an ordinary method the coroutine calls near its end. `SleepProcess` calls `DayNightCycle.SetMorning`, for example.

### Generic methods

A generic method has a `<T>` after its name. One patch on it can hit several types at once, or miss the one you meant. Patch an ordinary method that calls it. The build warns you with [CWAN002](https://github.com/Wobbly-CWAN/WobblyCWAN.Sdk#analyzer-cwan002).

### Changing one line in the middle

That's what a transpiler does: it rewrites the instructions inside a method. It breaks more often after game updates than a prefix or a postfix, and [it has no effect on Game Pass](steam-and-game-pass.md#transpilers). That section lists what to use in its place. Harmony has [a guide to transpilers](https://harmony.pardeike.net/articles/patching-transpiler.html) for Steam-only mods.

## Patches that fail safely

On Steam, an exception in your patch goes to whichever game method made the call, and that method stops halfway. Two habits prevent it.

**Catch everything inside the patch.** [`ModSafe.Report`](xref:ModdingToolkit.ModSafe.Report*) logs the first failure under each name and counts the others, so a patch that runs every frame doesn't fill the log. If a prefix returns `bool`, return `true` after an error, so the game does what it would have done without you.

**Put each feature in its own group.** If one patch in a group can't be made, the whole group is removed, and you never run with half a feature. Players see on your mod's settings page that it isn't available on their game version. For a part you can do without, use `Optional`:

```csharp
ModPatches.Group(this, "Vehicles", g =>
{
    g.Patch(g.Method("PlayerVehicle", "SetVehicleEnabled"), postfix: new HarmonyMethod(typeof(Vehicles), nameof(Vehicles.EnabledPostfix)));
    g.Optional("Evacuate", o =>
        o.Patch(o.Method("PlayerVehicle", "EvacuateAll"), postfix: new HarmonyMethod(typeof(Vehicles), nameof(Vehicles.EvacuatePostfix))));
});
```

If "Evacuate" fails, "Vehicles" stays on.

> [!NOTE]
> `ToolkitMod` also applies every class marked `[HarmonyPatch]` on its own. Use the attribute or a group for a patch, never both, or it runs twice.

## More than one game version

Methods get renamed, moved and given new parameters. These help:

- **Write type names as text** when a class doesn't exist in every version: `g.Method("PlayerVehicle", "EvacuateAll")`. A `typeof` on a missing class can make the whole method around it fail.
- **Use `__0`** when only the parameter's name changed.
- **Look for the new method first, then the old one:**

```csharp
MethodInfo target = AccessTools.Method(typeof(PlayerVehicle), "NewName")
    ?? AccessTools.Method(typeof(PlayerVehicle), "OldName");
g.Patch(g.Need(target, "PlayerVehicle.NewName or OldName"), postfix: after);
```

`g.Need` turns "nothing found" into an error that names what was missing. The group is then off and the log says why.

Say which versions you tried with `[TestedGameVersions("1.2.0.0")]` on your plugin class. On any other version the log has a warning.

## Two mods, one method

Any number of mods can patch the same method. Three rules make that work:

- **Every prefix runs,** also when an earlier one returned `false`. This is how HarmonyX, the version in BepInEx, does it. The original Harmony stops there, so guides written for it may say otherwise. Add a `bool __runOriginal` parameter to your prefix if it should do nothing when another mod has already skipped the method.
- **Every postfix runs too,** even when the game's method was skipped.
- **Order:** `[HarmonyPriority(Priority.High)]` above your patch method makes it run earlier, `Priority.Low` later. A postfix that should have the last word on `__result` needs a low one.

Change as little as you can. `__result += 1` keeps another mod's change; `__result = 5` removes it. And prefer a postfix to skipping the method, because a skipped method is gone for everybody.

## On Game Pass

[Steam and Game Pass](steam-and-game-pass.md#what-you-cant-do-on-game-pass) covers what fails there and the warnings the build gives. Two more things are about choosing a method, and the build can't see them:

**The method may be built into its caller.** The tool that made the Game Pass version copies short methods into the places that call them. Your patch then sits on a method nobody calls. There's no error. Playable Area Expansion wanted to skip `UpdateDestroyWhenOutOfChunk`, a small method of `WorldDynamicObject`. On Game Pass it patches the caller instead:

```csharp
[HarmonyPatch(typeof(WorldDynamicObject), "UpdateChunkPosition")]
internal static class NoDespawnPastTheGrid
{
    private static void Prefix(WorldDynamicObject __instance)
    {
        if (PastTheGrid.Skip(__instance)) __instance.bTriggerPendDestroy = false;
    }
}
```

That file is in a folder named `Il2Cpp`, and the Steam way is in one named `Mono`: [Game Pass](https://github.com/Wobbly-CWAN/PlayableAreaExpansion/blob/v1.2.0/PlayableAreaExpansion/Il2Cpp/NoDespawn.Il2Cpp.cs), [Steam](https://github.com/Wobbly-CWAN/PlayableAreaExpansion/blob/v1.2.0/PlayableAreaExpansion/Mono/NoDespawn.Mono.cs).

**Two methods can share their code.** Methods that do the same, such as all empty ones, are stored once. A patch on one would hit every one of them. `g.Patch` checks for this and switches the group off with a reason in the log. `g.Harmony.Patch` skips that check, so use `g.Patch`.

In both cases, pick a longer method: the caller, or one that's called along the way.

<a id="did-my-patch-run"></a>

## Did my patch run?

1. **Is it attached?** Type `mods` in the console (F6): it lists the groups that are off, and the log says why.
2. **Does it run?** Put a log line at the start of the patch, before any `if`.
3. **It runs, and nothing changes?** Look for a missing `ref`, or a game method that sets the value again afterwards.

[A patch doesn't run](debugging.md#a-patch-doesnt-run) goes through each of these, with the causes and what to do. To stop inside a patch and read its values, see [Attach a debugger](debugging.md#attach-a-debugger).

## Look it up

- [`ModPatches`](xref:ModdingToolkit.ModPatches), [`PatchGroup`](xref:ModdingToolkit.PatchGroup), [`ModSafe`](xref:ModdingToolkit.ModSafe) and [`ModInterop`](xref:ModdingToolkit.ModInterop) in the reference
- [Harmony's guide to patching](https://harmony.pardeike.net/articles/patching.html)
- [What HarmonyX does differently](https://github.com/BepInEx/HarmonyX/wiki/Difference-between-Harmony-and-HarmonyX)
- [Changing the game's own code, with a way out](examples.md#changing-the-games-own-code-with-a-way-out), from Host Tools
