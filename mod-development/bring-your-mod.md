---
title: Bring your mod to CWAN
---

# Bring your mod to CWAN

You have a Wobbly Life mod that works. You can list it without changing any code. There are two further steps if you want more, and you can stop after any of them.

| Step | What changes | What you get |
|---|---|---|
| 1. List it as it is | One short text file | One-click install and updates on Steam, with BepInEx installed for the player |
| 2. Add a settings page | A few lines | Your settings in the game's own menu |
| 3. Move to the toolkit | The project file and part of the code | One project that builds for Steam and Game Pass |

This page is for mods made for BepInEx 5, the version used on Steam. Your repo, license and downloads stay yours; [For mod authors](for-authors.md) has the rules.

## 1. List it as it is

### Your release

CWAN needs two things from it:

- **A zip.** A bare `.dll` doesn't work, so put it in one. Never include the game's own DLLs.
- **A version in the tag**, such as `v1.2.0`. If you reuse a tag like `latest`, CWAN can't tell that something is new.

### Your entry

The catalog entry is a small text file called a `.netkan`. This is a full one for a mod on GitHub. The file name and the `identifier` must match, so it's `MyMod.netkan`:

```yaml
identifier: MyMod
name: My Mod
abstract: One line about what your mod does.
author: YOUR NAME
license: MIT
game_version: any
tags:
  - plugin
resources:
  homepage: https://github.com/YOUR-GITHUB-NAME/YOUR-REPO
  repository: https://github.com/YOUR-GITHUB-NAME/YOUR-REPO
  bugtracker: https://github.com/YOUR-GITHUB-NAME/YOUR-REPO/issues
$kref: '#/ckan/github/YOUR-GITHUB-NAME/YOUR-REPO'
x_netkan_version_edit:
  find: '^v'
  replace: ''
  strict: false
x_cwan_network: local
depends:
  - name: BepInEx
install:
  - find: MyMod
    install_to: BepInEx/plugins
```

What you may need to change:

- **`abstract`**: put it in quotes if it contains a colon.
- **`license`**: `restricted` if all rights are reserved.
- **`game_version`**: leave `any` unless you know the mod breaks on some versions. Then use `game_version_min` and `game_version_max` instead.
- **`$kref`** says where your releases are. If a release has more than one zip, say which to take: `'#/ckan/github/YOUR-GITHUB-NAME/YOUR-REPO/asset_match/MyMod-[0-9][^/]*\.zip$'`.
- **`x_cwan_network`** says who has to install the mod for an online game. It can be used online with any of the three values. `local`: you can use it in online games too, and your friends don't need it. They don't notice it, because it only changes your own game. `host`: the host needs it, the friends who join don't. `everyone`: every player needs it.
- **`install`** depends on your zip:

| In the zip | Write |
|---|---|
| `MyMod/MyMod.dll`, or `plugins/MyMod/MyMod.dll` | `find: MyMod`, as above. The whole folder is installed |
| `MyMod.dll` with no folder | `find: MyMod.dll` and, on the next line, `find_matches_files: true` |
| BepInEx bundled with your mod | One of the two above, for your part only. CWAN installs BepInEx itself |

<a id="try-it-in-a-cwan-copy"></a>

### Try it in a CWAN instance

A mod made for BepInEx 5 only runs in the Steam game. With PC Game Pass alone, do [step 3](#3-move-to-the-toolkit-and-build-for-both-editions) first and try your Game Pass build.

On Steam, CWAN makes a modded instance, a separate copy of the game for mods. ModdingToolkit is always in it, even if your mod doesn't use it, so check three things:

- **Keys.** The toolkit uses F2 and Tab for its mods menu, F3 for a debug screen and F6 for a console. If your mod uses one of those, both react.
- **Saves.** An instance has its own saves. Files your mod writes elsewhere in the game's save folder, and Unity's `PlayerPrefs`, are still shared with the unmodded game.
- **`Update` and `OnGUI`.** The game normally destroys the object BepInEx's plugins live on, so their `Update` and `OnGUI` stop running unless `HideManagerGameObject` is switched on in `BepInEx/config/BepInEx.cfg`. The toolkit prevents that. Your CWAN players don't need the setting.

### Send it

Open a pull request in [CWAN-NetKAN](https://github.com/Wobbly-CWAN/CWAN-NetKAN) that adds your file under `NetKAN/`. A check downloads your release and tests the entry. On your first pull request the check waits until we start it, so a pause is normal. After the merge, a bot looks for new releases once a day.

### Only on Thunderstore or Nexus?

A direct link to one Thunderstore version works, but then every update needs a pull request. Nexus downloads need a login, so CWAN can't fetch them. In both cases, put the same zip on a GitHub release as well. Your existing page stays as it is.

## 2. Add a settings page

If your mod uses [`Config.Bind`](https://docs.bepinex.dev/articles/dev_guide/plugin_tutorial/4_configuration.html), a few lines put those settings in the game, under **Mods** in the main menu and the pause menu. Your class stays a normal [`BaseUnityPlugin`](https://docs.bepinex.dev/articles/dev_guide/plugin_tutorial/2_plugin_start.html).

Add the toolkit to your project file:

```xml
<PackageReference Include="WobblyCWAN.ModdingToolkit" Version="0.9.0" />
```

Use the newest [toolkit release](https://github.com/Wobbly-CWAN/ModdingToolkit/releases/latest). The number is the lowest version your mod accepts. When you raise it, change it in each of these places:

- `PackageReference` in the project file
- `BepInDependency` in your code
- `min_version` in your `.netkan`
- after step 3, `ToolkitVersion` in the project file instead of the first two

`TargetFramework` has to be `net472`, and `UnityEngine.Modules`, if you have it, version `2022.3.62`; with older ones the build fails. The project also needs BepInEx's package feed, `https://nuget.bepinex.dev/v3/index.json`, in a `NuGet.Config` next to your project; [the template's](https://github.com/Wobbly-CWAN/mod-template/blob/main/NuGet.Config) has it. Then, in the code:

```csharp
[BepInPlugin("you.mymod", "My Mod", "1.2.0")]
[BepInDependency("cwan.moddingtoolkit", "0.9.0")]
public class Plugin : BaseUnityPlugin
{
    void Awake()
    {
        Config.Bind("Camera", "Speed", 2f,
            new ConfigDescription("Camera speed", new AcceptableValueRange<float>(0.5f, 10f)));
        ModdingToolkit.ModSettings.AddConfig(this, "My Mod");
    }
}
```

[`ModSettings.AddConfig`](xref:ModdingToolkit.ModSettings.AddConfig*) builds a settings page from what you made with `Config.Bind`. On/off settings, enums, value lists, and `int` or `float` numbers with a range each get a row. Other number types, numbers without a range, text and `KeyboardShortcut` keys don't.

Add the toolkit to your entry too:

```yaml
depends:
  - name: BepInEx
  - name: ModdingToolkit
    min_version: 0.9.0
```

Two things to know. The build now puts a `ModdingToolkit.dll` next to yours: leave it out of your zip. And your mod no longer loads without the toolkit. CWAN players always have it. Anyone who installs by hand has to [download it](https://github.com/Wobbly-CWAN/ModdingToolkit/releases/latest) as well: `ModdingToolkit-<version>.zip` for Steam, not the one with `IL2CPP` in its name.

## 3. Move to the toolkit and build for both editions

The Steam game runs normal .NET code (Mono) with BepInEx 5. The Game Pass game is compiled to native code, [a system called IL2CPP](steam-and-game-pass.md#two-games-that-look-the-same), and uses BepInEx 6. A mod built for one doesn't load in the other. This step gives you one project for both.

### The project file

Replace the whole file with this, keeping your own values:

```xml
<Project Sdk="WobblyCWAN.Sdk/0.2.0">
  <PropertyGroup>
    <AssemblyName>MyMod</AssemblyName>
    <Product>My Mod</Product>
    <Version>1.3.0</Version>
    <BepInExPluginGuid>you.mymod</BepInExPluginGuid>
    <ToolkitVersion>0.9.0</ToolkitVersion>
  </PropertyGroup>
  <ItemGroup>
    <GameReference Include="Game;HawkNetworking" />
  </ItemGroup>
</Project>
```

- Keep the plugin GUID you already have. Players' settings files are named after it.
- If the `namespace` in your code differs from the project file's name, add `<RootNamespace>Your.Namespace</RootNamespace>` under `Version`. Otherwise the build says that `MyPluginInfo` has no `TOOLKIT_MIN`. [What the SDK does](https://github.com/Wobbly-CWAN/WobblyCWAN.Sdk#what-the-sdk-does) explains both.
- `GameReference` lists the game DLLs you use. If one is missing, the compiler error names it.
- Copy [`NuGet.Config`](https://github.com/Wobbly-CWAN/mod-template/blob/main/NuGet.Config) from the template, and delete your old `bin` and `obj` folders.

### The plugin class

Add `using ModdingToolkit;` at the top, and change the class to this:

```csharp
[BepInPlugin(MyPluginInfo.PLUGIN_GUID, MyPluginInfo.PLUGIN_NAME, MyPluginInfo.PLUGIN_VERSION)]
[BepInDependency(ModdingToolkitPlugin.PluginGuid, MyPluginInfo.TOOLKIT_MIN)]
[ModNetwork(NetworkSide.Local)]
public class Plugin : ToolkitMod
```

[`[ModNetwork]`](xref:ModdingToolkit.ModNetworkAttribute) says the same as `x_cwan_network` in your entry. [`NetworkSide`](xref:ModdingToolkit.NetworkSide) has the same three values, and a mod can be used online with any of them. `Local`: your friends don't need it and don't notice it, because it only changes your own game. `Host`: the host needs it, the friends who join don't. `Everyone`: every player needs it.

[`ToolkitMod`](xref:ModdingToolkit.ToolkitMod) applies all your [`[HarmonyPatch]`](https://harmony.pardeike.net/articles/annotations.html) classes when the mod loads, before your `Awake`. Remove your own `PatchAll` call, or every patch runs twice. If one patch fails, they're all taken out again, so the mod never runs half-patched. If your patches need something from `Awake` first, such as a setting, keep your call and switch the automatic one off with [`AutoPatch`](xref:ModdingToolkit.ToolkitMod.AutoPatch): add `protected override bool AutoPatch => false;`.

### Build it

Run `dotnet build -c Release`. The Steam build goes to `bin/Release/net472` and the Game Pass one to `bin/Release/net6.0`. If Game Pass is too much for now, put `<Editions>Steam</Editions>` in the project file and come back to it later.

To try it, close the game and run the command for your edition. It builds the mod and copies it to the right folder in [your instance](getting-started.md#1-make-a-modded-instance-of-the-game).

Steam:

```
dotnet build MyMod.csproj -c Release -t:Deploy -p:Edition=Steam -p:GameDir="C:\path\to\your\instance"
```

PC Game Pass:

```
dotnet build MyMod.csproj -c Release -t:Deploy -p:Edition=GamePass -p:GameDir="C:\XboxGames\Wobbly Life\Content"
```

Some code builds for Game Pass and then fails there. The build warns about many of these cases, not all, and [each warning is explained](https://github.com/Wobbly-CWAN/WobblyCWAN.Sdk#analyzer). The most common ones:

- **Your own components.** `gameObject.AddComponent<MyThing>()` gives no warning and fails on Game Pass. Write [`ModInterop.AddComponent<MyThing>(gameObject)`](xref:ModdingToolkit.ModInterop.AddComponent*), which works on both. [Why, with an example](steam-and-game-pass.md#adding-a-component-of-your-own).
- **The game's private fields looked up by name** (`AccessTools.Field`, `Traverse`, or a `___field` parameter in a patch). Write `thing.field` instead: the build makes private members reachable. [Why, with an example](steam-and-game-pass.md#looking-up-a-game-field-by-its-name).
- **Transpilers.** On Game Pass there are no instructions left to rewrite. Use a prefix or a postfix, which patch the whole method. [What each is, with an example](steam-and-game-pass.md#transpilers).
- **Your own windows drawn in `OnGUI`.** This one stops the Game Pass build with an error: `GUILayout.Window` and `GUI.Window` don't accept your method there. The toolkit's in-game menu takes the same code on both. [Why, with an example](steam-and-game-pass.md#windows-drawn-with-guilayoutwindow).

### Release it

Copy [`build.yml`](https://github.com/Wobbly-CWAN/mod-template/blob/main/.github/workflows/build.yml) from the template to `.github/workflows/` and change three things:

- Delete both blocks that run from `template-only:start` to `template-only:end`. The second one stops every release with an error.
- Put your mod's name everywhere it says `ExampleMod`.
- After `project:`, write the path to your project file. If it's in the repo's root, that's just `MyMod.csproj`.

Keep a copy of your entry in the repo's root as `MyMod.netkan`, because the release build checks it. It must list ModdingToolkit under `depends`, as in step 2, with a `min_version` equal to `ToolkitVersion` in the project.

Pushing a tag such as `v1.3.0` then makes a release with two zips: `MyMod-1.3.0.zip` for Steam and `MyMod-IL2CPP-1.3.0.zip` for Game Pass. In your entry, use the longer `$kref` with `asset_match`, so Steam players get the Steam zip.

### Getting listed for Game Pass

A mod is offered on Game Pass after somebody has tried its Game Pass zip in the game. [Publish your mod](publishing.md#getting-listed-for-game-pass) explains how that goes.

## Will toolkit updates break my mod?

It can happen. The toolkit hasn't reached version 1.0, and until then a released part of it can still change. The [changelog](https://github.com/Wobbly-CWAN/ModdingToolkit/blob/main/CHANGELOG.md) then names the change and what to use instead, and a mod that uses that part needs an update. Your mod names a minimum version of the toolkit, never a maximum.

## Getting help

Ask the people who make mods in [our Discussions on GitHub](https://github.com/orgs/Wobbly-CWAN/discussions), about listing or about code. If you'd like help with step 2 or 3, tell us there what your mod does and where it gets hard. CWAN is a hobby project, so we can't say how fast we answer.
