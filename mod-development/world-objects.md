---
title: Things in the world
---

# Things in the world

On this page your mod puts a crate on the road and a delivery truck behind it. Both are still there after you drive away and come back. You also learn why other things disappear, float in the air or show up twice, and what to do about it.

<figure class="cwan-preview"><img src="previews/w01-crate-and-truck.jpg" alt="A light grey cube on a road, with a grey ball on top of it. Right behind it is the back of a delivery truck." width="960" height="540" loading="lazy"><figcaption>The crate, the truck that is only a model, and the ball from further down this page, on PC Game Pass.</figcaption></figure>

You need the project from [Make your first mod](getting-started.md). The code here ran in the game on version 1.2, on Steam and on PC Game Pass, unless a section says otherwise.

- [The world loads in squares](#the-world-loads-in-squares)
- [Put an object in the world](#put-an-object-in-the-world)
- [Use a model of the game](#use-a-model-of-the-game)
- [Drive away and come back](#drive-away-and-come-back)
- [Keep it until the next time you play](#keep-it-until-the-next-time-you-play)
- [Keep one of the game's own things](#keep-one-of-the-games-own-things)
- [Find it again](#find-it-again)
- [Add a part to a vehicle](#add-a-part-to-a-vehicle)
- [Put a player into a vehicle](#put-a-player-into-a-vehicle)
- [Swap one vehicle for another](#swap-one-vehicle-for-another)
- [When it doesn't work](#when-it-doesnt-work)

## The world loads in squares

The island is too big to keep in memory all at once. The game cuts it into squares of 100 by 100 metres and loads only the ones near a player.

<figure class="dia" id="squares">
<svg viewBox="0 0 360 386" role="img" aria-label="A map cut into squares of 100 metres. The 4 by 4 squares around the player are loaded, the others are not. A crate stands in a square that is not loaded.">
<rect class="b" x="36" y="10" width="46" height="46" rx="4"/>
<rect class="b" x="84" y="10" width="46" height="46" rx="4"/>
<rect class="b" x="132" y="10" width="46" height="46" rx="4"/>
<rect class="b" x="180" y="10" width="46" height="46" rx="4"/>
<rect class="b" x="228" y="10" width="46" height="46" rx="4"/>
<rect class="b" x="276" y="10" width="46" height="46" rx="4"/>
<rect class="b" x="36" y="58" width="46" height="46" rx="4"/>
<rect class="hi" x="84" y="58" width="46" height="46" rx="4"/>
<rect class="hi" x="132" y="58" width="46" height="46" rx="4"/>
<rect class="hi" x="180" y="58" width="46" height="46" rx="4"/>
<rect class="hi" x="228" y="58" width="46" height="46" rx="4"/>
<rect class="b" x="276" y="58" width="46" height="46" rx="4"/>
<rect class="b" x="36" y="106" width="46" height="46" rx="4"/>
<rect class="hi" x="84" y="106" width="46" height="46" rx="4"/>
<rect class="hi" x="132" y="106" width="46" height="46" rx="4"/>
<rect class="hi" x="180" y="106" width="46" height="46" rx="4"/>
<rect class="hi" x="228" y="106" width="46" height="46" rx="4"/>
<rect class="b" x="276" y="106" width="46" height="46" rx="4"/>
<rect class="b" x="36" y="154" width="46" height="46" rx="4"/>
<rect class="hi" x="84" y="154" width="46" height="46" rx="4"/>
<rect class="hi" x="132" y="154" width="46" height="46" rx="4"/>
<rect class="hi" x="180" y="154" width="46" height="46" rx="4"/>
<rect class="hi" x="228" y="154" width="46" height="46" rx="4"/>
<rect class="b" x="276" y="154" width="46" height="46" rx="4"/>
<rect class="b" x="36" y="202" width="46" height="46" rx="4"/>
<rect class="hi" x="84" y="202" width="46" height="46" rx="4"/>
<rect class="hi" x="132" y="202" width="46" height="46" rx="4"/>
<rect class="hi" x="180" y="202" width="46" height="46" rx="4"/>
<rect class="hi" x="228" y="202" width="46" height="46" rx="4"/>
<rect class="b" x="276" y="202" width="46" height="46" rx="4"/>
<rect class="b" x="36" y="250" width="46" height="46" rx="4"/>
<rect class="b" x="84" y="250" width="46" height="46" rx="4"/>
<rect class="b" x="132" y="250" width="46" height="46" rx="4"/>
<rect class="b" x="180" y="250" width="46" height="46" rx="4"/>
<rect class="b" x="228" y="250" width="46" height="46" rx="4"/>
<rect class="b" x="276" y="250" width="46" height="46" rx="4"/>
<circle class="a" cx="179" cy="153" r="7"/><text class="s" x="203" y="182" text-anchor="middle">Player</text>
<rect class="a" x="292" y="26" width="14" height="14"/><text class="s" x="299" y="53" text-anchor="middle">Crate</text>
<path class="l" d="M37 304V312H81V304"/><text class="s" x="92" y="316">100 metres</text>
<rect class="hi" x="36" y="332" width="18" height="18" rx="4"/><text class="s" x="62" y="346">Loaded: about 200 m to each side</text>
<rect class="b" x="36" y="360" width="18" height="18" rx="4"/><text class="s" x="62" y="374">Not loaded: no roads, signs or loose things</text>
</svg>
<figcaption>Seen from above, with the game's default setting. Players can choose a longer or shorter distance in the game's options.</figcaption>
</figure>

When you move on, the game unloads the squares behind you, and what belongs to them goes too. When you come back, it loads them again from its own files. What happens to a thing depends on what kind of thing it is:

| Thing | When its square unloads |
|---|---|
| A road, a sign, a street lamp, a fence | It goes with the square, and comes back as the game made it. A broken lamp is whole again, and what your mod changed on it is lost |
| A house you can buy | It stays, because the big areas such as the City load once and are kept. But on the host's PC its walls and floors can stop being solid |
| A loose thing: a box, an empty car | The game deletes it |
| A car with a driver | The game holds it still where it is until the square is there |
| An object your code made | It stays. The road below it may be gone |

We tried the last row in the game, and saw lamps and fences come back whole. The other rows come from reading the code of game version 1.2.

There are 30 by 30 squares. They end 1500 metres from [the island's zero point](places.md), and no square ever loads past that.

In an online game the **host**, the player whose game the others joined, has the PC that decides which squares are loaded. It does that around every player.

## Put an object in the world

This file adds a [console](../console/) command, `crate`, that puts a cube on the ground three metres in front of you. Save it as `Things.cs` next to `Plugin.cs`:

```csharp
using ModdingToolkit;
using UnityEngine;

namespace HelloWobbly
{
    internal static class Things
    {
        private static ModScope _world;
        internal static GameObject Crate;

        internal static void Init(Plugin mod)
        {
            ModWorld.Loaded += kind =>
            {
                if (kind == WorldKind.Island) _world = ModScope.Begin(mod, "things");
            };
            ModConsole.Add(mod, "crate", "crate: puts a crate in front of you.", call => PutCrate(call.Player));
        }

        // A point on the ground, some metres in front of the player.
        internal static Vector3? InFrontOf(ModPlayer player, float metres)
        {
            if (player?.Position is not Vector3 body) return null;
            Vector3 there = body + Quaternion.Euler(0f, player.Yaw ?? 0f, 0f) * Vector3.forward * metres;
            if (!ModWorldObjects.Ground(there + Vector3.up * 2f, 10f, out float ground)) return null;
            return new Vector3(there.x, ground, there.z);
        }

        internal static void PutCrate(ModPlayer player)
        {
            if (Crate != null || _world == null || _world.Ended) return;   // there is one already, or no island
            if (InFrontOf(player, 3f) is not Vector3 place) return;

            Crate = GameObject.CreatePrimitive(PrimitiveType.Cube);
            Crate.name = "HelloWobbly crate";
            Crate.transform.position = place + Vector3.up * 0.5f;   // a cube's position is its middle
            _world.Add(Crate);
        }
    }
}
```

In `Plugin.cs`, at the end of `Awake`, add:

```csharp
Things.Init(this);
```

Build the mod and copy it into your instance, as in [Put it in the game](getting-started.md#4-put-it-in-the-game). Load a world, stand on a road, press F6 and type `crate`. A light grey cube, one metre wide, stands in front of you, and you can't walk through it.

`InFrontOf` works out where the crate goes:

- `player.Position` is the middle of the player's body, and null when there's no body, for example before a respawn. Then the method gives up. [Places in the world](places.md#read-where-a-player-is) says more about it.
- `player.Yaw` is the direction the player faces, in degrees. `Quaternion.Euler(...) * Vector3.forward` turns that into an arrow one metre long, and `* metres` makes it longer.
- [`ModWorldObjects.Ground`](xref:ModdingToolkit.ModWorldObjects.Ground*) looks for the ground below a point: here from 2 metres above the player, and at most 10 metres down. It ignores loose things and players, so the crate doesn't land on somebody's head. It answers false when there's no ground, for example past the edge of a cliff.

`PutCrate` makes the object:

- [`CreatePrimitive`](https://docs.unity3d.com/2022.3/Documentation/ScriptReference/GameObject.CreatePrimitive.html) makes a cube, ball, cylinder or other basic shape that is drawn and solid. For your own picture on it, see [Your own pictures and sounds](pictures-and-sounds.md).
- [`ModScope`](xref:ModdingToolkit.ModScope) is a list of things to clean up. The mod starts one each time the island has loaded. When you go back to the main menu, everything you added to it is destroyed. To clean up earlier, call `_world.End()`.
- `Crate != null` keeps you from making a second one. Unity makes a destroyed object equal to null, so in the next world the command works again.

The name is worth setting. It shows up when you [list the objects around you](inspecting.md#list-objects-with-your-own-code), and says which mod an object came from.

**Who sees it?** Only the PC that ran this code has the crate, so in an online game your friends don't see it. For that, their PCs have to make one too. [Multiplayer in a C# mod](multiplayer.md) shows how.

## Use a model of the game

A cube is fine for a test. For something that fits in, borrow a model from the game. Each one can be loaded by its name:

| Kind | Some names in version 1.2 |
|---|---|
| Vehicles | `Vehicle_DeliveryTruck`, `Vehicle_Taxi`, `Vehicle_Bus`, `Vehicle_Tractor`, `Vehicle_HotAirBalloon_01`, `Vehicle_Sea_SpeedBoat` |
| Furniture | `Prop_Couch_01`, `Prop_Table_01`, `Prop_Lamp_01`, `Prop_Fridge_01`, `Prop_Chest_01`, `Prop_Big_Clock` |
| Things to carry | `PropShop_Donut`, `PropShop_TresureChest`, `PropShop_Rocket`, `PropShop_Prop_CampFire` |

Copy them as they are, spelling mistakes included. The names come from the game's own list. We loaded the delivery truck with the code below and haven't tried the others.

What you get is a **prefab**: a complete truck that the game makes its trucks from, with the scripts that drive it, send it to other PCs and save it. Those scripts expect the game to have made the truck, so a plain copy of the prefab doesn't work as one.

If you only want its looks, make empty objects and give them the truck's shapes and materials. A **material** says how a surface is drawn: its colour, its picture, how much it shines.

Add these two methods to `Things.cs`, below `PutCrate`:

```csharp
internal static IEnumerator PutTruck(ModPlayer player)
{
    if (_world == null || _world.Ended || InFrontOf(player, 8f) is not Vector3 place) yield break;
    string key = "Vehicle_DeliveryTruck";
#if NET6_0_OR_GREATER
    var load = Addressables.LoadAssetAsync<GameObject>((Il2CppSystem.Object)(Il2CppSystem.String)key);   // Game Pass
#else
    var load = Addressables.LoadAssetAsync<GameObject>(key);   // Steam
#endif
    while (!load.IsDone) yield return null;
    if (load.Status != AsyncOperationStatus.Succeeded) { Plugin.L.LogWarning("No model called " + key); yield break; }

    Truck = _world.Add(LookOf(load.Result));
    Truck.transform.position = place;
}

// A new object that looks like the prefab and does nothing.
private static GameObject LookOf(GameObject prefab)
{
    // A model has simpler versions of itself for far away. Leave those out, or they'd all show at once.
    var skip = new HashSet<int>();
    foreach (LODGroup group in prefab.GetComponentsInChildren<LODGroup>(true))
    {
        LOD[] lods = group.GetLODs();
        for (int i = 1; i < lods.Length; i++)
            foreach (Renderer r in lods[i].renderers) if (r != null) skip.Add(r.GetInstanceID());
        if (lods.Length > 0)
            foreach (Renderer r in lods[0].renderers) if (r != null) skip.Remove(r.GetInstanceID());
    }

    var copy = new GameObject("HelloWobbly copy of " + prefab.name);
    Transform root = prefab.transform;
    foreach (MeshRenderer from in prefab.GetComponentsInChildren<MeshRenderer>())
    {
        var mesh = from.GetComponent<MeshFilter>();
        if (mesh == null || !from.enabled || skip.Contains(from.GetInstanceID())) continue;
        var part = new GameObject(from.name);
        part.transform.SetParent(copy.transform, false);
        part.transform.localPosition = root.InverseTransformPoint(from.transform.position);
        part.transform.localRotation = Quaternion.Inverse(root.rotation) * from.transform.rotation;
        part.transform.localScale = from.transform.lossyScale;
        part.AddComponent<MeshFilter>().sharedMesh = mesh.sharedMesh;
        part.AddComponent<MeshRenderer>().sharedMaterials = from.sharedMaterials;
    }
    return copy;
}
```

They need four more lines at the top of the file:

```csharp
using System.Collections;
using System.Collections.Generic;
using UnityEngine.AddressableAssets;
using UnityEngine.ResourceManagement.AsyncOperations;
```

a field below `Crate`:

```csharp
internal static GameObject Truck;
```

and a command at the end of `Init`:

```csharp
ModConsole.Add(mod, "truck", "truck: shows a delivery truck that is only a model.", call => mod.StartCoroutine(PutTruck(call.Player)));
```

The project has to know the game's code and Unity's loader. In `HelloWobbly.csproj`, above `</Project>`, add this. If you already have a `GameReference` line, add the missing names to it:

```xml
<ItemGroup>
  <GameReference Include="Game;HawkNetworking;Unity.Addressables;Unity.ResourceManager" />
</ItemGroup>
```

`Plugin.L` writes to the log from any class. [Two things your project needs](inspecting.md#two-things-your-project-needs) shows how to add it.

Build, stand on a road and type `truck`. It appears eight metres in front of you.

<figure class="cwan-preview"><img src="previews/w02-truck-copy.jpg" alt="Two delivery trucks from behind. Both have a grey shutter, a blue frame and snow on the roof, and look the same." width="960" height="540" loading="lazy"><figcaption>Left: the copy, with the crate and the ball in front of it. Right: a truck that belongs to the game.</figcaption></figure>

How it works:

- **Loading takes a moment.** So `PutTruck` is a coroutine: a method that can stop at `yield return null` and go on in the next frame. The game keeps running in the meantime. You start it with `StartCoroutine`.
- **`#if NET6_0_OR_GREATER`** marks the line for Game Pass. There the name has to be turned into the game's own kind of text first.
- **The parts.** The truck in the picture has 14 parts. `LookOf` goes through them and makes an empty object for each one, at the same place and size, with the same shape (`sharedMesh`) and materials.
- **The first half of `LookOf`** is about distance. Most models have simpler versions of themselves for when they're far away, in a component called `LODGroup`. All of them together would show several trucks inside each other, so the method takes only the most detailed one.
- **What's missing.** The copy isn't solid, so you walk through it. If it should be solid, add a [`BoxCollider`](https://docs.unity3d.com/2022.3/Documentation/ScriptReference/BoxCollider.html) and set its size. Parts that bend, such as people and animals, are a different kind of renderer (`SkinnedMeshRenderer`), and this method leaves them out.

**Don't change a material you got from the game.** Every truck on the island uses the same one, so if you paint it, you paint them all. [Shaders and bundles](shaders.md) shows how to change the colour of one object with a `MaterialPropertyBlock`.

**A truck you can drive, or a button that works, is harder.** The game gives each object's network calls their numbers at the moment it makes the object. If you add one of its network scripts later, those calls don't work. Two of our mods deal with that in different ways:

- Helicopter Doors borrows only the looks of the game's red button and removes every script from its copy ([DoorButton.cs](https://github.com/Wobbly-CWAN/HelicopterDoors/blob/v1.0.0/HelicopterDoors/DoorButton.cs#L109-L125)). For the press it uses the toolkit's [`ModInteract`](xref:ModdingToolkit.ModInteract).
- Map Overlay places working objects of the game. First it removes what could change the player's save, because a copy could pay out money or count for the museum ([Harmless.cs](https://github.com/Wobbly-CWAN/MapOverlay/blob/v0.2.0/MapOverlay/Harmless.cs#L15-L23)).

## Drive away and come back

Now try what this page promised. Type `crate` and `truck`, drive at least 500 metres away, wait ten seconds and come back. Both are where you left them.

That works because of where Unity puts new objects. An object you make belongs to the island as a whole and not to one square, so no square takes it along. Our test moved the player 600 metres away and back. The square was unloaded in between, and the crate and the truck stayed.

Two things can still go wrong.

### You attached it to something

With `transform.SetParent`, your object becomes a part of another one and goes wherever that one goes. A flag attached to a road sign disappears with the sign. If the flag should stay, don't attach it: give it the same position.

### It falls

An object with a `Rigidbody` has weight: it falls, rolls and can be pushed. Unity keeps moving it when nobody is near. Once the square is unloaded, the road below it is gone, and the object falls through.

So hold it still while its square is away. Here is a ball that does so. Add a field, two methods and a command to `Things.cs`:

```csharp
internal static Rigidbody Ball;
```

```csharp
internal static void PutBall(ModPlayer player)
{
    if (Ball != null || _world == null || _world.Ended) return;
    if (InFrontOf(player, 3f) is not Vector3 place) return;
    GameObject ball = _world.Add(GameObject.CreatePrimitive(PrimitiveType.Sphere));
    ball.name = "HelloWobbly ball";
    ball.transform.position = place + Vector3.up;
    Ball = ball.AddComponent<Rigidbody>();
}

// Call this from FixedUpdate in Plugin.cs.
internal static void FixedTick()
{
    if (Ball == null || !Net.IsAuthority) return;
    bool loaded = ModWorld.AreaAt(Ball.position) != null;
    if (Ball.isKinematic == loaded) Ball.isKinematic = !loaded;
}
```

```csharp
ModConsole.Add(mod, "ball", "ball: drops a ball that rolls.", call => PutBall(call.Player));
```

And in the `Plugin` class:

```csharp
private void FixedUpdate() => Things.FixedTick();
```

Unity calls `FixedUpdate` each time it's about to move everything that has weight.

- [`ModWorld.AreaAt`](xref:ModdingToolkit.ModWorld.AreaAt*) gives the name of the square at a place, or null when it isn't loaded. With toolkit 0.9.0 or newer it's also null for a moment when everybody left and somebody comes straight back, because the game is still clearing the old square away. Ask again a little later.
- A `Rigidbody` with `isKinematic` on ignores gravity and stays where it is. The method changes it only when it has the wrong value.
- [`Net.IsAuthority`](xref:ModdingToolkit.Net.IsAuthority) is true when you play alone and on the host's PC. On the PC of a friend who joined, the game doesn't keep the list of loaded squares, so `AreaAt` is null on the whole island and the ball would never move. Objects with weight don't move by themselves there anyway.

In our test the ball was held while we were away. When we came back it lay at the same height as before, to the centimetre.

## Keep it until the next time you play

The crate isn't part of the game's save. After you quit or go back to the main menu, it's gone. Your mod has to remember the place and make the crate again:

1. **Save the place.** [Step 4 of the small mod](small-mod.md#step-4-save-the-spot-with-the-world) has a class for that, `SavedSpot`, which keeps a place with the world. Call its `Set` in `PutCrate`.
2. **Make it again.** In `Update`, look whether the island is loaded, `Crate` is null and a place is saved. If so, make the crate there. Don't use `InFrontOf` for it: the saved place may be far from the player, where no ground is loaded.

Look in `Update` and not only once in `ModWorld.Loaded`, because the world's settings can arrive a little later than the world. `SavedSpot` ran in the game as part of the small mod. We haven't tried it together with the crate.

## Keep one of the game's own things

You want to keep a box or a car of the game that the player left somewhere. The game's loose things have a component called `WorldDynamicObject`. It watches which square the thing is in, and deletes the thing 0.2 seconds after that square is gone.

There's a switch for that: `SetAllowedSceneChanged(false)`. The thing then belongs to the whole island, and the game holds it in place while its square is away.

The game uses the same switch itself. When a driver gets out of a car, it allows deleting again. So setting it once isn't enough. Lost and Found, our mod that keeps mission items you leave behind, looks again each time it checks an item:

```csharp
/// <summary>The game and other mods switch it back on behind us.</summary>
internal static void Reassert(Record record)
{
    if (record.World.IsAllowedSceneChange()) record.World.SetAllowedSceneChanged(false);
}
```

This is from [Keep.cs](https://github.com/Wobbly-CWAN/LostAndFound/blob/v0.1.1/LostAndFound/Keep.cs#L125-L129) in Lost and Found 0.1.1. `record.World` is the item's `WorldDynamicObject`. Three limits:

- It works on the host's PC only.
- A thing inside another object can't be kept this way, because it stays with that object ([Keep.cs](https://github.com/Wobbly-CWAN/LostAndFound/blob/v0.1.1/LostAndFound/Keep.cs#L99-L117)).
- Let go of things you no longer need, with `SetAllowedSceneChanged(true)`. Each one you keep is work for the game.

### A wall or a floor

The big areas stay loaded, but on the host's PC the game switches off the colliders of a building while its square isn't loaded. You see the wall, nothing bumps into it, and its `Collider.bounds` is empty.

Playable Area Expansion moves the walls around the island. It had to take them off the game's list, or they would have been solid only some of the time ([Border.cs](https://github.com/Wobbly-CWAN/PlayableAreaExpansion/blob/v1.2.0/PlayableAreaExpansion/Border.cs#L93-L110)).

## Find it again

Your mod kept a car in a variable. Later the variable is empty, or it holds a car that's switched off. There are three reasons.

**It was destroyed.** Its square went. Check `if (car != null)` each time before you use it.

**The game swapped it.** This happens to cars and props that belong to the island. The first time somebody grabs one, or it crosses into another square, the game puts a copy in its place, switches the old one off and destroys it five seconds later. Whatever you attached to the old one is missing on the copy.

`WorldDynamicObject` has an event for this, `onReplacement`, which gives you the new object. [Patching](patching.md#using-one-of-the-games-events) shows how to listen to one of the game's events. Helicopter Doors uses it to carry over whether a door was open or shut ([Sync.cs](https://github.com/Wobbly-CWAN/HelicopterDoors/blob/v1.0.0/HelicopterDoors/Sync.cs#L134-L144)).

**The square loaded again** and brought a new one. If your mod changes every red button on the island, it has to change the new ones too. Searching the world for them all the time [is slow](performance.md). Let them come to you: patch the method that runs when each one starts. Easy Buttons does that with `NetworkStart` ([Buttons.cs](https://github.com/Wobbly-CWAN/EasyButtons/blob/v1.2.0/EasyButtons/Buttons.cs#L112-L122)).

## Add a part to a vehicle

A box on the roof moves with the car if you attach it. But the box is solid, and Unity works out a vehicle's balance from its solid parts: where its centre of mass is, and how hard it is to turn. A box on top moves that centre up, so the car leans more in corners.

So read the three values first, add the part, and write them back:

```csharp
internal static GameObject AddRoofBox(PlayerVehicle vehicle)
{
    Rigidbody body = vehicle != null ? vehicle.GetComponentInChildren<Rigidbody>() : null;
    if (body == null || body.transform.Find("HelloWobbly roof box") != null) return null;

    Vector3 centre = body.centerOfMass;
    Vector3 inertia = body.inertiaTensor;
    Quaternion turn = body.inertiaTensorRotation;

    GameObject box = GameObject.CreatePrimitive(PrimitiveType.Cube);
    box.name = "HelloWobbly roof box";
    box.layer = LayerMask.NameToLayer("Vehicle");
    box.transform.SetParent(body.transform, false);
    box.transform.localPosition = new Vector3(0f, 2.5f, 0f);
    box.transform.localScale = new Vector3(1f, 0.4f, 1f);

    body.centerOfMass = centre;
    body.inertiaTensor = inertia;
    body.inertiaTensorRotation = turn;
    return box;
}
```

To try it, add a method that finds the nearest vehicle, and a command:

```csharp
internal static PlayerVehicle NearestVehicle(ModPlayer player)
{
    if (player?.Position is not Vector3 here) return null;
    PlayerVehicle best = null;
    foreach (PlayerVehicle one in Object.FindObjectsOfType<PlayerVehicle>())
        if (best == null || (one.transform.position - here).sqrMagnitude < (best.transform.position - here).sqrMagnitude) best = one;
    return best;
}
```

```csharp
ModConsole.Add(mod, "roofbox", "roofbox: puts a box on the nearest vehicle.", call => AddRoofBox(NearestVehicle(call.Player)));
```

<figure class="cwan-preview"><img src="previews/w03-roof-box.jpg" alt="A small green toy car by a fence. A grey box floats in the air above it, without touching it." width="960" height="540" loading="lazy"><figcaption>The box on a toy car. 2.5 metres is far too high for it.</figcaption></figure>

- `PlayerVehicle` is the game's class for anything you can drive. `FindObjectsOfType` searches everything that's loaded, which is fine for a command and too slow for every frame.
- The layer decides what the box bumps into. On `Vehicle` it counts as part of the car.
- The check with `Find` makes sure that a car never gets two boxes.
- **The height is a number you have to choose.** `2.5f` is 2.5 metres above the vehicle's own zero point. On a toy car that's in the air, as the picture shows. `localScale` is the size: 1 metre wide, 0.4 high and 1 long.

In our test the centre of mass was the same with and without the box. We haven't compared how the car drives.

Write the values back each time you move the part, or switch its collider on or off. Helicopter Doors does so whenever its door moves ([HeliDoor.cs](https://github.com/Wobbly-CWAN/HelicopterDoors/blob/v1.0.0/HelicopterDoors/HeliDoor.cs#L390-L404)). If the part is only there to be seen, remove its collider before you attach it.

## Put a player into a vehicle

With toolkit 0.8.0 or newer, [`EnterVehicle`](xref:ModdingToolkit.ModPlayer.EnterVehicle*) seats a player. This command uses `NearestVehicle` from above:

```csharp
ModConsole.Add(mod, "ride", "ride: puts you into the nearest vehicle.", call =>
{
    PlayerVehicle vehicle = NearestVehicle(call.Player);
    if (vehicle == null) { call.Error("No vehicle is loaded near you"); return; }
    call.Player.EnterVehicle(mod, vehicle.gameObject, ModVehicleSeat.Any, result =>
    {
        if (result.Status != ModMoveStatus.Done) Plugin.L.LogWarning("ride: " + result.Reason);
    });
});
```

- **Who can be seated:** the same people [`Teleport` can move](places.md#move-a-player). The host can seat anybody, vanilla players (who play without mods) too. A friend who joined can't seat anyone.
- **The seat:** `Driver`, `Passenger`, or `Any`, which is the driver's seat when it's free. The first one in always becomes the driver. To fill a car, seat the driver, wait for `Done`, then seat the passengers.
- **Go on with `result.Vehicle`.** When somebody gets in, the game may [put a copy in the car's place](#find-it-again), and then your variable holds the old one.
- [`ModMoveStatus`](xref:ModdingToolkit.ModMoveStatus) lists the answers, such as `SeatTaken`, or `SeatRefused` for a locked vehicle.

`EnterVehicle` passed the toolkit's own test in the game, on every version from 0.9 on. We've built the command above and haven't run it yet.

## Swap one vehicle for another

A race where the car turns into a boat, or a power-up that gives a faster car: [`ModVehicles.MovePlayers`](xref:ModdingToolkit.ModVehicles.MovePlayers*) moves everybody from one vehicle into another, in seat order, so the driver keeps driving. It needs toolkit 0.8.0 or newer on the host's PC, and nothing on the others.

```csharp
// The host's PC. Both are vehicles your mod made; the new one has stood there for half a second or more.
internal static void Swap(Plugin mod, GameObject oldCar, GameObject newCar, float speed)
{
    ModVehicles.MovePlayers(mod, oldCar, newCar, speed, result =>
    {
        if (result.Status != ModMoveStatus.Done) { Plugin.L.LogWarning("swap: " + result.Reason); return; }
        foreach (ModPlayer player in result.LeftOut) ModNotify.Banner(mod, player, "There was no seat left for you.");
        Plugin.L.LogInfo($"{result.Moved.Count} players now sit in {result.Vehicle.name}");
    });
}
```

- **Speed** is in metres a second, the way the new vehicle's nose points. It's a push at the start, and after that the driver drives. Leave `speed` out if the new vehicle should start from a standstill.
- **Make the new vehicle first,** at least half a second before, with a free way ahead and nobody in the way. The toolkit's own test [spawns one like this](https://github.com/Wobbly-CWAN/ModdingToolkit/blob/v0.8.0/tests/ToolkitSelfTest/SelfTest080p.cs#L451-L460).
- **The old vehicle** is empty, switched off and hidden afterwards, and it's still yours. Delete it after a second or more. Sooner, and a camera that's still on it freezes.
- **Too few seats?** Those without one get out, and `LeftOut` names them. If the swap is refused, everybody still sits in the old vehicle.
- **Planes** need height and speed: start at least 150 metres above the highest ground ahead. 50 is their top speed, and under 20 they fall.

What we know so far, from the toolkit's own test: it works with one friend who joined, with mods or vanilla. The method above is built and not yet run. A car loses about 2.5 metres a second right after the swap. Somebody who has a menu open during a swap may have to open and close a menu once after getting out before they can walk. We haven't tried it with several friends who joined, with Crossplay or friends on PC Game Pass, with passengers in planes, helicopters or balloons, or with a car on its roof.

## When it doesn't work

| What you see | Likely cause |
|---|---|
| Nothing appears after `crate` | There's one already, or there's no ground three metres in front of you. Turn round and try again |
| It's gone when you come back | It's a loose thing of the game, or it's attached to something in the square. See [Drive away and come back](#drive-away-and-come-back) |
| It hangs in the air and won't move | Its square isn't loaded, or it's past the last square |
| It fell through the ground | It has a `Rigidbody` and its square unloaded. [Hold it still](#it-falls) |
| There are two | Your code ran again for the next world or the next square. Check whether you already have one before you make one |
| Your part is missing from one car | The game [swapped the car](#find-it-again). Listen to `onReplacement` |
| All cars changed colour | You changed a material that they share |
| `Collider.bounds` is empty | The collider is switched off, because nobody is near |
| `No model called ...` in the log | The name is wrong, or this game version doesn't have it |
| You see it and your friend doesn't | Each PC makes its own objects. See [Multiplayer in a C# mod](multiplayer.md) |

To see what an object is attached to and which components it has, use the `near` command from [Find and inspect](inspecting.md#list-objects-with-your-own-code).

## Where to go next

- [Places in the world](places.md): find the numbers of a place, and move a player there.
- [Your own pictures and sounds](pictures-and-sounds.md): put a picture on your crate.
- [Performance](performance.md): when your mod has many objects, or the game got slower.
