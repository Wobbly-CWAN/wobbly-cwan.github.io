---
title: Build a whole small mod
---

# Build a whole small mod

On this page you build Where Did I Park, a small mod we made as an example. Press K where you leave your car. From then on a line of text says how far away that spot is and which way to go.

<figure class="cwan-preview"><img src="previews/s01-parked-far.jpg" alt="A player on a street, a taxi in the distance. The line at the bottom says: Parked: 15 m, ahead right." width="960" height="540" loading="lazy"></figure>

It takes five steps, then settings and a release. After each step you have a mod that builds and runs, so you can stop anywhere and try it. The finished code is about 150 lines, without a single patch, and it's [on GitHub](https://github.com/Wobbly-CWAN/WhereDidIPark/blob/v0.1.0/WhereDidIPark/Plugin.cs). Its license, 0BSD, lets you copy and change it without conditions.

You need the tools and the instance (your game with mods) from [Make your first mod](getting-started.md). Steam and PC Game Pass both work.

- [Plan it with three questions](#plan-it-with-three-questions)
- [Start a new mod](#start-a-new-mod)
- [Step 1: a key and a message](#step-1-a-key-and-a-message)
- [Step 2: a line with the distance](#step-2-a-line-with-the-distance)
- [Step 3: the direction](#step-3-the-direction)
- [Step 4: save the spot with the world](#step-4-save-the-spot-with-the-world)
- [Step 5: a friend's world and split screen](#step-5-a-friends-world-and-split-screen)
- [Add the settings](#add-the-settings)
- [Release it](#release-it)
- [What it doesn't do](#what-it-doesnt-do)

## Plan it with three questions

| Question | Answer for this mod |
|---|---|
| What does the player see? | A short message when they press the key, and a line of text that stays and changes as they walk |
| What has to be saved? | One place, for each world. The island and Space have separate maps, so each needs its own |
| Who has to install it in an online game? | Whoever wants it. You can use it in online games, and your friends don't have to install it, because it changes nothing in their game |

Because nobody else has to install it, the mod never has to send anything to another PC. That keeps it small.

## Start a new mod

Make a second repo from [mod-template](https://github.com/Wobbly-CWAN/mod-template), as you did [for your first mod](getting-started.md#2-get-the-template-and-build-it). In its folder, run this with your own GitHub name:

```
dotnet msbuild tools/rename.proj -p:ModName=WhereDidIPark -p:ModTitle="Where Did I Park" -p:ModRepo=jo/WhereDidIPark
```

`ModTitle` is the name players see. Then delete the `WhereDidIParkSelfTest` folder: it tests the template's own example, which you're about to replace.

## Step 1: a key and a message

Replace everything in `WhereDidIPark/Plugin.cs` with:

```csharp
using BepInEx;
using ModdingToolkit;
using UnityEngine;

namespace WhereDidIPark
{
    [BepInPlugin(MyPluginInfo.PLUGIN_GUID, MyPluginInfo.PLUGIN_NAME, MyPluginInfo.PLUGIN_VERSION)]
    [BepInDependency(ModdingToolkitPlugin.PluginGuid, MyPluginInfo.TOOLKIT_MIN)]
    [TestedGameVersions("1.2.0.0")]
    [ModNetwork(NetworkSide.Local)]
    public class Plugin : ToolkitMod
    {
        private void Update()
        {
            var player = Keyboard();
            if (player == null) return;

            // Position is null while there is no character, for example before a respawn.
            var here = player.Position;
            if (ModWorld.IsFreeRoam && here.HasValue && !ModNotify.IsTyping && Input.GetKeyDown(KeyCode.K))
                Park(player, here.Value);
        }

        // The keyboard belongs to local player 1.
        private static ModPlayer Keyboard()
        {
            foreach (var p in Net.LocalPlayers)
                if (p.IsPrimary) return p;
            return null;
        }

        private void Park(ModPlayer player, Vector3 here)
        {
            ModNotify.Show(this, player, ModNotifyPlace.Feed, "Parked here.");
        }
    }
}
```

The four lines in square brackets come from the template. Each one says something about your mod:

| Line | What it says |
|---|---|
| `BepInPlugin` | The mod's id, name and version. BepInEx, the mod loader, reads them. The build fills them in from your project file |
| `BepInDependency` | This mod needs ModdingToolkit, at least the version in your project file. Without it, BepInEx doesn't load the mod |
| `TestedGameVersions` | The game version you tried the mod on. On any other version the mod still runs, and the log gets a warning |
| `ModNetwork` | Who has to install the mod for an online game. It's about the whole mod, not single functions. `Local` means that you can use the mod in online games and your friends don't have to install it, because it changes nothing in their game. The reference lists [the other values](xref:ModdingToolkit.NetworkSide) |

`ModNetwork` is only a label. ModdingToolkit writes it to the log when players connect, and it switches nothing on or off. The catalog shows what the `x_cwan_network` line in `WhereDidIPark.netkan` says, so keep the two the same.

The game calls `Update` once per frame. It looks for the player who has the keyboard and reads where they are, as three numbers ([Places in the world](places.md)). Then it checks four things before it acts:

- [`ModWorld.IsFreeRoam`](xref:ModdingToolkit.ModWorld.IsFreeRoam): the player is on the island or in Space, and not in the main menu or an arcade game.
- `here.HasValue`: there is a character, so there is a place to remember.
- [`ModNotify.IsTyping`](xref:ModdingToolkit.ModNotify.IsTyping) is false. Otherwise a K typed in the console would park too.
- K went down in this frame.

**Try it.** Close the game, then build the mod and copy it into your instance:

Steam:

```
dotnet build WhereDidIPark/WhereDidIPark.csproj -c Release -t:Deploy -p:Edition=Steam -p:GameDir="C:\path\to\your\instance"
```

PC Game Pass:

```
dotnet build WhereDidIPark/WhereDidIPark.csproj -c Release -t:Deploy -p:Edition=GamePass -p:GameDir="C:\XboxGames\Wobbly Life\Content"
```

Press **Play** in CWAN, load a world and press K. "Parked here." shows at the left. Nothing is remembered yet. Run the same command after each of the next steps, always with the game closed.

<figure class="cwan-preview"><img src="previews/s03-parked-here.jpg" alt="A player next to a snowy taxi. Above the round map at the left it says: Parked here." width="960" height="540" loading="lazy"></figure>

## Step 2: a line with the distance

1. Above `private void Update()`, add:

   ```csharp
   private Vector3? _spot;
   private bool _textShown;
   ```

2. At the end of the `Update` method, add:

   ```csharp
   var spot = _spot;
   if (ModWorld.IsFreeRoam && here.HasValue && spot.HasValue)
   {
       ModHints.Set(this, player, Describe(here.Value, spot.Value), new ModHint[0], false);
       _textShown = true;
   }
   else if (_textShown)
   {
       ModHints.Clear(this, player);
       _textShown = false;
   }
   ```

3. Above `ModNotify.Show(`, add:

   ```csharp
   _spot = here;
   ```

4. Below the `Park` method, add:

   ```csharp
   private static string Describe(Vector3 here, Vector3 spot)
   {
       var to = spot - here;
       to.y = 0f;
       float distance = to.magnitude;
       if (distance < 3f) return "Parked: right here";
       return "Parked: " + Mathf.RoundToInt(distance) + " m";
   }
   ```

A `Vector3` holds a place as three numbers, and the question mark in `Vector3?` means it can also be empty. An empty `_spot` means nothing is parked.

[`ModHints.Set`](xref:ModdingToolkit.ModHints.Set*) is made for [showing keys and buttons](examples.md#keys-on-the-screen) with a title above them. With an empty list of buttons (`new ModHint[0]`) only the title is left, and that's our line. The mod calls it every frame because the distance changes all the time. `_textShown` makes sure that the mod clears the line once, and only when it had put one there.

`spot - here` is the way from the player to the spot. Its length is the distance in metres. With `y`, the height, set to 0 it's the distance over the ground.

**Try it.** Press K. The line says "Parked: right here". Walk away, and after 3 metres the number appears and grows.

## Step 3: the direction

A distance alone doesn't say where to look. "Ahead" should mean what's ahead on the screen, so the mod compares the way to the spot with the way the camera looks.

<figure class="dia" id="direction-from-the-camera">
<svg viewBox="0 0 360 340" role="img" aria-label="The player seen from above, with the camera's view pointing up. The circle around the player is cut into eight equal parts: ahead at 0 degrees, ahead right at 45, right at 90, behind right at 135, behind at 180, behind left at -135, left at -90 and ahead left at -45. The car is in the part called ahead right.">
<circle class="b" cx="180" cy="180" r="150"/>
<path class="o" d="M202 189L319 237M189 202L237 319M171 202L123 319M158 189L41 237M158 171L41 123M171 158L123 41"/>
<path class="hi" d="M180 180L237 41A150 150 0 0 1 319 123Z"/>
<text class="t" x="180" y="68" text-anchor="middle">ahead</text><text class="s" x="180" y="84" text-anchor="middle">0°</text>
<text class="t" x="259" y="101" text-anchor="middle">ahead right</text><text class="s" x="259" y="117" text-anchor="middle">45°</text>
<text class="t" x="292" y="180" text-anchor="middle">right</text><text class="s" x="292" y="196" text-anchor="middle">90°</text>
<text class="t" x="259" y="259" text-anchor="middle">behind right</text><text class="s" x="259" y="275" text-anchor="middle">135°</text>
<text class="t" x="180" y="292" text-anchor="middle">behind</text><text class="s" x="180" y="308" text-anchor="middle">180°</text>
<text class="t" x="101" y="259" text-anchor="middle">behind left</text><text class="s" x="101" y="275" text-anchor="middle">-135°</text>
<text class="t" x="68" y="180" text-anchor="middle">left</text><text class="s" x="68" y="196" text-anchor="middle">-90°</text>
<text class="t" x="101" y="101" text-anchor="middle">ahead left</text><text class="s" x="101" y="117" text-anchor="middle">-45°</text>
<path class="l" d="M180 166V134"/><path class="a" d="M180 122l-7 12h14z"/>
<circle class="p" cx="180" cy="180" r="14"/>
<rect class="p" x="302" y="47" width="44" height="18" rx="5"/><text class="s" x="324" y="40" text-anchor="middle">the car</text>
</svg>
<figcaption>Seen from above. The arrow is the way the camera looks. The angle to the car decides which of the eight words shows.</figcaption>
</figure>

1. Above `private Vector3? _spot;`, add:

   ```csharp
   private static readonly string[] Directions =
       { "ahead", "ahead right", "right", "behind right", "behind", "behind left", "left", "ahead left" };
   ```

2. In `Update`, change `Describe(here.Value, spot.Value)` to `Describe(player, here.Value, spot.Value)`.

3. Replace the `Describe` method with:

   ```csharp
   // Distance on the ground, and the direction as seen by the player's camera.
   private static string Describe(ModPlayer player, Vector3 here, Vector3 spot)
   {
       var to = spot - here;
       to.y = 0f;
       float distance = to.magnitude;
       if (distance < 3f) return "Parked: right here";
       string text = "Parked: " + Mathf.RoundToInt(distance) + " m";
       foreach (var camera in ModCameras.All)
       {
           if (!camera.IsValid || !player.Equals(camera.Player)) continue;
           var forward = camera.Camera.transform.forward;
           forward.y = 0f;
           float angle = Vector3.SignedAngle(forward, to, Vector3.up);
           return text + ", " + Directions[(Mathf.RoundToInt(angle / 45f) + 8) % 8];
       }
       return text;
   }
   ```

[`ModCameras.All`](xref:ModdingToolkit.ModCameras.All) has one camera for each player on this PC, so the loop looks for the one that belongs to ours. If there is none, the line shows only the distance.

`SignedAngle` gives the angle from the camera's direction to the spot: 0 is straight ahead, 90 is right, -90 is left. Dividing by 45 and rounding turns it into a number from -4 to 4. `+ 8` and `% 8` (the remainder after dividing by 8) turn that into 0 to 7, a position in the list. For example, -90 becomes -2, then 6, and `Directions[6]` is "left", because counting starts at 0.

**Try it.** Park, walk about 10 metres away and turn the camera in a full circle. The words change as you turn, and with the car in the middle of the screen the line says "ahead".

## Step 4: save the spot with the world

So far the spot is only in memory. It's gone when you close the game, and if you load another world, the mod still holds the spot from the last one. A [setting for one world](saving.md#a-setting-for-one-world) solves both. A place needs three of them, one for each number, so they get a small class of their own.

1. Change `private Vector3? _spot;` to:

   ```csharp
   private WorldConfigFile _world;
   // The island and Space share a save slot but not their coordinates, so each has its own spot.
   private SavedSpot _island, _space;
   ```

2. Above `private void Update()`, add:

   ```csharp
   private void Awake()
   {
       _world = WorldConfig.For(this);
       _island = new SavedSpot(_world, "Island");
       _space = new SavedSpot(_world, "Space");
   }
   ```

3. In `Update`, change `var spot = _spot;` to `var spot = Saved().Value;`.

4. In `Park`, change `_spot = here;` to `Saved().Set(here);`.

5. Below the `Keyboard` method, add:

   ```csharp
   private SavedSpot Saved() => ModWorld.Kind == WorldKind.Space ? _space : _island;
   ```

6. Below the `Describe` method, add:

   ```csharp
   // A place in the world's settings, as three numbers.
   private class SavedSpot
   {
       private readonly WorldSetting<float> _x, _y, _z;

       public SavedSpot(WorldConfigFile world, string map)
       {
           _x = world.Bind(map, "X", 0f, "Where you parked: x.");
           _y = world.Bind(map, "Y", 0f, "Where you parked: height.");
           _z = world.Bind(map, "Z", 0f, "Where you parked: z.");
       }

       // All three at 0 means nothing is saved: no character stands at exactly that point.
       public Vector3? Value
       {
           get
           {
               var spot = new Vector3(_x.Value, _y.Value, _z.Value);
               if (spot == Vector3.zero) return null;
               return spot;
           }
       }

       public void Set(Vector3 spot)
       {
           _x.Value = spot.x;
           _y.Value = spot.y;
           _z.Value = spot.z;
       }
   }
   ```

`SavedSpot` goes inside the `Plugin` class, before its last closing brace. The rest of the mod only asks for `Value` and calls `Set`.

A setting always has a value, so the mod needs a way to say "nothing parked". Here that's 0, 0, 0, the default in a new world.

**Try it.** Park, go back to the main menu and load the same world again. The line comes back and points to the same place. In another world, there's no line until you press K there.

## Step 5: a friend's world and split screen

In a world that somebody else hosts, your mod reads the host's settings and can't change them. The code so far doesn't check for that, and it goes wrong in two ways: K says "Parked here." and saves nothing, and if the host has this mod too, your line points to the host's car.

The fix is to ask who owns the world. In your own, the spot is saved. In a friend's, it stays in memory until you leave.

1. Under `private SavedSpot _island, _space;`, add:

   ```csharp
   // In a friend's world the world's settings are read-only, so the spot lasts until you leave.
   private Vector3? _visitorSpot;
   ```

2. Below the `Awake` method, add:

   ```csharp
   protected override void OnModLoaded()
   {
       ModWorld.Unloading += kind => _visitorSpot = null;
   }
   ```

3. In `Update`, change `var spot = Saved().Value;` to `var spot = Spot();`.

4. Below the `Saved` method, add:

   ```csharp
   private Vector3? Spot() => _world.CanEdit ? Saved().Value : _visitorSpot;
   ```

5. Replace the `Park` method with:

   ```csharp
   private void Park(ModPlayer player, Vector3 here)
   {
       string text = "Parked here.";
       // CanEdit: this is our own world and its settings file is loaded (a write is dropped otherwise).
       if (_world.CanEdit)
           Saved().Set(here);
       else
       {
           _visitorSpot = here;
           text = "Parked here (until you leave this world).";
       }
       ModNotify.Show(this, player, ModNotifyPlace.Feed, text);
   }
   ```

[`CanEdit`](xref:ModdingToolkit.WorldConfigFile.CanEdit) is true in a world of your own, once its settings are loaded. [`ModWorld.Unloading`](xref:ModdingToolkit.ModWorld.Unloading) runs when you leave a world, so a spot from one friend's world never shows up in the next.

Split screen already works. `Keyboard()` picks player 1, who has the keyboard, and both the message and the line go to that player only.

This mod only changes your own screen, so it sends nothing to other PCs. For a mod that friends should see or use too, read [Multiplayer in a C# mod](multiplayer.md).

**Try it.** In your own world, everything works as before. Start split screen: only player 1's half has the line. For the other half of this step you need a friend, or [two PCs](testing.md#play-it-with-two-pcs). Join their world and press K. The message ends with "(until you leave this world)", and the line is gone when you leave and join again.

## Add the settings

Another mod may use K too, and some players won't want the line on screen all the time. Both become settings. They should be the same in every world, so they use `BindConfig`, which keeps a setting for this PC.

1. Under `using BepInEx;`, add:

   ```csharp
   using BepInEx.Configuration;
   ```

2. Above `private static readonly string[] Directions =`, add:

   ```csharp
   // Letters the game and the toolkit leave free (checked on game 1.2).
   private static readonly KeyCode[] FreeKeys = { KeyCode.G, KeyCode.H, KeyCode.J, KeyCode.K, KeyCode.L, KeyCode.N, KeyCode.U };
   ```

3. Above `private WorldConfigFile _world;`, add:

   ```csharp
   private ConfigEntry<KeyCode> _key;
   private ConfigEntry<bool> _show;
   ```

4. At the start of the `Awake` method, add:

   ```csharp
   _key = BindConfig("General", "Key", KeyCode.K, "The key that remembers where you stand.");
   _show = BindConfig("General", "ShowText", true, "Show how far the spot is and which way.");
   ModSettings.AddPage(this, MyPluginInfo.PLUGIN_NAME, page =>
   {
       page.Choice("Key", _key, FreeKeys);
       page.Toggle("Show distance and direction", _show);
   });
   ```

5. In `Update`, change `Input.GetKeyDown(KeyCode.K)` to `Input.GetKeyDown(_key.Value)`.

6. In `Update`, change `if (ModWorld.IsFreeRoam && here.HasValue && spot.HasValue)` to `if (_show.Value && ModWorld.IsFreeRoam && here.HasValue && spot.HasValue)`.

**Try it.** Open **Mods** from the pause menu, pick the **All worlds** tab and then **Where Did I Park**. Choose another key, switch the line off and press **Apply**. The line goes away, the new key parks and K does nothing.

<figure class="cwan-preview"><img src="previews/s02-park-settings.jpg" alt="The Mods window on the page of Where Did I Park, with two settings: Key is K, and Show distance and direction is On." width="960" height="540" loading="lazy"></figure>

Your code now does the same as version 0.1.0. If something is different, compare it with [the finished file](https://github.com/Wobbly-CWAN/WhereDidIPark/blob/v0.1.0/WhereDidIPark/Plugin.cs).

## Release it

Where Did I Park is an example, so it isn't in the CWAN catalog. For a mod you want to share, start again from the template with its own name and carry over the parts you need.

Then go through these:

1. Build both editions with `dotnet build -c Release`. It should end without errors and without `CWAN` warnings.
2. Do the [test by hand](testing.md#test-by-hand). For this mod, the rows about loading a world twice, split screen and playing as a guest matter most.
3. In the README, say what you tested and what you didn't.
4. Follow [Publish your mod](publishing.md) for the tag, the zips and the catalog entry.

## What it doesn't do

Version 0.1.0 was tried on game version 1.2.0.0, on Steam and on PC Game Pass. Split screen, respawning and getting into a car were tried on Steam only. These limits are left:

- **Space and a friend's world haven't been tried.** The code for both is there, and nobody has checked it in the game yet.
- **K also works while a menu is open**, such as the pause menu. `ModNotify.IsTyping` only covers the toolkit's console and text boxes.
- **Height doesn't count.** On the roof above your car, the line says "right here".
- **There's one line per player.** If another mod sets its own with `ModHints` too, the last one to call it wins.

Want to take it further? Add a second key that forgets the spot, or show the height when the spot is far above or below you. For an icon on the map, start with [`ModMap.Add`](xref:ModdingToolkit.ModMap.Add*).
