---
title: C# examples
---

<a id="examples"></a>

# C# examples

Real code from mods you can install today. Each piece that names its source is a few lines out of a public repo, with a link to the whole file at the release it came from. The ones that name no source are short examples of their own.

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

### A key for a command

Your mod doesn't need a key of its own for everything. Add a console command:

```csharp
ModConsole.Add(this, "hello", "hello: says hello.",
    call => ModNotify.Show(this, call.Player, ModNotifyPlace.Feed, "Hello!"));
```

The player opens the console with F6 and types `hello`. To put it on a key:

```
bind K hello
```

<figure class="cwan-preview"><img src="previews/g07-console-bind.jpg" alt="The console listing commands and what they do, with bind K hello typed on the input line." width="960" height="178" loading="lazy"></figure>

`bind K` shows what K does, `unbind K` takes it off, and `binds` lists them all. They stay after a restart.

- **Which keys:** Unity's key names, such as `K`, `F7`, `5` or `Keypad5`, with `ctrl+`, `shift+` and `alt+` in front, in that order. Esc, F2, F3 and F6 are refused, and so is Ctrl, Shift or Alt alone.
- **When it does nothing:** outside a world, while you type, and while a menu or a toolkit window is open. In the game's own shop, wardrobe and map screens it still works.
- **Taken keys:** `bind` tells you when the game uses the key too, and then both happen. It also finds most mods' key settings, but not one stored as a `KeyCode`, like the H in the template.
- In split screen it acts for player 1, unless the line ends with `p2`, `p3` or `p4`.

**Handle the key yourself,** as the template does, when the key is a main part of your mod and has to work for someone who never opens the console, when you need to know how long it's held, or when it should have a row on your settings page.

### Keys on the screen

Show which keys work right now, at the bottom of one player's view:

```csharp
private static readonly ModHint[] Hints =
{
    new ModHint(KeyCode.G, "Drop"),
    new ModHint(KeyCode.T, ModFlyButton.Use, "Throw"),
};

private void Update()
{
    foreach (ModPlayer player in Net.LocalPlayers)
    {
        if (ModWorld.IsFreeRoam) ModHints.Set(this, player, "Carrying a crate", Hints, false);
        else ModHints.Clear(this, player);
    }
}
```

- **The picture** is the game's own for that key. A key the game has no picture of shows as a square with its name.
- **On a controller,** the first hint is left out, because a controller has no G. The second names a controller button as well and shows that one instead.
- **It only shows them.** Your mod still has to react to the key and the button itself.
- There's one line per player, and the last mod to call `Set` wins. Call [`Clear`](xref:ModdingToolkit.ModHints.Clear*) when the keys stop working.

Hints for any key need toolkit 0.8.0 or newer. Reference: [ModHint](xref:ModdingToolkit.ModHint), [ModHints](xref:ModdingToolkit.ModHints).

### A window full of pictures

For a long list of things to pick from, such as paints or furniture, open a window of your own. This one is nearly as high as the screen, with a grid of pictures, buttons beside it, and a strip below it where the game stays in view:

```csharp
private string _paint = "Red";

private void OpenPaints(ModPlayer player)
{
    var paints = new List<MenuListItem>();
    foreach (string name in new[] { "Red", "Green", "Blue" })
        paints.Add(new MenuListItem(name) { Icon = ModIcon.FromFile(typeof(Plugin).Assembly, name + ".png") });

    ModUI.OpenWindow(this, player, "Paints", page =>
    {
        page.AddIconGrid(paints, item => _paint = item.Label, new MenuIconGridOptions { MostColumns = 8, RestText = "Pick a paint" });
        page.AddSide(new MenuSideOptions { Label = "More", Name = _paint }, side =>
        {
            side.AddHeader("This paint");
            side.AddButton("Paint the car", () => Log.LogInfo("Painting it " + _paint));
        });
    }, null, new ModWindowOptions { Size = ModWindowSize.ExtraWide, FreeBottom = 0.2f });
}
```

- **[`AddSide`](xref:ModdingToolkit.MenuPage.AddSide*)** puts rows in a panel beside the grid. In split screen there's no room for it, so they get a page of their own, and the row that opens it is called `Label`. Buttons, headers, notes, colour squares and small buttons (`AddChips`) can go there. Sliders and switches can't.
- **[`FreeBottom`](xref:ModdingToolkit.ModWindowOptions.FreeBottom)** is the part of the screen's height that stays free below the window, here a fifth. The most is 0.35.
- **[`MostColumns`](xref:ModdingToolkit.MenuIconGridOptions.MostColumns)** lets the grid make its pictures smaller to fit more on a line.
- The window works with a mouse, keys and a controller. It opens for one player on this PC, and only in a loaded world.

These three need toolkit 0.8.0 or newer. `FreeBottom` and `MostColumns` only count in an `ExtraWide` window. For a short list, leave the options out: you get a normal window with the same rows as the in-game menu. Reference: [ModUI.OpenWindow](xref:ModdingToolkit.ModUI.OpenWindow*), [ModWindowOptions](xref:ModdingToolkit.ModWindowOptions), [MenuPage](xref:ModdingToolkit.MenuPage).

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

From [HostTools/Cap.cs](https://github.com/Wobbly-CWAN/HostTools/blob/v0.2.0/HostTools/Cap.cs), Host Tools 0.2.0. Reference: [ModPatches](xref:ModdingToolkit.ModPatches). The toolkit's README has [more on patch groups](https://github.com/Wobbly-CWAN/ModdingToolkit#game-updates-worlds-and-players). `g` is a [PatchGroup](xref:ModdingToolkit.PatchGroup), and [ModSafe.Run](xref:ModdingToolkit.ModSafe.Run*) keeps an error in your code away from the game. A prefix is a patch that runs before the game's method; [Patching](patching.md) says more. If yours does nothing, see [A patch doesn't run](debugging.md#a-patch-doesnt-run).

### Whole mods to read

- [The template](https://github.com/Wobbly-CWAN/mod-template/blob/main/ExampleMod/Plugin.cs): one commented file with a key, a setting, a message on screen and a small patch.
- [Easy Buttons](https://github.com/Wobbly-CWAN/EasyButtons/tree/v1.2.0/EasyButtons): five files. Small enough to read in one sitting.
- [Every mod of ours](mods/index.md), with links to the source.

## Lua scripts

The Lua examples are on the pages about [Lua scripts](lua-scripts.md).

| Example | Page |
|---|---|
| <a id="say-hello-to-everyone-who-joins"></a>Say hello to everyone who joins | [Your first Lua script](lua-first-script.md#say-something) |
| <a id="a-countdown"></a>A countdown | [Events, timers and waiting](lua-events-and-tasks.md#wait) |
| <a id="a-whole-game-tag"></a>A whole game: Tag | [A whole game: Tag](lua-mode-tag.md) |

Have an example worth showing? [Tell us in Discussions](https://github.com/orgs/Wobbly-CWAN/discussions).
