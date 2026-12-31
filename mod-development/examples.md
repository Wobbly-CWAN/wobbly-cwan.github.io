---
title: Examples
---

# Examples

Real code from mods you can install today. Each one is a few lines out of a public repo, with a link to the whole file at the release it came from. Nothing here was written for this page, so it all runs in the game.

New to this? Do [Make your first mod](getting-started.md) first. It ends with a mod of your own.

## C# mods

### A settings page

Easy Buttons has a page under **Mods** in the game's menu with a slider and a switch. The mod asks for the page once:

```csharp
ModSettings.AddPage(this, "Easy Buttons", BuildPage);
```

and fills it in whenever a player opens it:

```csharp
private static void BuildPage(SettingsPage page)
{
    page.Header("Buttons");
    page.Slider("Button distance (m)", Buttons.ReachSetting, Buttons.MinReach, Buttons.MaxReach);
    page.Note("How close you have to be for F (Y on a controller) to press a red button. The higher it is, the further you step away from a car's button before F gets you into the car.");
    if (!DriverDoors.On) return;
    page.Header("Driving");
    page.Toggle("Open and close doors while driving", DriverDoors.Enabled);
    page.Note("Press C (D-pad Left on a controller) in the driver's seat to open or close the vehicle's door or back. In the flying car and space ships it's V (D-pad Down).");
}
```

You don't draw anything yourself. The page works with a mouse and with a controller, and when the player presses Apply, the new values are saved to your mod's config file.

<figure class="cwan-preview"><img src="previews/g05-easybuttons-settings.jpg" alt="Easy Buttons&#x27; page in the Mods window: the heading Buttons over a distance slider and a note, then the heading Driving over an on/off switch and a note." width="960" height="593" loading="lazy"></figure>

From [EasyButtons/Plugin.cs](https://github.com/Wobbly-CWAN/EasyButtons/blob/v1.2.0/EasyButtons/Plugin.cs), Easy Buttons 1.2.0. Look up [ModSettings](xref:ModdingToolkit.ModSettings) and [SettingsPage](xref:ModdingToolkit.SettingsPage) in the reference.

### A menu entry and console commands

Disasters adds one entry to the in-game mod menu and four commands to the console (F6). Each takes one line, and the last line adds a section to the debug screen (F3):

```csharp
internal static void Bind(ToolkitMod mod)
{
    ModMenu.Add(mod, "Disasters", Icons.Root, Build);
    ModConsole.Add(mod, "tornado", "tornado [seed] [height] | tornado super [seed] [height] | tornado stop | tornado info", Command);
    ModConsole.Add(mod, "flood", FloodWords.Usage, FloodCommand);
    ModConsole.Add(mod, "tsunami", TsunamiUsage, TsunamiCommand);
    ModConsole.Add(mod, "goo", GooUsage, GooCommand);
    DebugScreen.AddSection(mod, "Disasters", Engine.Debug);
}
```

`Build` is the method that puts the buttons on the menu page. It's right below in the same file, and it shows how a button gets an icon, a help text and a greyed-out state.

<figure class="cwan-preview"><img src="previews/g06-disasters-menu.jpg" alt="The Disasters menu: buttons with icons for Tornado, Supertornado, Flood and Tsunami, Stop all greyed out, and a help line at the bottom." width="912" height="1413" loading="lazy"></figure>

From [Disasters/DisasterMenu.cs](https://github.com/Wobbly-CWAN/Disasters/blob/v0.4.0/Disasters/DisasterMenu.cs), Disasters 0.4.0. The picture shows the menu of 0.3.2, before Plant meltdown was added. Reference: [ModMenu](xref:ModdingToolkit.ModMenu), [ModConsole](xref:ModdingToolkit.ModConsole), [DebugScreen](xref:ModdingToolkit.DebugScreen).

### A message from one PC to another

In Multiple Houses, a player who joined someone's game picks which house is home. The host has to know. The mod opens a channel with a name of its own:

```csharp
internal static void Init()
{
    _channel = Net.Channel(Plugin.Self, "home");
    if (_channel != null) _channel.Received += OnHomeMessage;
}
```

and sends a few bytes to the host:

```csharp
private static void SyncHomeToHost(PlayerController pc, Scene scene, Guid homeGuid)
{
    if (Net.IsAuthority || _channel == null || !pc) return;
    var player = Net.PlayerFor(pc);
    if (player == null) return;
    using (var ms = new MemoryStream())
    using (var bw = new BinaryWriter(ms))
    {
        bw.Write((byte)1);
        bw.Write(player.LocalPlayerId);
        bw.Write(scene.name ?? "");
        bw.Write(homeGuid.ToByteArray());
        _channel.SendToHost(ms.ToArray());
    }
}
```

[`Net.IsAuthority`](xref:ModdingToolkit.Net.IsAuthority) is true on the host and when you play offline, and false for a player who joined someone else's game. So the first line stops on the host, and only a player who joined sends. The first byte is a version number the mod chose for itself, so a later release can change the message and still read the old one. `OnHomeMessage`, further down in the file, is the receiving end. Read it too: it checks everything that arrives before using it, because the sender could be anyone.

From [MultipleHouses/HomeButton.cs](https://github.com/Wobbly-CWAN/MultipleHouses/blob/v1.1.0/MultipleHouses/HomeButton.cs), Multiple Houses 1.1.0. Reference: [Net](xref:ModdingToolkit.Net), [ModChannel](xref:ModdingToolkit.ModChannel).

### Changing the game's own code, with a way out

When the toolkit has no call for what you want, you patch the game. Host Tools raises the player limit that way. It puts the patch in a named group:

```csharp
internal static void Init(HostToolsPlugin plugin)
{
    Patches = ModPatches.Group(plugin, "Player cap", g =>
    {
        var pre = new HarmonyMethod(typeof(Cap), nameof(HostServerPrefix));
        foreach (var target in GameAccess.HostServerTargets(g)) g.Patch(target, prefix: pre);
    });
    if (!Patches.Active) HostToolsPlugin.L.LogWarning("Custom games keep the game's cap of 4: " + Patches.Error);
    Settings.MaxPlayers.SettingChanged += (s, e) => ModSafe.Run(plugin, "live cap", OnSettingChanged);
}
```

The point of the group is the line after it. If a game update renames what the patch hooks, this one feature switches off and says why in the log. The rest of the mod keeps working.

From [HostTools/Cap.cs](https://github.com/Wobbly-CWAN/HostTools/blob/v0.2.0/HostTools/Cap.cs), Host Tools 0.2.0. Reference: [ModPatches](xref:ModdingToolkit.ModPatches). The toolkit's README has [more on patch groups](https://github.com/Wobbly-CWAN/ModdingToolkit#game-updates-worlds-and-players). `g` is a [PatchGroup](xref:ModdingToolkit.PatchGroup), and [ModSafe.Run](xref:ModdingToolkit.ModSafe.Run*) keeps an error in your code away from the game. A prefix is a patch that runs before the game's method; [Steam and Game Pass](steam-and-game-pass.md#transpilers) says more.

### Whole mods to read

- [The template](https://github.com/Wobbly-CWAN/mod-template/blob/main/ExampleMod/Plugin.cs): one commented file with a key, a setting, a message on screen and a small patch.
- [Easy Buttons](https://github.com/Wobbly-CWAN/EasyButtons/tree/v1.2.0/EasyButtons): five files. Small enough to read in one sitting.
- [Every mod of ours](mods/index.md), with links to the source.

## Lua scripts

These run in WobblyScript 1.0, which CWAN installs. [Lua scripts](lua-scripts.md) explains what a pack is and where its files go.

### Say hello to everyone who joins

An add-on runs for as long as its pack is on. This one greets players:

```lua
addons.register{
  id = "greeter",
  name = "Greeter",
  start = function()
    for _, p in ipairs(players.all()) do log.info("here: " .. p.name) end
    events.on("player_joined", function(p)
      notify.banner(nil, "Hi " .. p.name .. "!")
    end)
    events.on("player_left", function(p) log.info(p.name .. " left") end)
    events.on("world_unloading", function() log.info("bye") end)
  end,
}
```

From the [WobblyScript README, "Add-ons and game modes"](https://github.com/Wobbly-CWAN/WobblyScript#add-ons-and-game-modes). The README's examples are run by the project's own tests, so they stay right.

### A countdown

A task is a function that can wait without stopping the game:

```lua
addons.register{ id = "countdown", start = function()
  task.spawn(function()
    for i = 3, 1, -1 do
      notify.banner(nil, tostring(i))
      wait(1)
    end
    log.info("go")
  end)
end }
```

Banners go out at most one every 4 seconds, so players see these numbers about 4 seconds apart. The log line comes after 3. For a countdown players can follow, use `wait(4)`, or one banner that says how long is left.

<!-- preview: v1-countdown.mp4 -->

From the [README, "Tasks"](https://github.com/Wobbly-CWAN/WobblyScript#tasks). The section after it shows [commands](https://github.com/Wobbly-CWAN/WobblyScript#commands) players can type.

### A whole game: Tag

Tag is a full game mode in two files. The rules that need no game sit in a file of their own, such as how many players are "it":

```lua
function rules.it_count(n)
  if n >= 13 then return 3 end
  if n >= 7 then return 2 end
  return 1
end
```

The other file runs the rounds: it colours players, takes outfits off and puts them back, keeps score, and reads the host's settings.

- [Packs/tag/shared/rules.lua](https://github.com/Wobbly-CWAN/WobblyScript/blob/v1.0.1/Packs/tag/shared/rules.lua): the rules
- [Packs/tag/server/main.lua](https://github.com/Wobbly-CWAN/WobblyScript/blob/v1.0.1/Packs/tag/server/main.lua): the game
- [Packs/tag/wobblyscript.json](https://github.com/Wobbly-CWAN/WobblyScript/blob/v1.0.1/Packs/tag/wobblyscript.json): the description file, with four settings

Have an example worth showing? [Tell us in Discussions](https://github.com/orgs/Wobbly-CWAN/discussions).
