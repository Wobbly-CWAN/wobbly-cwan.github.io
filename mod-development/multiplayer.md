---
title: Multiplayer in a C# mod
---

# Multiplayer in a C# mod

Your mod works when you play alone. Then a friend joins, and they don't see what you see, or their key does nothing. This page explains why, and what your mod needs so that it works for everybody.

It assumes you have the project from [Make your first mod](getting-started.md).

- [How multiplayer works](#how-multiplayer-works)
- [Which kind of mod do you want?](#which-kind-of-mod-do-you-want)
- [A mod that only the host installs](#a-mod-that-only-the-host-installs)
- [A mod that everybody installs](#a-mod-that-everybody-installs)
- [What a multiplayer mod needs](#what-a-multiplayer-mod-needs)
- [Test it](#test-it)
- [Works for me, not for my friend](#works-for-me-not-for-my-friend)

## How multiplayer works

One player starts the game and the others join it. The one who started it is the **host**. The others are **guests**. **Vanilla players** play without mods, and they can join a host who has some. There's no separate server: the host's PC does that work while the host plays.

The world runs on the host's PC: cars, physics, jobs and weather. A guest's PC sends which keys its player presses, and shows what the host's PC sends back.

<figure class="dia">
<svg viewBox="0 0 360 338" role="img" aria-label="The host's PC, also called the server side, runs the world and your mod. Two guests' PCs, the client side, send what their players press and get back what happened. One guest has your mod, and it runs there too. The other plays without it.">
<rect class="hi" x="10" y="10" width="340" height="106" rx="10"/>
<text x="24" y="36">The host's PC (server side)</text><text class="s" x="24" y="60">Runs the world: cars, physics, jobs, weather</text><text class="s" x="24" y="80">Runs your mod, if the host installed it</text><text class="s" x="24" y="100">Decides what happens</text>
<path class="l" d="M42 206V132"/><path class="a" d="M42 118l-7 12h14z"/><text class="s" x="58" y="158">what players</text><text class="s" x="58" y="176">press</text>
<path class="l" d="M208 118V192"/><path class="a" d="M208 206l-7-12h14z"/><text class="s" x="224" y="158">what happened</text><text class="s" x="224" y="176">in the world</text>
<rect class="b" x="10" y="208" width="165" height="120" rx="10"/>
<text x="22" y="234">A guest's PC</text><text x="22" y="253">(client side)</text><text class="s" x="22" y="278">Shows the world</text><text class="s" x="22" y="298">Runs your mod too,</text><text class="s" x="22" y="316">if it's installed</text>
<rect class="b" x="185" y="208" width="165" height="120" rx="10"/>
<text x="197" y="234">Another guest</text><text x="197" y="253">(client side)</text><text class="s" x="197" y="278">Shows the world</text><text class="s" x="197" y="298">Has no mods, and</text><text class="s" x="197" y="316">can still play</text>
</svg>
<figcaption>Every PC that has your mod runs all of its code. What that code can change depends on whose PC it is.</figcaption>
</figure>

If you've made mods for other games, you may know the words **server side** and **client side**. Here, server side means the host's PC, and client side means a guest's PC.

So the same line of code does different things on different PCs. If your mod pushes a car on the host's PC, the car moves for everybody. If it does so on a guest's PC, nothing happens to the real car, because that one is on the host's PC.

[`Net.IsAuthority`](xref:ModdingToolkit.Net.IsAuthority) tells your code where it is. It's true on the PC that runs the world: the host's PC, and yours when you play alone. On a guest's PC it's false.

## Which kind of mod do you want?

| Your mod changes | Who installs it | Kind |
|---|---|---|
| Only your own screen or sound: a clock, a map | Whoever wants it | `Local` |
| The world, with things the vanilla game can show: cars, weather, where players are | The host | `Host` |
| Things the vanilla game doesn't have: a new object, a new key | Every player | `Everyone` |

**All three kinds work online.** `Local` doesn't mean "not for online play".

- **`Local`**: you can use it in online games too, and your friends don't need it. They don't notice it, because it only changes your own game. It can read a lot, such as where players are, and it can't change the world in somebody else's game. Read [Build a whole small mod](small-mod.md).
- **`Host`**: the host needs it, the friends who join don't. It can move players, change the weather and set rules for everybody. It can't show guests anything that their own game doesn't have. Read [A mod that only the host installs](#a-mod-that-only-the-host-installs).
- **`Everyone`**: every player needs it. It can do all of this. It's also the most work, because the copies of your mod have to send each other messages. Read [A mod that everybody installs](#a-mod-that-everybody-installs).

Can't decide between the last two? Think of a vanilla player who joins. If their game can already show everything your mod does, make a `Host` mod. If not, make an `Everyone` mod.

You write the kind above your plugin class, and once more in your `.netkan` file, the one the catalog reads:

```csharp
[ModNetwork(NetworkSide.Host)]
```

```yaml
x_cwan_network: host
```

The two are labels, so keep them the same. They tell players what to install and switch nothing on or off. What your mod really does is up to its code.

## A mod that only the host installs

Here's a complete one. The host presses J. Everybody gets a message, and three seconds later all players stand in a circle around the host. Guests need no mods for it.

[Start a new mod](small-mod.md#start-a-new-mod) with the name `Gather`, and replace everything in `Plugin.cs` with this:

```csharp
using System.Collections;
using BepInEx;
using ModdingToolkit;
using UnityEngine;

namespace Gather
{
    [BepInPlugin(MyPluginInfo.PLUGIN_GUID, MyPluginInfo.PLUGIN_NAME, MyPluginInfo.PLUGIN_VERSION)]
    [BepInDependency(ModdingToolkitPlugin.PluginGuid, MyPluginInfo.TOOLKIT_MIN)]
    [TestedGameVersions("1.2.0.0")]
    [ModNetwork(NetworkSide.Host)]
    public class Plugin : ToolkitMod
    {
        private bool _busy;

        // Every PC with the mod runs this, but only the host's PC gets past the second line.
        private void Update()
        {
            if (!Input.GetKeyDown(KeyCode.J) || ModNotify.IsTyping || _busy) return;
            if (!Net.IsAuthority || !ModWorld.IsFreeRoam || Net.LocalPlayers.Count == 0) return;
            StartCoroutine(CallEverybody(Net.LocalPlayers[0]));
        }

        // The host's PC only.
        private IEnumerator CallEverybody(ModPlayer host)
        {
            _busy = true;
            ModNotify.BannerToAll(this, $"{host.Name} calls everybody together!");
            yield return new WaitForSeconds(3f);

            if (host.Position is Vector3 middle)
            {
                int spot = 0;
                foreach (ModPlayer player in Net.Players)
                {
                    if (player.Equals(host)) continue;
                    // Eight spots in a circle, 2 metres around the host.
                    Vector3 place = middle + Quaternion.Euler(0f, 45f * spot++, 0f) * Vector3.forward * 2f;
                    if (!ModWorldObjects.Ground(place + Vector3.up, 5f, out float ground)) continue;
                    place.y = ground;
                    player.Teleport(this, place, null, Arrived);
                }
            }
            _busy = false;
        }

        // The host's PC only: runs once for each player, when the move is over.
        private void Arrived(ModMoveResult result)
        {
            Log.LogInfo($"{result.Player.Name}: {result}");
            if (result.Status == ModMoveStatus.Done) result.Player.ShakeCamera(0.5f, 0.1f);
        }
    }
}
```

What it does, from top to bottom:

- **`[TestedGameVersions]`** names the game version the mod was tried on. [Change it to the ones you've tried](game-versions.md#which-versions-should-your-mod-support).
- **`Update`** runs once per frame on every PC that has the mod. If a guest has it too and presses J, `Net.IsAuthority` is false there and nothing happens. [`IsFreeRoam`](xref:ModdingToolkit.ModWorld.IsFreeRoam) is true on the island and in Space, and [`IsTyping`](xref:ModdingToolkit.ModNotify.IsTyping) while somebody writes in the console.
- **`CallEverybody`** can wait in the middle, because it's a [coroutine](https://docs.unity3d.com/2022.3/Documentation/Manual/Coroutines.html): `yield return` stops it for three seconds while the game goes on.
- **[`BannerToAll`](xref:ModdingToolkit.ModNotify.BannerToAll*)** shows the game's own message at the top left, on every PC.
- **[`Net.Players`](xref:ModdingToolkit.Net.Players)** lists everybody in the game, vanilla players too. The host is skipped, and each of the others gets a place in the circle. [`Ground`](xref:ModdingToolkit.ModWorldObjects.Ground*) finds the height of the ground there.
- **[`Teleport`](xref:ModdingToolkit.ModPlayer.Teleport*)** moves a player. It takes a moment, because the place may have to load first. When it's over, it calls `Arrived` with the result. A player who is lying stays lying; [`landOnFeet`](places.md#move-a-player) stands them up.
- **`Arrived`** writes the result to the log. If the move worked, [`ShakeCamera`](xref:ModdingToolkit.ModPlayer.ShakeCamera*) shakes that player's view.

Change `x_cwan_network` in `Gather.netkan` to `host`. To try it with one PC, start split screen: player 2 comes to player 1.

<a id="what-players-without-mods-get"></a>

### What vanilla players get

A vanilla player gets everything the game itself sends. We've seen messages to everybody, moves, respawns, a shaking camera, the game's objects, the time and the weather arrive on a joined PC without ModdingToolkit and without our mods. That PC did have a mod loader and a small test program; a game without any mod loader hasn't been tried yet.

| They get it | How |
|---|---|
| A message on their screen | [`BannerToAll`](xref:ModdingToolkit.ModNotify.BannerToAll*), or [`Banner`](xref:ModdingToolkit.ModNotify.Banner*) for one player |
| Being moved, or starting again at a respawn point | [`Teleport`](xref:ModdingToolkit.ModPlayer.Teleport*) and [`Respawn`](xref:ModdingToolkit.ModPlayer.Respawn*) |
| Sitting in a vehicle, or changing to another one | [`EnterVehicle`](world-objects.md#put-a-player-into-a-vehicle) and [`MovePlayers`](world-objects.md#swap-one-vehicle-for-another), with toolkit 0.8.0 or newer on the host's PC |
| A shaking camera | [`ShakeCamera`](xref:ModdingToolkit.ModPlayer.ShakeCamera*) |
| The game's own vehicles and networked objects, such as fences and props, the time of day, the weather | The toolkit can [spawn an object](xref:ModdingToolkit.ModWorldObjects.Spawn*). For time and weather you call the game's own classes, as [Host Tools does](https://github.com/Wobbly-CWAN/HostTools/blob/v0.3.0/HostTools/Mono/GameAccess.Mono.cs#L195-L201) |
| The result of a rule, for example that a car can't be wrecked | A [patch](patching.md) on the host's PC |

| They don't get it | Why |
|---|---|
| Text with [`ModNotify.Show`](xref:ModdingToolkit.ModNotify.Show*), questions, windows, map icons, the [clock on the screen](game-modes.md#players-who-cant-see-it) | ModdingToolkit draws them, and their PC doesn't have it |
| Your own pictures, sounds and models | The files aren't on their PC |
| Objects your code builds, such as a cube | Each PC only shows the objects it knows. Theirs doesn't know about yours, but their character can still bump into it, because the host's PC moves the characters |
| Parts of the game that your code copies on the host's PC, such as a wall of a house | The game only sends networked objects to other PCs. Being part of the game isn't enough |
| New keys and console commands | Nothing on their PC listens for them |
| Paying for something with their money | Their own PC keeps it. See [Let players pay](#let-players-pay) |

They can still take part. The host's PC knows where each player is, whether they sit in something and whether they're dead: [`Position`](xref:ModdingToolkit.ModPlayer.Position), [`IsSeated`](xref:ModdingToolkit.ModPlayer.IsSeated), [`IsDead`](xref:ModdingToolkit.ModPlayer.IsDead). So a guest can join your race by standing at the start.

Two `Host` mods to look at:

- [Host Tools](https://github.com/Wobbly-CWAN/HostTools) gives the host bigger games, kicks, announcements, and locks for time and weather.
- [Multiple Houses](https://github.com/Wobbly-CWAN/MultipleHouses) has a limit for houses that the host sets for all. A guest who wants more than one house needs the mod as well. A `Host` mod can have such extras, as long as the game works for guests without it.

### Let players pay

A player's money is kept on their own PC, and the host's PC only has a copy that can be behind. So a shop that looks at `player.Money` and then takes the price can be wrong. [`TakeMoney`](xref:ModdingToolkit.ModPlayer.TakeMoney*) asks the player's PC, and takes the whole amount or nothing:

```csharp
// The host's PC.
private void SellTicket(ModPlayer player)
{
    if (!player.CanTakeMoney)
    {
        ModNotify.Banner(this, player, "Tickets need ModdingToolkit 0.8.0 or newer on your PC.");
        return;
    }
    player.TakeMoney(this, 50, result =>
    {
        if (result.Status == ModMoneyStatus.Done) ModNotify.Banner(this, player, "Here's your ticket!");
        else if (result.Status == ModMoneyStatus.NotEnough) ModNotify.Banner(this, player, "A ticket costs 50.");
        else Log.LogWarning($"{player.Name} got no ticket: {result.Reason}");
    });
}
```

- **The player's PC needs toolkit 0.8.0 or newer,** and so does the host's. From a friend with an older one, or a vanilla player, nothing can be taken. [`CanTakeMoney`](xref:ModdingToolkit.ModPlayer.CanTakeMoney) tells you before you offer something. Right after a friend joins, it can be false for a moment.
- **Only `Done` means paid.** Give nothing for any other answer.
- **Nobody is asked first.** The player sees a line that says who took how much, so name the price before they buy.
- **The money is gone.** It doesn't go to the host or to another player.
- **If the connection drops in between,** `Outcome` is `TimedOut` or `TargetLeft`, and your mod can't know whether the money was taken.

## A mod that everybody installs

The example is a lamp that any player can switch on and off. The vanilla game doesn't have it, so every PC needs the mod to show it. And the host's PC has to decide whether it's on, or two players could see two different lamps.

That takes two messages: one from the guest to the host, and one from the host to everybody.

<figure class="dia">
<svg viewBox="0 0 360 372" role="img" aria-label="A guest presses the key. Ask sends a message, Press, to the host's PC. There, OnPress checks it and switches the lamp. Tell sends a message, State, to all guests. On each guest's PC, OnState shows the lamp lit.">
<rect class="b" x="10" y="10" width="340" height="66" rx="10"/>
<text x="24" y="36">A guest's PC</text><text class="s" x="24" y="60">The player presses the key: <tspan class="m">Ask</tspan></text>
<path class="l" d="M180 76V110"/><path class="a" d="M180 122l-7-12h14z"/><text class="s" x="196" y="104">1. Press: "I pressed it"</text>
<rect class="hi" x="10" y="124" width="340" height="88" rx="10"/>
<text x="24" y="150">The host's PC</text><text class="s" x="24" y="174">Is this allowed? Then switch it: <tspan class="m">OnPress</tspan></text><text class="s" x="24" y="196">Let everybody know: <tspan class="m">Tell</tspan></text>
<path class="l" d="M92 212V258M268 212V258"/><path class="a" d="M92 270l-7-12h14zM268 270l-7-12h14z"/><text class="s" x="106" y="242">2. State: "it's on now"</text>
<rect class="b" x="10" y="272" width="165" height="90" rx="10"/>
<text x="22" y="298">The same guest</text><text class="s" x="22" y="322">The lamp lights up:</text><text class="m" x="22" y="344">OnState</text>
<rect class="b" x="185" y="272" width="165" height="90" rx="10"/>
<text x="197" y="298">Every other guest</text><text class="s" x="197" y="322">The lamp lights up:</text><text class="m" x="197" y="344">OnState</text>
</svg>
<figcaption>The guest's PC doesn't switch the lamp when the key is pressed. It waits for the host's answer, so all screens show the same.</figcaption>
</figure>

Messages travel over a **channel** that belongs to your mod. Each kind of message has a number that you choose, here 1 for `Press` and 2 for `State`.

Save this as `Lamp.cs` in the project from [Make your first mod](getting-started.md). The comment above each part says which PC runs it.

```csharp
using System.IO;
using ModdingToolkit;
using UnityEngine;

namespace HelloWobbly
{
    internal static class Lamp
    {
        private const byte Press = 1, State = 2;   // our two kinds of message

        private static Plugin _mod;
        private static ModChannel _channel;
        private static GameObject _lamp;           // the lamp in this PC's world

        // What this PC knows about the lamp. The host decides it, a guest is told.
        internal static bool Exists, On;
        internal static Vector3 Place;
        private static uint _number;               // goes up with each State message

        // Every PC, once, when the mod starts.
        internal static void Init(Plugin mod)
        {
            _mod = mod;
            _channel = Net.Channel(mod);
            _channel.On(Press, OnPress);
            _channel.On(State, OnState);
            _channel.PeerJoined += peer => { if (Net.IsAuthority) _channel.To(peer, State, WriteState); };
            Net.SessionChanged += () => { Exists = On = false; _number = 0; };
            ModWorld.Loaded += kind =>
            {
                if (Net.IsAuthority) { Exists = On = false; Tell(); }   // a new world starts without a lamp
                else Show();
            };
            ModConsole.Add(mod, "lamp", "lamp: puts a lamp in front of you (host only).", call => Put(call.Player));
        }

        // The host's PC.
        internal static void Put(ModPlayer player)
        {
            if (!Net.IsAuthority || player?.Position is not Vector3 body) return;
            Place = body + Quaternion.Euler(0f, player.Yaw ?? 0f, 0f) * Vector3.forward * 2f;
            Exists = true;
            Tell();
        }

        // The PC of the player who pressed the key.
        internal static ModSendResult Ask(ModPlayer player) =>
            _channel.ToHost(Press, w => w.Write(player.NetworkId));

        // The host's PC.
        private static void OnPress(ModMessage message)
        {
            if (!Net.IsAuthority || !Exists) return;
            ModPlayer player = message.ReadOwnPlayer();
            if (player?.Position is not Vector3 here || Vector3.Distance(here, Place) > 4f) return;
            On = !On;
            Tell();
        }

        // The host's PC.
        private static void Tell()
        {
            Show();
            _channel.ToClients(State, WriteState);
        }

        // The host's PC.
        private static void WriteState(BinaryWriter w)
        {
            w.Write(++_number);
            w.Write(Exists);
            w.Write(On);
            w.Write(Place.x); w.Write(Place.y); w.Write(Place.z);
        }

        // A guest's PC.
        private static void OnState(ModMessage message)
        {
            if (!message.IsFromHost) return;
            uint number = message.Reader.ReadUInt32();
            if (number < _number) return;   // an older message that arrived late
            _number = number;
            Exists = message.Reader.ReadBoolean();
            On = message.Reader.ReadBoolean();
            Place = new Vector3(message.Reader.ReadSingle(), message.Reader.ReadSingle(), message.Reader.ReadSingle());
            Show();
        }

        // Every PC: makes the lamp in this world look like what this PC knows.
        private static void Show()
        {
            if (!ModWorld.IsFreeRoam) return;   // still loading: ModWorld.Loaded calls this again
            if (!Exists) { if (_lamp != null) Object.Destroy(_lamp); return; }
            if (_lamp == null)
            {
                _lamp = GameObject.CreatePrimitive(PrimitiveType.Sphere);
                _lamp.name = "HelloWobbly lamp";
                _lamp.AddComponent<Light>().range = 8f;
                ModInteract.Add(_mod, "lamp", _lamp, player => Ask(player), new ModInteractOptions { Prompt = _ => "Lamp" });
            }
            _lamp.transform.position = Place;
            _lamp.GetComponent<Light>().enabled = On;
        }
    }
}
```

In `Plugin.cs`, add `Lamp.Init(this);` at the end of `Awake` and change the kind to `[ModNetwork(NetworkSide.Everyone)]`. In the `.netkan`, change `x_cwan_network` to `everyone`.

**Try it.** Load a world, type `lamp` in the console (F6), walk up to the lamp and press the interact key.

### The message there and back

1. **The PC where the key was pressed:** [`ModInteract`](xref:ModdingToolkit.ModInteract) calls `Ask`. [`ToHost`](xref:ModdingToolkit.ModChannel.ToHost*) sends a `Press` message with the player's `NetworkId`. That number is the same on every PC, so it's how you name a player in a message.
2. **The host's PC:** `OnPress` checks the message, changes `On` and calls `Tell`. That updates the host's own lamp and sends `State` to all guests with [`ToClients`](xref:ModdingToolkit.ModChannel.ToClients*).
3. **Each guest's PC:** `OnState` remembers what the host said, and `Show` makes the lamp look like that.

If the host presses the key, `ToHost` sends nothing and runs `OnPress` on the same PC. The same happens when you play alone. So you write the code once for all three: alone, host and guest.

Read a message in the same order and with the same types as you wrote it. `w.Write(true)` belongs to `ReadBoolean()`, a `float` to `ReadSingle()`, a `uint` to `ReadUInt32()`.

`State` starts with a number that goes up each time. Messages can arrive in a different order than they were sent, and with the number a guest can tell that a message is old and skip it.

### Check what arrives

A message can come from an old version of your mod, or from somebody who changed the mod to cheat. So the host's PC checks each one. In `OnPress`:

- **Is this PC the host?** If not, stop.
- **Whose press is it?** [`ReadOwnPlayer`](xref:ModdingToolkit.ModMessage.ReadOwnPlayer*) gives the player only if they play on the PC that sent the message. Otherwise it gives `null`. That way a guest can't press for somebody else.
- **Are they near enough?** The host's PC looks up where the player is. It doesn't ask the guest.

The message also says "I pressed it" and not "the lamp is on now". If two players press at the same moment, the host's PC handles one after the other.

A guest's PC only listens to the host: `if (!message.IsFromHost) return;`.

### When somebody joins later

A friend who joins while the lamp is on missed the `State` message. This line, from `Init`, sends it to them:

```csharp
// The host's PC, each time a PC with your mod has joined
_channel.PeerJoined += peer => { if (Net.IsAuthority) _channel.To(peer, State, WriteState); };
```

[`PeerJoined`](xref:ModdingToolkit.ModChannel.PeerJoined) runs when another PC with your mod is ready for messages. Send everything it has to know. That's why `State` holds all there is to say about the lamp, and not only what changed.

The message can arrive while your friend's PC is still loading the world. A lamp made at that moment would be lost. So `OnState` stores what the host said, and `Show` runs again when [`ModWorld.Loaded`](xref:ModdingToolkit.ModWorld.Loaded) says that the world is there. If your message is about something in the game, such as one helicopter, that may not be there yet either. Helicopter Doors [keeps such messages in a list](https://github.com/Wobbly-CWAN/HelicopterDoors/blob/v1.0.0/HelicopterDoors/Sync.cs#L116-L125) until the helicopter appears.

### Two players at one PC

In split screen, one PC has several players. `Net.LocalPlayers[0]` is always the first of them, so don't use it for a key that everybody has, or player 2's presses count as player 1's. Use the player you're given, as the lamp does: `ModInteract` passes the one who pressed.

To send something to one player, use [`ToPlayer`](xref:ModdingToolkit.ModChannel.ToPlayer*) on the host's PC. When it arrives, [`message.Target`](xref:ModdingToolkit.ModMessage.Target) says which player it's for.

## What a multiplayer mod needs

**ModdingToolkit on every PC that has your mod.** The messages go through it. CWAN installs it together with your mod.

**The same version of your mod on every PC.** Nothing stops a friend from joining with an older one. If you change what's in a message, the old version reads nonsense, so give the changed message a new number. The log names each PC that has ModdingToolkit, in a line that starts with `[net] peer`, with its mods and their versions.

**The right kind,** in `[ModNetwork]` and in `x_cwan_network`, as [shown above](#which-kind-of-mod-do-you-want).

**Small messages.** One message can hold at most 1,000 bytes, and the number for its kind is one of them. The lamp's `State` has 19. Playing alone hides this limit, because then the message never leaves your PC. Online, `ToHost` gives back `PeerTooOld` for a message that's too long, and `ToClients` leaves those PCs out. Split a long list into several messages.

**A plan for friends who don't have the mod.** They can still join.

- **The host has it, a guest doesn't.** Your messages don't go to that guest. They play on without the lamp.
- **A guest has it, the host doesn't.** Nobody answers the guest's messages. Ask first, and hide what can't work:

```csharp
// A guest's PC. On the host's PC and when you play alone, it's true as well.
bool works = Net.HostHasMod(MyPluginInfo.PLUGIN_GUID);
```

Right after joining, [`HostHasMod`](xref:ModdingToolkit.Net.HostHasMod*) is false until the two PCs have found each other. Ask at the moment you need the answer, and don't keep it from the start.

### Steam and PC Game Pass

The calls on this page are the same for both editions, and one project [builds both](steam-and-game-pass.md). What differs is who can play together:

- **PC Game Pass and Steam** can, if the Steam player uses the game's program with crossplay. We've had them join each other in both directions with the invite code, and a mod's messages arrived.
- **Steam with and without crossplay** can't, as far as we can tell from the game's code. All Steam players in a game should start the same program.
- **Consoles** can't have mods. PlayStation and Switch players have joined a PC Game Pass host who had mods, so there a `Host` mod is the kind to make. We haven't tried it with a host on Steam.

## Test it

| With | You can check | You can't check |
|---|---|---|
| One PC, one player | That the code runs. Your PC is the host | Everything that's sent |
| One PC, split screen | That it acts for the right player | Everything that's sent |
| Two PCs | Messages, joining later, a friend without the mod | |

[Play it with two PCs](testing.md#play-it-with-two-pcs) says how to connect two, also with only one Steam account. Go through this list:

1. The host does something. Does the guest see it?
2. The guest does something. Does the host see it?
3. The guest leaves and joins again. Is everything as it is on the host's PC?
4. The guest joins without your mod. Do both still play without errors?

The console command `net` shows who's in the game. Look at the log on both PCs, because an error on the guest's PC isn't in yours. When a guest has no ModdingToolkit, the host's log says `did not answer the hello (no ModdingToolkit)`.

## Works for me, not for my friend

| What you see | What to check |
|---|---|
| Nothing happens for a guest | Does the host have the mod, in the same version? Write what `ToHost` gives back to the log: [each answer is explained](xref:ModdingToolkit.ModSendResult) |
| It happens on the guest's screen only | The guest's PC changed its own copy of the world. Send a message to the host |
| It happens for the host only | The host's PC never told the others. Is there a `ToClients`? Or is it something [vanilla players don't get](#what-vanilla-players-get)? |
| It's wrong only for a guest who joined later | Nothing is sent in `PeerJoined`, or it arrives before the world has loaded |
| Player 2's press counts as player 1's | `Net.LocalPlayers[0]` where the player who pressed should be |
| The numbers in a message are nonsense | It's read in another order than it was written, or one PC has an older version |
| It worked, and in the next game it's mixed up | Something from the last game is still stored. Clear it in [`Net.SessionChanged`](xref:ModdingToolkit.Net.SessionChanged), which runs when a game starts and when it ends |
| `Position` is null | The player has no body right now, for example because they're dead |

## Where to go next

- [Testing a C# mod](testing.md): two PCs, split screen, both editions.
- [Game modes in a C# mod](game-modes.md): start a round, and show everybody the time.
- [Saving in a C# mod](saving.md): what belongs to the host's world, and what to each player.
- [A message from one PC to another](examples.md#a-message-from-one-pc-to-another): the same thing in a released mod.
