---
title: Saving in a C# mod
---

# Saving in a C# mod

Where you keep something depends on who it belongs to: this PC, or one world. In an online game it also depends on who is hosting.

## Which call to use

| What you save | Use | A player who joined someone's game |
|---|---|---|
| A setting for this PC, in every world | [`BindConfig`](xref:ModdingToolkit.ToolkitMod.BindConfig*) | Has their own |
| A setting for one world | [`WorldConfig`](xref:ModdingToolkit.WorldConfig) | Reads the host's. What they set is ignored |
| More text for one world, such as a list | [`ModWorldStore`](xref:ModdingToolkit.ModWorldStore) | Nothing is loaded, and `Save` returns `false` |
| Something of a guest's own, for one world | There's no call for this yet | Keep it in memory, or in a setting for this PC |

A setting can be on/off, a number, text or an enum. For a place, use three number settings.

The examples below go into the class in `Plugin.cs`, the one from [Make your first mod](getting-started.md). They need `using BepInEx.Configuration;` and `using ModdingToolkit;` at the top of the file.

## A setting for this PC

```csharp
private ConfigEntry<bool> _showText;

private void Awake()
{
    _showText = BindConfig("General", "ShowText", true, "Show the text on screen.");
}
```

Read and change it with `_showText.Value`. It's kept in `BepInEx/config/`, in a file named after your mod's GUID.

## A setting for one world

```csharp
private WorldConfigFile _world;
private WorldSetting<int> _best;

private void Awake()
{
    _world = WorldConfig.For(this);
    _best = _world.Bind("Score", "Best", 0, "The best score in this world.");
}

private void KeepBest(int score)
{
    if (_world.CanEdit && score > _best.Value) _best.Value = score;
}
```

Each world has its own value. It's stored in that world's save folder, so deleting or backing up the world takes it along. [`CanEdit`](xref:ModdingToolkit.WorldConfigFile.CanEdit) is `true` when a world is loaded and this PC is the host, or you play without others. In the game's empty world it's `false`.

## More text for one world

For a list or anything else that doesn't fit in one setting, ask for a text file of your own:

```csharp
private ModWorldStore _notes;

private void Awake()
{
    _notes = ModWorldStore.For(this, MyPluginInfo.PLUGIN_GUID + ".notes.txt", CheckNotes);
}

private static ModWorldStoreVerdict CheckNotes(string text)
{
    if (text.StartsWith("notes 1\n")) return ModWorldStoreVerdict.Good;
    // A later version of this mod wrote it: leave the file alone.
    if (text.StartsWith("notes ")) return ModWorldStoreVerdict.Newer;
    return ModWorldStoreVerdict.Damaged;
}

private void SaveNotes(string notes)
{
    if (_notes.CanSave) _notes.Save("notes 1\n" + notes);
}

private string ReadNotes() =>
    _notes.IsLoaded && _notes.Text != null ? _notes.Text.Substring("notes 1\n".Length) : "";
```

- Ask for the store once, when your mod starts. The file name has to begin with your mod's GUID and a dot.
- The check function tells the toolkit whether a text is in one piece. Here the first line says which version of the mod's format follows. A damaged file is set aside and the newest good backup is used.
- [`Save`](xref:ModdingToolkit.ModWorldStore.Save*) writes the file about two seconds later, and keeps backups.
- The file loads on the island and in Space, which share it.

Map Overlay keeps what players build with Build Mode this way. Its file is described in the [map file format](https://github.com/Wobbly-CWAN/MapOverlay/blob/main/docs/map-format.md), for people who want to read or make such files.

## When it isn't saved

| Situation | World setting | World text |
|---|---|---|
| No world is loaded | Not stored. There's no error; the log gets one warning per setting | `Save` returns `false` |
| You joined someone's game | You read the host's value. What you set is ignored | Nothing is loaded, and `Save` returns `false` |
| The host doesn't have your mod | It has its default value | Nothing is loaded |
| You're in the game's [empty world](game-modes.md#what-isnt-saved) | You read the island's value. What you set is ignored, unless the setting allows changes there | Nothing is loaded, and `Save` returns `false` |

Check [`CanEdit`](xref:ModdingToolkit.WorldConfigFile.CanEdit) before you set a world setting, and [`CanSave`](xref:ModdingToolkit.ModWorldStore.CanSave) before you save text. A setting for this PC, made with `BindConfig`, is saved in every one of these situations.
