---
title: Shaders and bundles
---

# Shaders and bundles

A shader says how an object is drawn. This page takes one of your own from Unity to a striped ball in the game. The same way works for materials and models.

Shaders have to be compiled in the Unity editor first. Your own pictures and sounds don't need Unity: see [Your own pictures and sounds](pictures-and-sounds.md).

You need a mod that runs, such as the one from [Make your first mod](getting-started.md). This page says `HelloWobbly` where your mod's name goes.

<figure class="dia">
<svg viewBox="0 0 360 338" role="img" aria-label="Four steps: a shader and a material go into Unity, Unity builds a bundle, the bundle goes into your mod's DLL, and the game loads it from there.">
<rect class="b" x="10" y="10" width="340" height="60" rx="10"/>
<text x="24" y="35">Shader and material</text><text class="s" x="24" y="56">You make them in a Unity project</text>
<path class="l" d="M180 70V84"/><path class="a" d="M180 95l-7-11h14z"/>
<rect class="b" x="10" y="96" width="340" height="60" rx="10"/>
<text x="24" y="121">The bundle</text><text class="s" x="24" y="142">One file that Unity builds from them</text>
<path class="l" d="M180 156V170"/><path class="a" d="M180 181l-7-11h14z"/>
<rect class="b" x="10" y="182" width="340" height="60" rx="10"/>
<text x="24" y="207">Your mod's DLL</text><text class="s" x="24" y="228">Holds the bundle and your code</text>
<path class="l" d="M180 242V256"/><path class="a" d="M180 267l-7-11h14z"/>
<rect class="hi" x="10" y="268" width="340" height="60" rx="10"/>
<text x="24" y="293">The game</text><text class="s" x="24" y="314">Your code loads the bundle and uses it</text>
</svg>
</figure>

## Which Unity version?

Use the version the game was made with:

| Game version | Unity version |
|---|---|
| 1.1 and 1.2, Steam | **2022.3.62f2** |
| 1.2, PC Game Pass | **2022.3.62f2** |
| 0.9.6.5 and 1.0.0.3, Steam | 2020.3.44f1 |

After a game update, check it yourself. In the game's folder on Windows, right-click `UnityPlayer.dll`, choose **Properties > Details** and read the product version. From a mod, log [`Application.unityVersion`](https://docs.unity3d.com/2022.3/Documentation/ScriptReference/Application-unityVersion.html).

How strict is this?

- **Built with a newer Unity than the game's:** it doesn't load. We gave a bundle from Unity 6 to 2022.3.62f2, and Unity refused it.
- **Built with an older one:** it often loads. Unity [says such bundles are usually compatible](https://docs.unity3d.com/6000.3/Documentation/Manual/AssetBundlesIntro.html), and bundles made for game 1.0.0.3 did load in 2022.3.62f2 when we tried. Loading isn't the same as looking right, though, and we haven't checked how old shaders draw in the newer game.

So build with the exact version. It's the only combination we have tried in the game. If your mod supports old and new game versions, build [one bundle for each](#one-bundle-per-unity-version).

## Install Unity

1. Install [Unity Hub](https://unity.com/download), sign in with a Unity account, and get a Personal license when it asks.
2. Open the page of [2022.3.62f2](https://unity.com/releases/editor/whats-new/2022.3.62f2) and choose **Install**. It opens the Hub with the right version. For the older game versions it's [2020.3.44f1](https://unity.com/releases/editor/whats-new/2020.3.44f1). All other versions are in the [download archive](https://unity.com/releases/editor/archive).
3. Choose the modules. **On Linux, tick Windows Build Support (Mono).** The game is a Windows program, also when you play it on Linux. On Windows this part is already in the editor. You need none of the others.

| | Download | On disk |
|---|---|---|
| 2022.3.62f2 on Windows | 3.7 GB | 6.5 GB |
| 2022.3.62f2 on Linux, with Windows Build Support | 4.3 GB | 7.9 GB |
| 2020.3.44f1 on Windows | 2.8 GB | 5.3 GB |

**The license.** Unity Personal is free for people and organisations below a limit of 200,000 US dollars in twelve months. [Unity's terms](https://unity.com/legal/editor-terms-of-service/software) say what counts towards it. Read Unity's terms yourself if you plan to earn money with your mod.

## Make the project

In the Hub, choose **New project**, pick version 2022.3.62f2 and the template **3D (Built-in Render Pipeline)**, sometimes listed as "3D Core". Don't pick URP or HDRP. Wobbly Life uses Unity's [built-in render pipeline](https://docs.unity3d.com/2022.3/Documentation/Manual/built-in-render-pipeline.html), and shaders for the other two don't work in it.

This project is only for building bundles. Your mod's code stays where it is.

### The shader

Make a folder `HelloShader` inside `Assets`, and in it a file `Stripes.shader`:

```c
Shader "HelloShader/Stripes"
{
    Properties
    {
        _ColorA ("First colour", Color) = (1, 0.45, 0.1, 1)
        _ColorB ("Second colour", Color) = (0.1, 0.3, 0.9, 1)
        _Width ("Stripe width (m)", Float) = 0.25
        _Speed ("Speed (m per second)", Float) = 0.2
    }
    SubShader
    {
        Tags { "RenderType" = "Opaque" }

        CGPROGRAM
        #pragma surface surf Standard fullforwardshadows addshadow
        #pragma target 3.0

        fixed4 _ColorA, _ColorB;
        float _Width, _Speed;

        struct Input { float3 worldPos; };

        void surf (Input IN, inout SurfaceOutputStandard o)
        {
            float s = (IN.worldPos.y + _Time.y * _Speed) / max(_Width, 0.01);
            o.Albedo = frac(s * 0.5) < 0.5 ? _ColorA.rgb : _ColorB.rgb;
            o.Smoothness = 0.2;
        }
        ENDCG
    }
}
```

It's a [surface shader](https://docs.unity3d.com/2022.3/Documentation/Manual/SL-SurfaceShaders.html). You write the colour, and Unity adds light, shadows and fog. That matters here: depending on the graphics card, the game draws in one of two ways, called forward and deferred, and a surface shader like this one has code for both.

### The material

A shader says how to draw. A [material](https://docs.unity3d.com/2022.3/Documentation/Manual/Materials.html) is a shader together with its settings, such as the two colours. Right-click the shader in Unity's Project window and choose **Create > Material**. Name it `Stripes` and leave it in the same folder.

### The build script

An AssetBundle is a file with Unity assets that a running game can load. Make a folder `Editor` inside `Assets`, and in it `BuildBundle.cs`:

```csharp
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;

public static class BuildBundle
{
    const string SourceFolder = "Assets/HelloShader";
    const string OutputFolder = "Bundles";

    [MenuItem("Tools/Build mod bundle")]
    public static void Build()
    {
        // The game's own settings: gamma colours, 64-bit Windows, Direct3D 11.
        PlayerSettings.colorSpace = ColorSpace.Gamma;
        PlayerSettings.SetUseDefaultGraphicsAPIs(BuildTarget.StandaloneWindows64, false);
        PlayerSettings.SetGraphicsAPIs(BuildTarget.StandaloneWindows64, new[] { GraphicsDeviceType.Direct3D11 });

        // Keep the shader's fog versions. Without this Unity leaves them out, because the project has no scene with fog.
        var graphics = new SerializedObject(GraphicsSettings.GetGraphicsSettings());
        graphics.FindProperty("m_FogStripping").intValue = 1;      // 1 is "Custom"
        graphics.FindProperty("m_FogKeepLinear").boolValue = true;
        graphics.FindProperty("m_FogKeepExp").boolValue = true;
        graphics.FindProperty("m_FogKeepExp2").boolValue = false;
        graphics.ApplyModifiedPropertiesWithoutUndo();

        // Every shader, material and prefab in the folder goes into the bundle.
        string[] assets = Directory.GetFiles(SourceFolder)
            .Where(f => f.EndsWith(".shader") || f.EndsWith(".mat") || f.EndsWith(".prefab"))
            .Select(f => f.Replace('\\', '/')).ToArray();

        // The Unity version is part of the name, so bundles for two versions can sit side by side.
        string name = "helloshader-" + Application.unityVersion;
        Directory.CreateDirectory(OutputFolder);
        var build = new AssetBundleBuild { assetBundleName = name, assetNames = assets };
        AssetBundleManifest manifest = BuildPipeline.BuildAssetBundles(OutputFolder, new[] { build },
            BuildAssetBundleOptions.ChunkBasedCompression | BuildAssetBundleOptions.StrictMode
                | BuildAssetBundleOptions.ForceRebuildAssetBundle,
            BuildTarget.StandaloneWindows64);

        if (manifest == null)
        {
            Debug.LogError("Bundle build failed. The errors above say why.");
            if (Application.isBatchMode) EditorApplication.Exit(1);
            return;
        }
        Debug.Log("Built " + OutputFolder + "/" + name + " from " + string.Join(", ", assets));
    }
}
```

What the settings are for:

- **Gamma.** The game calculates colours in [gamma space](https://docs.unity3d.com/2022.3/Documentation/Manual/LinearLighting.html). Set to linear, your colours come out different from what you see in the editor.
- **Direct3D 11** is what the game uses on Windows. On Linux, Proton translates Direct3D 11 to Vulkan, so the same bundle works there. The bundles of Graphics Overhaul are built like this on Linux and run in the game under Proton. You don't need a Vulkan or Linux version.
- **Fog.** See [Versions of a shader](#versions-of-a-shader).
- **`ForceRebuildAssetBundle`** builds everything again each time. Without it, our test kept the old file after we changed the fog setting.

### Build it

In Unity's menu, choose **Tools > Build mod bundle**. The Console says `Built Bundles/helloshader-2022.3.62f2 from ...`. The file is in the folder `Bundles`, next to `Assets`. It's about 40 KB. The files around it, such as the `.manifest`, aren't needed in your mod.

You can also build without opening the editor. Close it first, because a project can only be open once.

Windows:

```
"C:\Program Files\Unity\Hub\Editor\2022.3.62f2\Editor\Unity.exe" -batchmode -nographics -quit -projectPath "C:\path\to\project" -buildTarget Win64 -executeMethod BuildBundle.Build -logFile build.log
```

Linux:

```
~/Unity/Hub/Editor/2022.3.62f2/Editor/Unity -batchmode -nographics -quit -projectPath ~/path/to/project -buildTarget Win64 -executeMethod BuildBundle.Build -logFile build.log
```

On our PC the first build took 24 seconds and later ones about 7. Nothing is printed while it works. Look in `build.log` for `Built` or `error`.

Graphics Overhaul does the same with [a script](https://github.com/Wobbly-CWAN/GraphicsOverhaul/blob/v0.1.1/tools/build-shaders.sh) and [a small project](https://github.com/Wobbly-CWAN/GraphicsOverhaul/tree/v0.1.1/ShaderBuild) in its repo. The finished bundle is committed too, because the release build on GitHub has no Unity.

## Load it in your mod

Make a folder `Shaders` next to your `.csproj` and copy the bundle into it. Then add this to the project file:

```xml
<ItemGroup>
  <EmbeddedResource Include="Shaders/helloshader-2022.3.62f2" LogicalName="helloshader-2022.3.62f2" />
</ItemGroup>
```

This puts the bundle inside your DLL, so it can't get lost on the way to a player. `LogicalName` is the name your code asks for.

The new class writes to the log with `Plugin.L`, which needs [a property and one line in `Awake`](inspecting.md#two-things-your-project-needs). Then start it at the end of `Awake`:

```csharp
HelloShader.Init(this);
```

And a new file, `HelloShader.cs`:

```csharp
using System.Collections.Generic;
using System.IO;
using ModdingToolkit;
using UnityEngine;

namespace HelloWobbly
{
    internal static class HelloShader
    {
        private static ToolkitMod _mod;
        private static AssetBundle _bundle;
        private static Material _material;

        internal static void Init(ToolkitMod mod)
        {
            _mod = mod;
            _material = LoadMaterial();
            if (_material == null) return;
            ModConsole.Add(mod, "stripes", "stripes: puts a striped ball in front of you.", call => ShowBall(call.Player));
        }

        private static Material LoadMaterial()
        {
            var log = Plugin.L;
            string name = "helloshader-" + Application.unityVersion;
            using (Stream stream = typeof(HelloShader).Assembly.GetManifestResourceStream(name))
            {
                if (stream == null) { log.LogWarning("No shaders for Unity " + Application.unityVersion + " in this mod."); return null; }
                using (var copy = new MemoryStream())
                {
                    stream.CopyTo(copy);
                    _bundle = AssetBundle.LoadFromMemory(copy.ToArray());
                }
            }
            if (_bundle == null) { log.LogWarning("The bundle " + name + " didn't load."); return null; }

            foreach (Material material in MaterialsIn(_bundle))
            {
                if (material.name != "Stripes") continue;
                log.LogInfo($"Stripes: shader {material.shader.name}, supported: {material.shader.isSupported}, graphics: {SystemInfo.graphicsDeviceType}");
                return material.shader.isSupported ? ModInterop.Keep(material) : null;
            }
            log.LogWarning("No material named Stripes in the bundle. It has: " + string.Join(", ", _bundle.GetAllAssetNames()));
            return null;
        }

        private static IEnumerable<Material> MaterialsIn(AssetBundle bundle)
        {
#if IL2CPP
            // LoadAllAssets<Material>() throws on Game Pass. Ask for the type, then cast each one.
            foreach (var asset in bundle.LoadAllAssets(Il2CppInterop.Runtime.Il2CppType.Of<Material>()))
            {
                Material material = asset.TryCast<Material>();
                if (material != null) yield return material;
            }
#else
            return bundle.LoadAllAssets<Material>();
#endif
        }

        private static void ShowBall(ModPlayer player)
        {
            if (player == null || !(player.Position is Vector3 position)) return;
            Vector3 forward = Quaternion.Euler(0f, player.Yaw ?? 0f, 0f) * Vector3.forward;

            GameObject ball = GameObject.CreatePrimitive(PrimitiveType.Sphere);
            ball.name = "HelloShader ball";
            ball.transform.position = position + forward * 4f + Vector3.up * 1.5f;
            ball.transform.localScale = Vector3.one * 2f;
            var renderer = ball.GetComponent<Renderer>();
            renderer.sharedMaterial = _material;

            // From red to green, so it never comes near the shader's blue second colour.
            var block = new MaterialPropertyBlock();
            block.SetColor("_ColorA", Random.ColorHSV(0f, 0.33f, 0.8f, 1f, 0.8f, 1f));
            renderer.SetPropertyBlock(block);
        }
    }
}
```

Build, start the game, load a world and type `stripes` in the console (F6). A ball two metres wide appears in front of you, with stripes that move down. Its second colour is always blue, and each new ball has another first colour, between red and green.

<figure class="cwan-preview"><img src="previews/b04-striped-ball.jpg" alt="A large ball with green and blue stripes floats above a street in the game, with its shadow below it." width="960" height="840" loading="lazy"></figure>

<!-- UNVERIFIED: the printed MaterialsIn and the colour range (red to green) are compiled for both editions. The same Game Pass calls worked in the try-out driver; this exact file waits for the rerun. -->

What to notice in the code:

- **It asks for the bundle by Unity version.** On a game with another version there's no such resource. The mod logs one line and leaves the command out.
- **`#if IL2CPP`** marks the lines for Game Pass. There, `LoadAllAssets<Material>()` builds without a warning and then stops with `Method unstripping failed`.
- **It checks `isSupported`** before using the shader.
- **[`ModInterop.Keep`](xref:ModdingToolkit.ModInterop.Keep*)** matters on Game Pass. When a scene loads, Unity frees assets that nothing uses, and there it can't see that your C# field still uses this one.
- **[`MaterialPropertyBlock`](https://docs.unity3d.com/2022.3/Documentation/ScriptReference/MaterialPropertyBlock.html)** changes a value for one object. All balls share one material. Reading `renderer.material` would make a copy for that object, and [you'd have to destroy that copy yourself](https://docs.unity3d.com/2022.3/Documentation/ScriptReference/Renderer-material.html).

### A file next to your DLL

For a large bundle, a separate file keeps the DLL small, and Unity reads from it only what it needs:

```csharp
string folder = Path.GetDirectoryName(Info.Location);
AssetBundle bundle = AssetBundle.LoadFromFile(Path.Combine(folder, "helloshader-" + Application.unityVersion));
```

The file then has to be in your release zip.

### Unloading

A bundle can be loaded only once at a time. A second load of the same one gives `null` and an error in the log.

- `bundle.Unload(false)` closes the bundle and keeps what you took out of it.
- `bundle.Unload(true)` also destroys everything that came from it. Objects still using it turn pink or vanish.

For a few shaders, load once when the mod starts and keep the bundle for the whole session. That's what Graphics Overhaul does. It calls `Unload(true)` only when it shuts down.

Objects like the ball belong to the world and go when it goes. Textures, meshes and materials you make in code don't, so destroy them when you're done.

## When it doesn't show up

| What you see | Likely cause |
|---|---|
| "No shaders for Unity ..." in the log | The bundle for this version isn't in the DLL, or `LogicalName` differs from the name in the code |
| "didn't load", and Unity's line `not built with the right version or build target` | Built with a newer Unity, or for another platform |
| "didn't load", and Unity says it's already loaded | It was loaded twice. Keep the first one |
| `Method unstripping failed`, on Game Pass | `LoadAllAssets<T>()` doesn't work there. Load by type, as `MaterialsIn` does |
| "No material named Stripes" | The log lists what's in the bundle. Check the folder and the file name |
| `supported: False` | No version of the shader fits. Check that Direct3D 11 was in the build script |
| **The object is pink** | The shader has an error, is missing, or was destroyed. Look for `Shader error` in `build.log`, and check that nothing called `Unload(true)` |
| The object is invisible | Look at its position and scale first, then its layer, then whether the camera is inside it |
| It's there, and it ignores fog or shadows | That version of the shader was left out: see below |
| Fine in the editor, different in the game | Colour space, or a setting that no material in the bundle uses |
| Two colours are nearly the same | The stripes are there and you can't see them. Set both colours yourself and look again |

[Find and inspect things in the game](inspecting.md) shows how to look at an object in the running game.

<a id="versions-of-a-shader"></a>

### Versions of a shader

Unity compiles one shader into many versions, called [variants](https://docs.unity3d.com/2022.3/Documentation/Manual/shader-variants.html): with and without fog, with and without shadows, and so on. To save space it [leaves out those it thinks nobody needs](https://docs.unity3d.com/2022.3/Documentation/Manual/shader-variant-stripping.html). It decides that from your project, not from the game. There are two traps:

- **Fog.** Your project has no scene with fog, so Unity drops the fog versions. In our test, the first pass of the stripes shader went from 24 variants to 8. The build script switches this off. You can also do it by hand, in **Project Settings > Graphics > Shader Stripping**.
- **`shader_feature`.** An option declared this way is only kept if a material in the build uses it. If your code switches it on later, use `multi_compile`, or add a material that has it on.

`build.log` shows the numbers for every pass, after "After built-in stripping".

## One bundle per Unity version

The build script puts Unity's version in the file name, and the loading code asks for the version that's running. So to support an older game as well:

1. Install 2020.3.44f1 and make a second project with it. Don't open the first one in another version, because Unity converts it.
2. Copy `Stripes.shader` and `BuildBundle.cs` over, make the material again, and build.
3. Add `helloshader-2020.3.44f1` to your project file with a second `EmbeddedResource` line.

The code stays the same. We haven't run this example on an old game version.

## Use what the game already has

You don't always need a shader of your own. An object with one of the game's shaders fits in with everything around it.

| Shader | Used for |
|---|---|
| `WobblyLife/Default/WobblyDiffuseTexture` | Most of the world. Its picture is called `_MainTexture`, not Unity's usual `_MainTex` |
| `WobblyLife/Default/WobblyColourTransparent` | See-through things, coloured with `_Tint` |
| `WobblyLife/Player/WobblyClothes` | Clothes |
| `Standard` | Unity's own; the game uses it for lamps, buttons and other glowing things |

<!-- UNVERIFIED: _MainTexture on WobblyLife/Default/WobblyDiffuseTexture and _Tint on WobblyLife/Default/WobblyColourTransparent. The shader names were read in the running game on both editions; these two property names were not. -->

A shader's name is the whole text, with the part before the slashes. `WobblyDiffuseTexture` alone finds nothing.

**To find the name of a shader,** ask an object that has it. This command lists the objects within 5 metres of you, each with its shader. Put it at the end of `Awake`; it needs `using System.Collections.Generic;`:

```csharp
ModConsole.Add(this, "shaders", "shaders: lists the shaders of the things within 5 m of you.", call =>
{
    if (call.Player?.Position is not Vector3 here) { call.Error("No player in the world yet"); return; }
    var lines = new HashSet<string>();
    foreach (Renderer renderer in Object.FindObjectsOfType<Renderer>())
    {
        Material material = renderer.sharedMaterial;
        if (material == null || material.shader == null) continue;
        if (Vector3.Distance(renderer.bounds.center, here) < 5f) lines.Add(renderer.name + ": " + material.shader.name);
    }
    foreach (string line in lines) call.Reply(line);
});
```

<!-- UNVERIFIED: the "shaders" command is compiled for both editions and waits for its first run in the game. -->

[`Shader.Find`](https://docs.unity3d.com/2022.3/Documentation/ScriptReference/Shader.Find.html) only finds shaders that are loaded or always included. A material that's in the world already always has its shader, so take it from there. `texture` is [a picture you loaded](pictures-and-sounds.md#pictures), and `renderer` is the `Renderer` of your object:

```csharp
foreach (Material loaded in Resources.FindObjectsOfTypeAll<Material>())
{
    if (loaded.shader == null || loaded.shader.name != "WobblyLife/Default/WobblyDiffuseTexture") continue;
    var own = new Material(loaded.shader) { name = "HelloWobbly paint" };
    own.SetTexture("_MainTexture", texture);
    renderer.sharedMaterial = own;
    return;
}
```

<!-- UNVERIFIED: painting an object this way, with the full shader name, waits for the rerun (A-paint). -->

This looks at every loaded material, so do it once, after the world has loaded, and keep the result. Make a new material, as here. If you change the game's own, everything that uses it changes too.

<a id="without-a-bundle"></a>

## Without a bundle

Pictures, sounds and shapes made in code don't need Unity: [Your own pictures and sounds](pictures-and-sounds.md).

For a model from Blender you do need a bundle. Put the model in the Unity project, make a prefab of it in the `HelloShader` folder, and build the bundle again. The script includes prefabs. To load them, do what `MaterialsIn` does, with `GameObject` in place of `Material`. A prefab can't bring your own C# components along; add those in the mod.

Only pack what you made or are allowed to share. The game's own models, pictures and sounds don't belong in a mod's download.

## On Game Pass

The Game Pass version runs the same Unity version, so the same bundle goes into both builds of your mod. Two things differ:

- `LoadAllAssets<T>()` fails, so load by type, as [in the example](#load-it-in-your-mod).
- Use `ModInterop.Keep` for everything you hold only in C#.

For your own components, see [Adding a component of your own](steam-and-game-pass.md#adding-a-component-of-your-own).
