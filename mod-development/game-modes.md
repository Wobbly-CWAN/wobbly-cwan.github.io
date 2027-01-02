---
title: Game modes in a C# mod
---

# Game modes in a C# mod

A race where one player can jump over the whole track isn't much of a race. While a game mode runs, other mods should stay out of its way. With toolkit 0.9.0 or newer, the mod that runs the mode says so, and mods that listen step back until it's over.

Read the first part if your mod changes how the game plays, even if you never make a mode yourself. The rest is for making a mode of your own.

- [Step back during a game mode](#step-back-during-a-game-mode)
- [Start and end a game mode](#start-and-end-a-game-mode)
- [A clock on the screen](#a-clock-on-the-screen)
- [Play in the empty world](#play-in-the-empty-world)
- [What we've tried](#what-weve-tried)

The code goes into the project from [Make your first mod](getting-started.md). Set `ToolkitVersion` in the project file and `min_version` in your `.netkan` to `0.9.0` or newer. Words like host and guest are explained in [Multiplayer in a C# mod](multiplayer.md#how-multiplayer-works). **Vanilla players** play without mods.

## Step back during a game mode

Find your mod in this table:

| Your mod | What to do |
|---|---|
| Has [settings for each world](saving.md#a-setting-for-one-world) | Call `StepBackInGameModes`, and act only while `ActiveHere` is true |
| Has no settings for each world | Ask `ModGameMode.Allows` before you act |
| Follows the cheats switch, with `UseCheatsSwitch` | Nothing new, if it acts only while `ActiveHere` is true. Cheats are off during every mode |
| Changes only what its own player sees, such as a clock | Nothing |

### With settings for each world

[`StepBackInGameModes`](xref:ModdingToolkit.WorldConfigFile.StepBackInGameModes*) takes a name for what your mod does. From then on, [`ActiveHere`](xref:ModdingToolkit.WorldConfigFile.ActiveHere) is false while a mode runs:

```csharp
private WorldConfigFile _world;
private WorldSetting<float> _height;

private void Awake()
{
    _world = WorldConfig.For(this);
    _height = _world.Bind("Jump", "Height", 2f, "How high players jump in this world.");
    _world.StepBackInGameModes("super-jump");
    _world.ActiveHereChanged += active => { if (!active) PutBack(); };
}

private void Update()
{
    if (!_world.ActiveHere) return;
    // What your mod does, with _height.Value.
}

private void PutBack()
{
    // Undo what you changed in the game.
}
```

The call changes only `ActiveHere`. If your code asks `ModWorld.IsFreeRoam` today, ask `ActiveHere` there instead. It's true only in free roam too, which means on the island or in Space.

### Without them

[`Allows`](xref:ModdingToolkit.ModGameMode.Allows*) is true when no mode runs, or when the mode leaves your feature on. [`Changed`](xref:ModdingToolkit.ModGameMode.Changed) runs when a mode starts, changes or ends:

```csharp
private void Awake()
{
    ModGameMode.Changed += () => { if (!ModGameMode.Allows("super-jump")) PutBack(); };
}

private void Update()
{
    if (!ModWorld.IsFreeRoam || !ModGameMode.Allows("super-jump")) return;
    // What your mod does.
}

private void PutBack()
{
    // Undo what you changed in the game.
}
```

### In both cases

- **The name** is yours to choose: 1 to 32 characters, from letters, digits and `_ . : -`. A mode can leave a feature on by its name, so put it in your README. `disasters`, `vehicle-handling` and `building` are meant for our own mods, whose releases don't step back yet.
- **Don't save anything because of a mode,** and don't switch your own settings off. When the mode ends, `ActiveHere` and `Allows` are true again and your mod goes on as the player left it.
- **Does a button do nothing now?** [`WhyOff`](xref:ModdingToolkit.ModGameMode.WhyOff*) gives a sentence to show, such as "Off while Race is running."
- **On a guest's PC** it works the same. Their toolkit hears about the mode from the host.

## Start and end a game mode

Here's a whole round. The host types `round` in the console (F6). For a minute everybody sees the time, and then it's over. Save it as `Round.cs`:

```csharp
using System.Collections;
using ModdingToolkit;
using UnityEngine;

namespace HelloWobbly
{
    // All of this runs on the host's PC.
    internal static class Round
    {
        private const float Length = 60f;   // seconds

        private static Plugin _mod;
        private static ModGameModeHold _hold;

        internal static void Init(Plugin mod)
        {
            _mod = mod;
            ModConsole.Add(mod, "round", "round: starts a round of one minute. round stop: ends it.", call =>
            {
                if (call.Args.Count > 0 && call.Args[0] == "stop") End("The round was stopped.");
                else Begin(call);
            });
        }

        private static void Begin(ConsoleCall call)
        {
            if (!ModWorld.IsPlayable) { call.Error("Load a world first."); return; }
            var mode = new ModGameModeOptions { Mode = "stand-still", Name = "Stand Still", LeaveOn = new[] { "disasters" } };
            ModGameModeHold hold = ModGameMode.Begin(_mod, mode, out string whyNot);
            if (hold == null) { call.Error(whyNot); return; }
            _hold = hold;
            _mod.StartCoroutine(Run(hold));
        }

        private static IEnumerator Run(ModGameModeHold hold)
        {
            float end = Time.realtimeSinceStartup + Length;
            float nextBanner = Length;
            while (hold.Active)   // false after round stop, and when the world is left
            {
                float left = end - Time.realtimeSinceStartup;
                if (left <= 0f) { End("Time's up!"); yield break; }
                bool banner = left <= nextBanner;
                if (banner) nextBanner -= 20f;
                foreach (ModPlayer player in Net.Players) ShowTime(player, left, banner);
                yield return new WaitForSecondsRealtime(1f);
            }
        }

        private static void ShowTime(ModPlayer player, float left, bool banner)
        {
            if (ModHud.CanShow(player) == ModHudReach.Yes)
                ModHud.Show(_mod, player, new ModHudCard { Text = "Stand still!", SecondsLeft = left });
            else if (banner)
                ModNotify.Banner(_mod, player, $"Stand still! {Mathf.CeilToInt(left)} seconds left.");
        }

        private static void End(string message)
        {
            if (_hold == null || !_hold.Active) return;
            _hold.Dispose();
            foreach (ModPlayer player in Net.Players) ModHud.Clear(_mod, player);
            ModNotify.BannerToAll(_mod, message);
        }
    }
}
```

Add `Round.Init(this);` at the end of `Awake`, and change the kind in `Plugin.cs` to `[ModNetwork(NetworkSide.Host)]`. Only the host needs this mod.

- **[`Begin`](xref:ModdingToolkit.ModGameMode.Begin*)** takes control and gives you a hold. Keep it. If it can't, you get `null`, and `whyNot` says why: a guest can't start a mode, and only one mode runs at a time.
- **`Name`** is what players read. `LeaveOn` lists the features that may stay on.
- **[`Dispose`](xref:ModdingToolkit.ModGameModeHold.Dispose)** ends the mode. [`Change`](xref:ModdingToolkit.ModGameModeHold.Change*) goes straight to the next one, so other mods don't switch on for a moment in between.
- **Leaving the world ends the mode by itself.** So ask `hold.Active` in your loop, as `Run` does.
- **Not inside a `ModWorld.Loaded` or `Changed` handler:** `Begin` refuses there. Remember that you want to start, and do it in the next `Update`.
- **On some game version it may not work at all.** [`ModGameMode.Available`](xref:ModdingToolkit.ModGameMode.Available) is false then, and you can hide your start button.

### What happens to cheats

Cheats are off while a mode runs, and a mode can't leave them on. Console commands that need cheats are refused with the mode's name, and mods that follow the cheats switch go quiet. The switch itself stays as it is, so everything is back when the mode ends. Kicking, banning and other moderation still work. The host gets a line on screen that names what went off.

`ModCheats.On` still says what the world allows, and that's true on the host's PC during a mode. Before a cheat does something, ask `ActiveHere`.

### What the other players notice

| A player with | During the mode |
|---|---|
| Toolkit 0.9.0 or newer | Their mods step back too, and cheats are refused with the mode's name |
| Toolkit 0.8.0 or older | Cheats are off for them, and the message doesn't name the mode: "Cheats are off in this world". Their mods can't hear about the mode |
| No mods (vanilla) | Nothing by itself. They see what your mod sends them: banners, moves, vehicles, [and more](multiplayer.md#what-vanilla-players-get) |

## A clock on the screen

[`ModHud`](xref:ModdingToolkit.ModHud) shows one display at the top of a player's view: a clock, a text beside it, and a smaller line below. The round above uses it with a clock that counts down. This one counts up:

```csharp
private void ShowLap(ModPlayer player, int lap, float seconds)
{
    ModHud.Show(this, player, new ModHudCard
    {
        Text = "Harbour race",
        Details = $"Lap {lap} of 3",
        SecondsPassed = seconds
    });
}
```

- **The clock runs by itself** on each PC. Call [`Show`](xref:ModdingToolkit.ModHud.Show*) again when the text changes. You can also call it in a loop, if you pass the seconds as they are at that moment. The same fixed number each time starts the clock again.
- **At 0:00 it stops and does nothing else.** Your mod ends the round.
- **Text only:** up to 200 characters, and 80 for `Details`. Colours and pictures don't work. Without `SecondsLeft` and `SecondsPassed` there's no clock.
- **Each player has one display.** If two mods use it, the last call wins.
- **It goes away** with [`Clear`](xref:ModdingToolkit.ModHud.Clear*) and when the world changes. In the next world, show it again.
- The host can show it to everybody. A guest's PC can show it only to its own players.

### Players who can't see it

The player's own PC draws the display, so it needs toolkit 0.9.0 or newer. Your mod doesn't have to be there. Vanilla players can't see it, and neither can friends with an older toolkit. [`CanShow`](xref:ModdingToolkit.ModHud.CanShow*) tells you:

| Answer | What to do |
|---|---|
| `Yes` | Show it |
| `NotYet` | The player has just joined. Ask again in a second |
| `No` | Tell them another way |

The other way is usually [`ModNotify.Banner`](xref:ModdingToolkit.ModNotify.Banner*), which every player gets, vanilla players too. A banner stays for about three seconds and the next ones wait in line, so don't send one every second. The round sends one every 20 seconds.

Ask `CanShow` again while the display is up, as the round does. If a PC stops answering, `Yes` turns into `No`. Never put something only in the display that a player needs to know.

## Play in the empty world

The game has a big empty lawn, made for its arcade sandbox. [`ModEmptyWorld`](xref:ModdingToolkit.ModEmptyWorld) takes everybody there from the island, vanilla players too, and back again. Nothing is in the way there, so it's a good place for an arena or a track. These calls may still change.

Save this as `Lawn.cs` and add `Lawn.Init(this);` in `Awake`:

```csharp
using ModdingToolkit;
using UnityEngine;

namespace HelloWobbly
{
    internal static class Lawn
    {
        private static bool _ours;   // we took everybody there

        internal static void Init(Plugin mod)
        {
            ModEmptyWorld.OfferStart(mod, StartPlace);
            ModWorld.Loaded += kind => { if (kind != WorldKind.Empty) _ours = false; };
            ModConsole.Add(mod, "lawn", "lawn: takes everybody to the empty world, or back (host only).", call =>
            {
                bool there = ModWorld.Kind == WorldKind.Empty;
                ModWorldTrip trip = there ? ModEmptyWorld.Leave(mod) : ModEmptyWorld.Go(mod);
                if (!trip.Started) call.Error(trip.Reason);
                else if (!there) _ours = true;
            });
        }

        // The host's PC. In a row, 2 metres apart. The lawn is at height 20.
        private static ModPlayerPlace? StartPlace(ModPlayer player)
        {
            if (!_ours) return null;
            return new ModPlayerPlace { Position = new Vector3(player.NetworkId % 8 * 2f, 20.3f, 0f), Yaw = 0f };
        }
    }
}
```

- **[`Go`](xref:ModdingToolkit.ModEmptyWorld.Go*) and [`Leave`](xref:ModdingToolkit.ModEmptyWorld.Leave*)** work for the host, or when you play alone. `Go` starts from the island only, not from Space. When `Started` is false, `Reason` is a sentence for the player.
- **You're there when [`ModWorld.Loaded`](xref:ModdingToolkit.ModWorld.Loaded) runs** with `WorldKind.Empty`. Build your arena then. A trip ends a running mode, so call `ModGameMode.Begin` after it, in the next `Update`.
- **[`Available`](xref:ModdingToolkit.ModEmptyWorld.Available)** is false on a game version without the lawn, and for a moment after the game starts.

### Your mod has to know the place

The empty world isn't free roam, so `ModWorld.IsFreeRoam` and `ActiveHere` are false there. That keeps mods made for the island quiet. If yours should work there, ask [`ModWorld.IsPlayable`](xref:ModdingToolkit.ModWorld.IsPlayable), which is true in free roam and in the empty world. For the empty world alone, compare [`ModWorld.Kind`](xref:ModdingToolkit.ModWorld.Kind) with `WorldKind.Empty`.

[Moving players](places.md#move-a-player), [seating them](world-objects.md#put-a-player-into-a-vehicle) and [`ModWorldObjects`](xref:ModdingToolkit.ModWorldObjects) work there as on the island. The lawn reaches about 1,490 metres from the middle to each side.

### Where players start

[`OfferStart`](xref:ModdingToolkit.ModEmptyWorld.OfferStart*) asks your method for a place when a player arrives, joins again or comes back after a death. Vanilla players start there too.

- **Return `null` when it isn't your turn.** Then the next mod is asked, or the game picks its own place.
- **On arrival your method is asked before `Loaded`.** Nothing you build is there yet, and the player may have no name or position yet. So give a place on the grass first, and [`Respawn`](xref:ModdingToolkit.ModPlayer.Respawn*) players onto your floor once it's built.
- **A floor high up?** Set [`Below`](xref:ModdingToolkit.ModStartPlaces.Below) on what `OfferStart` gives you. Whoever falls lower than that comes back at the start place, which has to be at least a metre higher.

### What isn't saved

- **World settings** can be read there and not changed. [`AllowChangesInEmptyWorld`](xref:ModdingToolkit.WorldSetting%601.AllowChangesInEmptyWorld*), called on a setting after `Bind`, allows it for the visit. Leaving brings the island's value back.
- **[`ModWorldStore`](xref:ModdingToolkit.ModWorldStore)** loads nothing there, and `Save` gives back `false`.
- **Money and achievements** aren't given there.

To keep a score, hold it in memory and save it when `Loaded` runs on the island.

### On the way back

Players start on the island where they left it, on foot. Some start at the game's own place instead, for example whoever left from inside a house, a cave or a sewer, whoever was dead, in a race or in deep water, and whoever joined while you were on the lawn.

One more thing to tell a vanilla friend: if their game saves while they're on the lawn, their save slot shows a picture of it until the next save somewhere else. Only the picture changes.

## What we've tried

The toolkit's own short tests ran on game 1.2, on 0.9.0 and on builds shortly before it. Game modes, the clock and the empty world ran on PC Game Pass with one PC, and on Steam with a second PC that joined. The full test round hasn't been run yet, and [older game versions](game-versions.md#what-the-toolkit-and-our-mods-support) have had less.

We've built all the code on this page for both editions. We haven't run it in the game yet.
