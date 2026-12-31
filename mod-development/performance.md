---
title: Performance
---

# Performance

The game got slower or stutters since you added your mod. On this page you find out whether it's your mod at all, which part of it takes the time, and how to make that part cheaper. The numbers come from our own mods and from test runs in the game.

You need the project from [Make your first mod](getting-started.md). `Cost` and `SlowPart` ran in the game on version 1.2, on Steam and on PC Game Pass.

- [How much time there is](#how-much-time-there-is)
- [Is it your mod?](#is-it-your-mod)
- [Measure one part](#measure-one-part)
- [Try it with a slow search](#try-it-with-a-slow-search)
- [The usual causes](#the-usual-causes)
- [Do less in each frame](#do-less-in-each-frame)
- [What a player's log can tell you](#what-a-players-log-can-tell-you)
- [Compare before and after](#compare-before-and-after)

## How much time there is

A game draws one picture after another. Each one is a **frame**. At 60 frames a second, everything for one frame has to be done in 16.7 milliseconds (1000 divided by 60): the game's own work, and that of every mod. A millisecond, ms for short, is a thousandth of a second.

<figure class="dia" id="frame-budget">
<svg viewBox="0 0 360 304" role="img" aria-label="Three bars on a time scale with a mark at 16.7 milliseconds. The game alone takes 12 milliseconds and is done before the mark. The game with a mod that searches in every frame takes 19 milliseconds and ends after the mark, so the picture is late. With a search twice a second, most frames take 12 milliseconds and only two in a second take 19.">
<text class="s" x="244" y="18" text-anchor="middle">16.7 ms: time's up</text>
<text x="10" y="50">Without the mod</text>
<rect class="b" x="10" y="60" width="168" height="30" rx="4"/><text class="s" x="20" y="80">The game, 12 ms</text>
<text x="10" y="122">A search in every frame</text>
<rect class="b" x="10" y="132" width="168" height="30" rx="4"/><text class="s" x="20" y="152">The game, 12 ms</text>
<rect class="hi" x="180" y="132" width="98" height="30" rx="4"/><text class="s" x="211" y="152" text-anchor="middle">Mod</text><text class="s" x="286" y="152">7 ms</text>
<text x="10" y="194">A search twice a second</text>
<rect class="b" x="10" y="204" width="168" height="30" rx="4"/><text class="s" x="20" y="224">58 of 60 frames</text>
<rect class="b" x="10" y="240" width="168" height="30" rx="4"/><text class="s" x="20" y="260">2 of 60 frames</text>
<rect class="hi" x="180" y="240" width="98" height="30" rx="4"/><text class="s" x="211" y="260" text-anchor="middle">Mod</text><text class="s" x="286" y="260">7 ms</text>
<path class="l" d="M244 26V280"/>
<text class="s" x="10" y="296">0 ms</text>
</svg>
<figcaption>An example at 60 frames a second. What ends after the line comes too late, and the picture before it stays on the screen longer.</figcaption>
</figure>

There are two kinds of slow:

- **A bit in every frame.** The game runs at fewer frames a second all the time. A part that takes 2 ms uses an eighth of the whole frame.
- **A lot in one frame.** The game stops for a moment and goes on. That's a stutter. The average hardly shows it, so look at the worst frame too.

## Is it your mod?

Find that out before you change any code.

1. Load a world, stand still and wait until everything around you has loaded.
2. Press F3. The debug screen shows **FPS**, the frames a second.
3. Write the number down, with the place and the time of day.
4. Close the game, take your mod out of the instance, and look again at the same place.

If the number is clearly higher without your mod, your mod is the cause. If the game is only slow at certain moments, do the same things both times.

If the number is the same, it's probably not your mod, but check V-Sync in the game's graphics options first. With V-Sync on, the number can't go above what your screen shows, often 60 or 144, so a small cost stays hidden.

A PC that's busy with something else gives other numbers every minute. That's why the next step measures only your own code.

## Measure one part

It's hard to guess which part is slow. This class measures it: it adds up what one part of your mod takes, and writes a line to the log every ten seconds. Save it as `Cost.cs` next to `Plugin.cs`:

```csharp
using System.Diagnostics;
using UnityEngine;

namespace HelloWobbly
{
    // Adds up what one part of the mod costs, and writes a line every ten seconds.
    internal sealed class Cost
    {
        private readonly string _name;
        private long _total, _worst;
        private int _frames;
        private float _nextLine;

        internal Cost(string name) { _name = name; }

        // Once a frame. began: Stopwatch.GetTimestamp() from before the work.
        internal void Add(long began)
        {
            long took = Stopwatch.GetTimestamp() - began;
            _total += took;
            if (took > _worst) _worst = took;
            _frames++;
            if (Time.unscaledTime < _nextLine) return;

            double ms = 1000.0 / Stopwatch.Frequency;
            Plugin.L.LogInfo($"{_name}: {_total * ms / _frames:F2} ms a frame, worst {_worst * ms:F2} ms, over {_frames} frames");
            _total = _worst = 0;
            _frames = 0;
            _nextLine = Time.unscaledTime + 10f;
        }
    }
}
```

`Stopwatch.GetTimestamp()` reads a very exact clock. You read it before the work, and `Add` reads it again after the work. The difference is what the work took. `Stopwatch.Frequency` is how far that clock counts in a second, so the class can turn the difference into milliseconds.

`Plugin.L` writes to the log from any class: [Two things your project needs](inspecting.md#two-things-your-project-needs).

Put it around the part you suspect. `CheckEverything` stands for a method of yours:

```csharp
private readonly Cost _cost = new Cost("check everything");

private void Update()
{
    long began = System.Diagnostics.Stopwatch.GetTimestamp();
    CheckEverything();
    _cost.Add(began);
}
```

Give each part its own `Cost` with its own name. If every number is tiny compared with 16.7 ms, your code isn't what takes the time.

**It only counts your own code.** If your mod adds many objects, lights or things that move, the game and the graphics card spend time on them later in the frame, and that isn't in these numbers. For those, compare the FPS with and without them.

## Try it with a slow search

Here's a part that is slow on purpose, so you can see what the lines look like. It looks for all vehicles, in every frame. The command `slow` switches it on, then to a search twice a second, then off. Save it as `SlowPart.cs`:

```csharp
using System.Collections.Generic;
using System.Diagnostics;
using ModdingToolkit;
using UnityEngine;

namespace HelloWobbly
{
    internal static class SlowPart
    {
        internal static readonly Cost Cost = new Cost("vehicles");
        internal static bool Running, Slow = true;
        internal static readonly List<PlayerVehicle> Vehicles = new List<PlayerVehicle>();
        private static float _nextSearch;

        internal static void Init(Plugin mod) =>
            ModConsole.Add(mod, "slow", "slow: switches the search between every frame, twice a second and off.", call =>
            {
                if (!Running) { Running = true; Slow = true; }
                else if (Slow) Slow = false;
                else Running = false;
                call.Reply(!Running ? "off" : Slow ? "every frame" : "twice a second");
            });

        // Call this from Update in Plugin.cs.
        internal static void Tick()
        {
            if (!Running) return;
            long began = Stopwatch.GetTimestamp();
            if (Slow) SearchEveryFrame(); else SearchNowAndThen();
            Cost.Add(began);
        }

        private static void SearchEveryFrame()
        {
            Vehicles.Clear();
            Vehicles.AddRange(Object.FindObjectsOfType<PlayerVehicle>());
        }

        private static void SearchNowAndThen()
        {
            if (Time.time < _nextSearch) return;
            _nextSearch = Time.time + 0.5f;
            SearchEveryFrame();
        }
    }
}
```

`PlayerVehicle` is a class of the game, so the project needs the [reference to the game's code](inspecting.md#two-things-your-project-needs). In `Plugin.cs`, add `SlowPart.Init(this);` at the end of `Awake` and `SlowPart.Tick();` in `Update`. Load a world, open the console with F6 and type `slow`. Wait half a minute, type `slow` again and wait again. Then look in [`LogOutput.log`](debugging.md#the-two-log-files).

These are the lines from our run on PC Game Pass, first with the search in every frame, then twice a second:

```text
vehicles: 14.47 ms a frame, worst 28.91 ms, over 269 frames
vehicles: 0.22 ms a frame, worst 19.94 ms, over 905 frames
```

- **The average** fell from 14.47 to 0.22 ms. The search in every frame used nearly a whole frame's time at 60 frames a second.
- **The worst** is still 19.94 ms. The search itself didn't get faster, it only runs less often.
- **The frames**: 269 in ten seconds is about 27 a second, 905 is about 90.
- Ignore the first line after you switch it on. It covers a single frame.

We ran this three times on each of two PCs, with 28 to 35 vehicles loaded:

| Run | Every frame | Twice a second |
|---|---|---|
| Steam, desktop PC, 1st | 14.88 ms | 0.74 ms |
| 2nd | 7.79 ms | 0.27 ms |
| 3rd | 6.77 ms | 0.25 ms |
| Game Pass, laptop, 1st | 12.12 ms | 2.82 ms |
| 2nd | 9.31 ms | 0.48 ms |
| 3rd | 14.47 ms | 0.22 ms |

The same search took 7 ms once and 15 ms another time on the same PC. The desktop was busy with other work during these runs, so don't read them as a comparison of the two PCs. The difference between the two columns is clear in every run. The whole frame was less clear: in the laptop's second run, frames took longer on average with the cheaper search, 31 ms instead of 21. If we had looked only at the frames a second, we'd have picked the wrong one.

## The usual causes

**Searching the world in every frame.** `FindObjectsOfType` goes through every loaded object. Do it rarely and keep the result, or let the objects come to you, as in [Find it again](world-objects.md#find-it-again).

**Work in `FixedUpdate`.** Unity calls it before each step of the physics, 60 times a second with the game's default setting, and not once a frame. When a frame takes long, the game makes up for it with several steps in the next one, up to three. So below 20 frames a second everything in `FixedUpdate` runs three times a frame, and a slow PC gets slower still. Push and hold things there, and do your searching and counting in `Update`.

**The same work for each player's view.** What you do in [`ModCameras.OnBeforeRender`](xref:ModdingToolkit.ModCameras.OnBeforeRender*) runs once for every player on this PC: four times a frame with four players in split screen. Work out in `Update` what is the same for all of them.

**Asking the same thing again and again, and new lists every time.** Everything you make with `new`, and every text you put together, has to be cleaned up later, and that can cause a stutter. Keep one list and `Clear()` it. In Disasters, the spray of the waves asked for each drop where the cameras are, and made a new list of drops for the game in every frame. Now it asks once a frame and keeps one list. On Game Pass that took it from 0.47 to 0.09 ms for each camera, and its worst frame from 13.4 to 0.3 ms ([WaveSpray.cs](https://github.com/Wobbly-CWAN/Disasters/blob/v0.4.0/Disasters/Weather/WaveSpray.cs)).

**Making what nobody sees.** In a test of the toolkit's menus, a list with 3,000 rows took 7.5 seconds to open, and 0.05 seconds once it only made the rows that fit on the screen. The toolkit's own lists do that for you. But your function that fills a menu page runs again each time the page changes. When it takes more than 5 ms, the toolkit writes a line to the log that ends with `it runs on every refresh, so keep builds cheap`.

**Reading `renderer.material`.** The first time you read it, Unity makes a copy of the material for that object. In a loop over a thousand objects that's a thousand new materials. Read `sharedMaterial`, and change one object with a [`MaterialPropertyBlock`](shaders.md#load-it-in-your-mod).

**Writing to the log in every frame.** Each line goes to a file. [Write to the log](debugging.md#write-to-the-log) shows how to log a thing once.

## Do less in each frame

### Do it less often

Most things don't have to be up to date in every frame. `SearchNowAndThen` above shows how: remember when the next search is due, and return until then.

### Do it when something has changed

In a flood, Disasters hides the townsfolk who would stand under water. To find them it searches the world. At first it did that every five seconds. On the laptop each search took 9 to 26 ms, so there was a stutter every five seconds.

New townsfolk only appear when the game loads another part of the island. So now the mod remembers that something was loaded, and otherwise searches every 30 seconds ([SearchRule.cs](https://github.com/Wobbly-CWAN/Disasters/blob/v0.4.0/Disasters/Water/SearchRule.cs#L24-L33)):

```csharp
/// <summary>A new pass over those found begins every few seconds, some of them with a search before it.</summary>
internal Due Step(double now)
{
    if (now < _passAt) return Due.Nothing;
    _passAt = now + PassEvery;
    if (!_new && now - _found < FindAnyway - 0.01) return Due.Pass;
    _new = false;
    _found = now;
    return Due.Search;
}
```

`PassEvery` is 5 seconds and `FindAnyway` is 30. `_new` is set to true when a scene has loaded. A **pass** goes through the people it already knows, which is cheap. Only `Due.Search` searches the world.

### Spread it over several frames

The pass doesn't look at everybody at once either. In each step it looks at a 25th of the list and remembers where it stopped ([Townsfolk.cs](https://github.com/Wobbly-CWAN/Disasters/blob/v0.4.0/Disasters/Water/Townsfolk.cs#L53)).

For a long job that you do once, stop by the clock instead. This method works through a list, spends about 1 ms on it in each frame, and goes on in the next one:

```csharp
using System;
using System.Collections;
using System.Collections.Generic;
using System.Diagnostics;

namespace HelloWobbly
{
    internal static class Pieces
    {
        // Works through a list: about 1 ms in each frame, until everything is done.
        internal static IEnumerator Run<T>(List<T> all, Action<T> work)
        {
            long began = Stopwatch.GetTimestamp();
            foreach (T one in all)
            {
                work(one);
                if (Stopwatch.GetTimestamp() - began < Stopwatch.Frequency / 1000) continue;
                yield return null;   // go on in the next frame
                began = Stopwatch.GetTimestamp();
            }
        }
    }
}
```

It's a coroutine: it stops at `yield return null`, and Unity goes on with it in the next frame. This example gives a list of renderers another colour. `_renderers` stands for a list of yours:

```csharp
var block = new MaterialPropertyBlock();
block.SetColor("_Color", Color.red);
StartCoroutine(Pieces.Run(new List<Renderer>(_renderers), one =>
{
    if (one != null) one.SetPropertyBlock(block);
}));
```

- `new List<Renderer>(...)` makes a copy, because a list must not change while the job is going through it.
- Between two frames an object can be destroyed, so the work checks each one for null.
- One item is never cut in half. If a single one takes 20 ms, that frame is slow all the same.
- `_Color` is the name in Unity's own shader, which shapes you made with `CreatePrimitive` have. [The game's shaders](shaders.md#use-what-the-game-already-has) use other names.

We tried `Pieces.Run` outside the game, with 10,000 items: every item had its turn, and no piece took longer than 1.5 ms.

Map Overlay makes the little pictures in its menu like this. One takes about 8 ms, half a frame, so it's cut into steps. It also picks its moment: nothing in the first ten seconds after a world has loaded, and nothing ahead of time while the player is busy or a frame takes twice as long as usual ([IconPace.cs](https://github.com/Wobbly-CWAN/MapOverlay/blob/v0.2.0/MapOverlay/IconPace.cs#L77-L84)).

### Stop when nobody needs it

No player near? Window closed? Mod switched off in this world? Return at the top of the method.

## What a player's log can tell you

"Your mod makes my game slow" is hard to answer from far away. Disasters writes a line when the game has been slow for about two seconds, and says how much of it was its own. Two examples from our tests, shortened. In the log each one is a single line:

```text
slow: began at 23:24:20, 10.4 fps over 1.9 s
  (mean 97 ms, worst 233);
  ours 0.3 ms a frame on the main thread,
  3.0 physics steps a frame, world at 52 % speed

slow: began at 04:39:07, 15.9 fps over 2.0 s
  (mean 63 ms, worst 111);
  ours 19.3 ms a frame on the main thread (Goo 18.9),
  3.0 physics steps a frame, world at 80 % speed
```

- In the first one, a frame took 97 ms and the mod's own code 0.3 of them. The mod's code wasn't the cause.
- In the second, 19.3 of 63 ms were the mod's, nearly all of it for the green goo. That part is worth a look. The other 44 ms were not its own code.
- "3.0 physics steps" and "world at 52 % speed" show what else happens in slow frames: `FixedUpdate` ran three times in each, and the world still fell behind, so everything moved in slow motion.

To build this into your mod, start from its two files: [Cost.cs](https://github.com/Wobbly-CWAN/Disasters/blob/v0.4.0/Disasters/Cost.cs#L34-L57) counts, like the class above but with one number for each part, and [SlowLog.cs](https://github.com/Wobbly-CWAN/Disasters/blob/v0.4.0/Disasters/SlowLog.cs) decides when to write. It writes only when the game is slow, so the log stays short.

## Compare before and after

Change one thing, then measure again. To be able to compare:

- Same place, same time of day, same weather, and the same number of players.
- Wait until the world has finished loading.
- Keep the game's window in front, and close what else keeps the PC busy.
- Measure the old and the new version twice, in turns: old, new, old, new. If the two old ones differ as much as old and new do, you can't tell yet.
- Take the average and the worst from several lines of the log.
- Try split screen as well. The game then draws the world once for each player.

If the number didn't get smaller, take the change out again. It made your code longer and nothing faster.

## Where to go next

- [Things in the world](world-objects.md): get hold of objects without searching for them.
- [Debugging](debugging.md): when your mod is wrong and not slow.
- [Testing](testing.md): other PCs and other game versions.
