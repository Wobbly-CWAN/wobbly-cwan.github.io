---
title: Find and inspect things in the game
---

# Find and inspect things in the game

You see something in Wobbly Life and want your mod to change it. First you need its name in the game's code: which class it is, and which field holds the value.

There are two places to look, and you will use both:

- **The game's code**, in a decompiler. It shows every class and what its methods do.
- **The running game**, with an inspector. It shows which objects exist right now and what their values are.

This guide assumes you have a mod from [Make your first mod](getting-started.md) and an instance, your game with mods, to try it in. Reading what the game's methods do needs the Steam game. With PC Game Pass alone, you can read the names of classes, fields and methods, and find out the rest in the running game. On this page:

- [An example, start to finish](#an-example-start-to-finish)
- [Read the game's code](#read-the-games-code)
- [Look around in the running game](#look-around-in-the-running-game)
- [Two things your project needs](#two-things-your-project-needs)
- [List objects with your own code](#list-objects-with-your-own-code)
- [What differs on Game Pass](#what-differs-on-game-pass)

## How the game is put together

Wobbly Life is made with Unity. A few words come up everywhere:

| Word | What it is |
|---|---|
| **GameObject** | Anything in the world: a car, a sign, a lamp. It has a name and a place, and does little by itself |
| **Component** | A part attached to a GameObject that gives it a job. A `Renderer` draws it, a `Collider` makes it solid. The game's own classes are components too |
| **Transform** | The component every GameObject has. It holds the position, and the parent and children |
| **Scene** | A group of GameObjects that loads together. The island is made of many scenes, which come and go as you move around |
| **Prefab** | A saved GameObject that the game makes copies of. Copies usually have `(Clone)` at the end of their name |

So "what is this thing?" usually means: which GameObject is it, and which of the game's classes are attached to it?

## An example, start to finish

Some houses on the island have a sign in front, and you can buy the house there. Say you want to know where the price comes from.

**1. Guess a word, and search the code.** Open the game's `Game.dll` in ILSpy ([how](#read-the-games-code)) and search for `House`, types only. Among the results are `BuyHouseSign` and `BuyableHouse`. Good names: one is the sign, the other the house.

**2. Look at the members.** `BuyHouseSign` has a method `GetBuyableHouse()`, so a sign knows its house. `BuyableHouse` has a field `houseCost`, a whole number that starts at 1000, and a method `GetHousePrice()` that returns it.

**3. See who uses it.** Right-click `GetHousePrice` and choose **Analyze**. ILSpy lists what calls it: `UIPlayerBasedHouseBuyHouse`, the screen you buy the house on. Now look at `BuyableHouse.Buy`. It takes `houseCost` off the player's money directly, without calling `GetHousePrice`. A patch on `GetHousePrice` would therefore change the price on the screen and not what the player pays. Changing the field covers both.

**4. Check it in the game.** The number in the code is only what the field starts with. Unity stores a value for each house in the scene, and that one is used. So walk up to a sign, press F3 and point the camera at it: the "looking at" line names the object. To read its values, use [an inspector](#an-inspector-in-the-game) or type the `signs` command [below](#list-objects-with-your-own-code). When we tried it, one house cost 1000 and another 750.

**5. Notice who's in charge.** `Buy` stops at once when it isn't running on the server, which is the host's PC. A guest who changes `houseCost` on their own PC changes only what they see. If your mod has to work online, the change belongs on the host.

Now you have a class (`BuyableHouse`), a field (`houseCost`), and two things to watch out for. The [patching guide](patching.md) shows what to do with them.

## Read the game's code

What you can read depends on your edition:

| | Steam | PC Game Pass |
|---|---|---|
| Folder with the DLLs, in your instance | `Wobbly Life_Data/Managed/` | `BepInEx/interop/`. BepInEx makes it the first time the game starts with mods |
| Names of classes, fields and methods | Yes | Yes. Fields show up as properties |
| What a method does | Yes | No. Each method only passes the call on to the game's machine code |
| **Analyze**, to see what calls a method | Yes | No |

On Steam the game's code ships as .NET DLLs, and a **decompiler** turns a DLL back into readable C#. We use [ILSpy](https://github.com/icsharpcode/ILSpy), which is free and open source (MIT). The window is for Windows. On Linux, and on Windows too if you prefer a terminal, there's a command-line version. This installs it:

```
dotnet tool install -g ilspycmd
```

`-t` prints one class.

Steam:

```
ilspycmd -t BuyableHouse "<your instance>/Wobbly Life_Data/Managed/Game.dll"
```

PC Game Pass:

```
ilspycmd -t BuyableHouse "<your instance>/BepInEx/interop/Game.dll"
```

On PC Game Pass, look for the lines that start with `public`, such as `public unsafe int houseCost`, and skip the code inside them. [What differs on Game Pass](#what-differs-on-game-pass) says how to find out what a method does.

On Steam, to get all of it as files you can search with your editor:

```
ilspycmd -p -o game-code "<your instance>/Wobbly Life_Data/Managed/Game.dll"
```

Read it as much as you like, but keep it to yourself: it's the game makers' code. Don't put decompiled files in your repo or in a bug report.

Where to look. These files have the same names in both folders:

| File | What's in it |
|---|---|
| `Game.dll` | Nearly everything: players, vehicles, jobs, houses, menus |
| `HawkNetworking.dll` | Multiplayer |
| `Assembly-CSharp.dll` | A little, mostly for menus. In many other Unity games this is the main one |
| `UnityEngine.*.dll` | Unity itself. Its [documentation](https://docs.unity3d.com/2022.3/Documentation/ScriptReference/) says more than the code does |

### Ways to find the right class

- **Search for a word you can see.** `House`, `Plane`, `Weather`, `Wardrobe`. The game's class names are mostly plain English.
- **Follow the prefixes.** `UI...` is a screen or a part of one. `Player...` belongs to a player, and `Player...Movement` moves something: `PlayerPlaneMovement`, for example.
- **Use Analyze** (Steam). For a method it shows what calls it and what it calls. For a field, what reads it and what changes it. This is how you get from a class that is nearly right to the one you want.
- **Work backwards from an object.** If you can see the thing but not guess its name, find it in the running game first, and read the class name off its components.

### Two programs in one folder

This is about Steam. The Steam folder holds two builds of the game: `Wobbly Life.exe` with `Wobbly Life_Data`, and `Wobbly Life_EOS.exe` with `Wobbly Life_EOS_Data`, for crossplay. Each has its own `Game.dll`. They're nearly the same, and differ most in networking. CWAN starts the crossplay one unless you change it. If what you read doesn't match what you see, check that you opened the DLL of the program you're running.

## Look around in the running game

### What the toolkit shows you

ModdingToolkit is in every modded instance, so these are always there:

- **F3** opens the debug screen. Its **looking at** line gives you the name of a thing: point the middle of the camera at it, and the line shows the object's full path, its layer and how far away it is. At a house sign it says `looking at: ForSaleSign (4), layer 12 (World), 3.3 m, net id 1183`. It sees up to 500 metres, and only things with a solid collider. The **vehicle** line does the same for the vehicle you're in. Above those are your position, the ground below you, speed, time, weather and the save slot. F3 held with C copies the position.
- **F6** opens the [console](../console/). `pos` prints where you are, `scene` the current scene and game mode, `net` the session and who's in it, and `mods` every loaded plugin, with any part that switched itself off.

<figure class="cwan-preview"><img src="previews/b01-looking-at.jpg" alt="The debug screen&#x27;s lines for a player: position, facing, ground, speed, vehicle, and last, looking at: ForSaleSign (4), layer 12 (World), 3.3 m, net id 1183." width="708" height="158" loading="lazy"></figure>

Your mod can add its own lines to the debug screen, for a value you want to watch while you play. In your plugin class:

```csharp
DebugScreen.AddSection(this, "My mod", () => new[] { "cars near you: " + _cars });
```

`_cars` stands for a number your mod keeps. The function runs a few times a second, and only while the screen is open. [`AddPlayerSection`](xref:ModdingToolkit.DebugScreen.AddPlayerSection*) does the same for each split-screen player.

### An inspector in the game

An inspector is a BepInEx plugin that opens a window in the game, where you can click through every object, read its fields and change them. Two are kept up to date:

| | [UnityExplorer](https://github.com/yukieiji/UnityExplorer) (yukieiji's version) | [RuntimeUnityEditor](https://github.com/ManlyMarco/RuntimeUnityEditor) |
|---|---|---|
| Steam | Search for it in CWAN | From its releases: `RuntimeUnityEditor.Bepin5_...zip` |
| PC Game Pass | Search for it in CWAN | There is one, but its author calls it unstable and says many features are broken |
| Opens with | F7. It's also open when the game starts | F12 |
| License | GPL-3.0 | GPL-3.0 |

You may find an older UnityExplorer by sinai-dev. That's the original, and it has been archived since 2023.

We tried UnityExplorer 4.13.6 with Wobbly Life 1.2 on Steam and on PC Game Pass. It loads, finds objects with Object Search and shows their fields. We haven't tried Mouse Inspect, Scene Explorer, changing a value or the C# console, or older versions of the game. We haven't tried RuntimeUnityEditor. If you do, [tell us](https://github.com/orgs/Wobbly-CWAN/discussions) and we'll update this page.

To install UnityExplorer, search for `UnityExplorer` in CWAN and install it like a mod. RuntimeUnityEditor's zip has a `BepInEx` folder that goes over the one in your instance. On Steam, use a separate instance for an inspector. On PC Game Pass, make a new world for it. An inspector can change and delete anything, and the game may save the result.

UnityExplorer's window is open when the game starts. F7 closes and opens it. While it's open, the mouse belongs to the window, so close it before you go back to playing. The game may run slower while it's open, more so on PC Game Pass. F2, F3 and F6 keep working.

In UnityExplorer, these parts help most:

- **Object Explorer > Object Search**. Type a class name such as `BuyableHouse` to list every one that's loaded.
- **Mouse Inspect**, a dropdown in the Inspector panel. Choose **World**, then click a thing in the world. It finds objects that have a collider. Choose **UI** for something on a menu.
- **Object Explorer > Scene Explorer**. All objects as a tree, scene by scene.
- **The inspector itself**. For a GameObject it lists the components. Click one to see its fields and properties, change a value, and press Apply.

For our example: search for `BuyableHouse`, click a house in the list and find `houseCost` among its fields. On PC Game Pass, a list may show `[?]` instead of its length.

<figure class="cwan-preview"><img src="previews/i01-unityexplorer-house.jpg" alt="UnityExplorer over the game: a search for BuyableHouse with 23 results, and the inspector showing the fields of Apartment_1, with houseCost 500." width="960" height="540" loading="lazy"><figcaption>UnityExplorer on Steam. The list on the left has the 23 houses that can be bought, and this one costs 500.</figcaption></figure>

To start from the sign instead, try Mouse Inspect on it. You may land on a child object, such as the board. Go up through the parents until one has a `BuyHouseSign` component.

**Try a change here before you write code.** If you set a field in the inspector and nothing happens in the game, a patch that sets the same field won't help either. The value may be copied somewhere else when the world loads, or set again every frame.

Two limits to know. Objects far away may not be loaded, so stand near the thing you're looking for. And if the inspector doesn't react to keys or the mouse, look at "Common issues" in its README.

## Two things your project needs

The other guides use these two as well, so add them once.

**The game's code.** Your project has to know the game's classes. Add this to `HelloWobbly.csproj`, above `</Project>`:

```xml
<ItemGroup>
  <GameReference Include="Game;HawkNetworking" />
</ItemGroup>
```

The names are those of the DLLs in the table [above](#read-the-games-code), without `.dll`. The project's build also makes private members of the game reachable, so you can write them like any other.

**The log, from every class.** `Log` belongs to your plugin class. To write to the log from your other classes, add this to `Plugin`:

```csharp
internal static BepInEx.Logging.ManualLogSource L { get; private set; }
```

Then make this the first line of `Awake`:

```csharp
L = Log;
```

Without that line `L` stays `null`, and the first class that uses it stops with a `NullReferenceException`. Now any class of your mod can write `Plugin.L.LogInfo("...")`.

## List objects with your own code

The debug screen gives you an object's path, but not its components. A few lines in your own mod do, and they build for both editions. This file adds two console commands. `near` lists every object with a collider within 5 metres of you, its parents, and their components. `signs` answers the question from the example.

```csharp
#if DEBUG
using System.Collections.Generic;
using System.Linq;
using ModdingToolkit;
using UnityEngine;

namespace HelloWobbly
{
    // Console commands for finding things. Only in Debug builds, so players never get them.
    internal static class Inspect
    {
        internal static void Register(Plugin mod)
        {
            ModConsole.Add(mod, "near", "near: lists the objects within 5 m of you.", Near);
            ModConsole.Add(mod, "signs", "signs: lists the house signs and their prices.", Signs);
        }

        private static void Near(ConsoleCall call)
        {
            if (call.Player?.Position is not Vector3 here) { call.Error("No player in the world yet"); return; }
            var seen = new HashSet<int>();
            foreach (var hit in Physics.OverlapSphere(here, 5f))
            {
                // Walk up from the part with the collider to the top object.
                for (var t = hit.transform; t != null; t = t.parent)
                {
                    if (!seen.Add(t.gameObject.GetInstanceID())) break;
                    var names = t.GetComponents<Component>().Where(c => c != null).Select(c => c.GetType().Name);
                    call.Reply(PathOf(t) + "  [" + string.Join(", ", names) + "]");
                }
            }
        }

        private static void Signs(ConsoleCall call)
        {
            foreach (var sign in Object.FindObjectsOfType<BuyHouseSign>())
            {
                var house = sign.GetBuyableHouse();
                if (house != null) call.Reply(PathOf(house.transform) + ": " + house.houseCost);
            }
        }

        private static string PathOf(Transform t) => t.parent == null ? t.name : PathOf(t.parent) + "/" + t.name;
    }
}
#endif
```

To use it:

1. Save it as `Inspect.cs` next to `Plugin.cs`.
2. `BuyHouseSign` is a class of the game, so the project needs the [reference to the game's code](#two-things-your-project-needs).
3. In `Plugin.cs`, at the end of `Awake`, add:

   ```csharp
   #if DEBUG
   Inspect.Register(this);
   #endif
   ```

4. Build and copy it with `-c Debug` instead of `-c Release`:

   Steam:

   ```
   dotnet build HelloWobbly/HelloWobbly.csproj -c Debug -t:Deploy -p:Edition=Steam -p:GameDir="C:\path\to\your\instance"
   ```

   PC Game Pass:

   ```
   dotnet build HelloWobbly/HelloWobbly.csproj -c Debug -t:Deploy -p:Edition=GamePass -p:GameDir="C:\XboxGames\Wobbly Life\Content"
   ```

Load a world, stand next to something, press F6 and type `near`. Each line is an object's path and, in brackets, its components. Among the lines at a house sign is this one, shortened here:

```text
ForSaleSign (4)  [Transform, BoxCollider, ..., BuyHouseSign, ...]
```

<figure class="cwan-preview"><img src="previews/b02-near-command.jpg" alt="The console after the command near: a list of posts and fences, each with its components in brackets." width="960" height="183" loading="lazy"></figure>

Skip the Unity ones, such as `Transform`, `MeshRenderer` and `BoxCollider`. The other names are classes to look up in ILSpy.

What the code uses:

- [`Physics.OverlapSphere`](https://docs.unity3d.com/2022.3/Documentation/ScriptReference/Physics.OverlapSphere.html) finds colliders around a point. A thing without a collider doesn't show up.
- [`FindObjectsOfType`](https://docs.unity3d.com/2022.3/Documentation/ScriptReference/Object.FindObjectsOfType.html) finds every loaded object with a component, but not inactive ones. It searches everything, so don't call it every frame: [Performance](performance.md) shows what that costs.
- `house.houseCost` is private in the game, and [the project's build](#two-things-your-project-needs) makes it reachable.

If the game destroys an object, your variable still holds something, but using it throws an error. Check `if (house != null)` before you use an object you've kept.

## What differs on Game Pass

On Game Pass the game's code is machine code, so there are no method bodies for ILSpy to show. What works instead:

- **See which names exist.** Open the DLLs in `BepInEx/interop` in ILSpy, as in [Read the game's code](#read-the-games-code).
- **Watch a method run.** [Patch it](patching.md) with a postfix that writes its arguments and its result to the log. Then do the thing in the game and see which values appear. If no line appears, the game may not call the method, or it may be [built into its caller](patching.md#on-game-pass).
- **Read mods that do something similar.** [C# examples](examples.md) links to the code of ours, with the names of the game's methods they use.
- **Read the Steam version**, if you have that too. The two are built from the same game, and most classes match. Achievements, sign-in, saving and online play don't.
- **Ask** [the people who make mods](https://github.com/orgs/Wobbly-CWAN/discussions) what a method does. An explanation is fine to share; the game's code isn't.
- **Find values in the running game**, with the commands above, which we ran on both editions, or with an inspector.

Then there are the things that compile and don't work there, such as looking up a field by its name. They're listed in [Steam and Game Pass](steam-and-game-pass.md#what-you-cant-do-on-game-pass).

## Where to go next

- [Patching](patching.md): change what the method you found does.
- [Debugging](debugging.md): stop the game in the middle of your code and look at every value.
- [What to use for what](https://github.com/Wobbly-CWAN/mod-template/blob/main/AGENTS.md#what-to-use-for-what): the toolkit may already have a call for the thing you found.
