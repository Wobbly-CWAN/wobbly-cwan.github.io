---
title: Places in the world
---

# Places in the world

With three numbers your C# mod can name any spot on a map, check how far a player is from it and move them there. This page starts from the mod you made in [Make your first mod](getting-started.md).

## The island

[!INCLUDE [](includes/places-island.md)]

## Space has its own zero

[!INCLUDE [](includes/places-space.md)]

## Find a place's numbers

Stand at the place and type `pos` in the console (F6). Or press F3: the debug screen shows your position, and F3 held with C copies it. You get a line like this:

```
tp 300.0 32.0 -11.0
```

The three numbers are `x`, `y` and `z`. In your code they make a `Vector3`:

```csharp
var spot = new Vector3(300f, 32f, -11f);
```

These numbers are where your body is. `Teleport` takes the feet, so a player you move to them starts a little higher than you stood.

## Read where a player is

The code from here on goes inside a method of your `Plugin` class. [`Net.LocalPlayers`](xref:ModdingToolkit.Net.LocalPlayers) lists the players on this PC.

```csharp
if (Net.LocalPlayers.Count == 0) return;
var player = Net.LocalPlayers[0];

Vector3? here = player.Position;
if (here.HasValue)
    Log.LogInfo($"x {here.Value.x:F0}, y {here.Value.y:F0}, z {here.Value.z:F0}");
```

[`Position`](xref:ModdingToolkit.ModPlayer.Position) is the player's body, also when they sit in a vehicle. It's `null` when there's no body, for example while they wait to respawn or play an arcade game. In an online game you can read it for every player. Another PC's player is slightly behind.

## Move a player

<figure class="dia">
<svg viewBox="66 225 324 130" role="img" aria-label="A player standing on the ground. player.Position is a point in the body. Teleport takes the point at the feet.">
<path class="l" d="M72 345H384"/>
<rect class="p" x="85" y="312" width="14" height="33"/><rect class="p" x="111" y="312" width="14" height="33"/>
<rect class="p" x="75" y="235" width="60" height="90" rx="30"/>
<circle class="e" cx="95" cy="262" r="4"/><circle class="e" cx="115" cy="262" r="4"/>
<path class="l" d="M135 275.6L168 262M105 345L111 342.8M125 337.7L168 322"/>
<path class="n" d="M105 288L135 275.6M111 342.8L125 337.7"/>
<circle class="e" cx="105" cy="288" r="5"/><circle class="a" cx="105" cy="345" r="5"/>
<text x="174" y="252">Body</text><text class="m" style="font-size:13px" x="174" y="269">player.Position</text>
<text x="174" y="312">Feet</text><text class="m" style="font-size:13px" x="174" y="329">player.Teleport(this, spot)</text>
</svg>
<figcaption><code>Position</code> is the body and <code>Teleport</code> takes the feet.</figcaption>
</figure>

[`Teleport`](xref:ModdingToolkit.ModPlayer.Teleport*) puts the player's feet at the place:

```csharp
player.Teleport(this, spot, done: result =>
{
    if (result.Status != ModMoveStatus.Done)
        Log.LogWarning(result.Reason);
});
```

The call returns nothing. The answer comes to `done`, once: right away when the move is refused, otherwise within about 25 seconds. [`ModMoveStatus`](xref:ModdingToolkit.ModMoveStatus) lists what it can say.

**Someone who is lying down stays down.** With toolkit 0.8.0 or newer, a fourth value, `landOnFeet`, stands them up at the new place. Put it in when you start a round or bring somebody back:

```csharp
player.Teleport(this, spot, null, landOnFeet: true, done: result =>
{
    if (result.Status != ModMoveStatus.Done)
        Log.LogWarning(result.Reason);
});
```

`null` keeps the way they face. If something holds them down, such as another mod, they're moved all the same and the status is `StillLying`.

| Who runs your mod | Who it can move |
|---|---|
| The host of an online game | Any player. Their PC doesn't need the mod |
| Someone who plays offline | The players on that PC |
| Someone who joined an online game | Nobody. The answer is `NotAuthority` |

`Teleport` doesn't ask who is allowed to use it, doesn't tell the player and doesn't switch achievements off. Your mod decides about all of that.

## Distance on the ground

Set `y` to 0 to leave the height out, then take the length. Check the height separately, so a spot upstairs doesn't count as reached from downstairs.

```csharp
Vector3 to = spot - here.Value;
float height = to.y;
to.y = 0f;
bool near = to.magnitude < 3f && Mathf.Abs(height) < 3f;
```

[Build a whole small mod](small-mod.md#step-2-a-line-with-the-distance) shows the distance on screen.

## Which map you're on

A place you wrote down on the island is wrong in Space, and the other way round. [`ModWorld.Kind`](xref:ModdingToolkit.ModWorld.Kind) says which map is loaded, so check it before you use a place:

```csharp
if (ModWorld.Kind == WorldKind.Island)
    player.Teleport(this, spot);
```

The island, with its interiors and missions, is `WorldKind.Island`, and Space is `WorldKind.Space`. The game's empty lawn is `WorldKind.Empty`, with toolkit 0.9.0 or newer: [Play in the empty world](game-modes.md#play-in-the-empty-world). It's `WorldKind.None` while a world loads. When your mod saves a place, save the map with it.

To put something at a place, read [Things in the world](world-objects.md). To put a player into a vehicle, see [Put a player into a vehicle](world-objects.md#put-a-player-into-a-vehicle).
