---
title: Shaders and bundles
---

# Shaders and bundles

A shader says how an object is drawn. This page takes one of your own from Unity to a striped ball in the game. [Materials and models](#materials-and-models) travel the same way and need a little more code.

Shaders have to be compiled in the Unity editor first. Your own pictures and sounds don't need Unity: see [Your own pictures and sounds](pictures-and-sounds.md).

You need a mod that runs, such as the one from [Make your first mod](getting-started.md), with toolkit 0.8.0 or newer. This page says `HelloWobbly` where your mod's name goes.

<figure class="dia">
<svg viewBox="0 0 360 338" role="img" aria-label="Four steps: a shader goes into Unity, Unity builds a bundle, the bundle goes into your mod's DLL, and the toolkit loads it from there in the game.">
<rect class="b" x="10" y="10" width="340" height="60" rx="10"/>
<text x="24" y="35">The shader</text><text class="s" x="24" y="56">A text file in a Unity project</text>
<path class="l" d="M180 70V84"/><path class="a" d="M180 95l-7-11h14z"/>
<rect class="b" x="10" y="96" width="340" height="60" rx="10"/>
<text x="24" y="121">The bundle</text><text class="s" x="24" y="142">One file that Unity builds from it</text>
<path class="l" d="M180 156V170"/><path class="a" d="M180 181l-7-11h14z"/>
<rect class="b" x="10" y="182" width="340" height="60" rx="10"/>
<text x="24" y="207">Your mod's DLL</text><text class="s" x="24" y="228">Holds the bundle and your code</text>
<path class="l" d="M180 242V256"/><path class="a" d="M180 267l-7-11h14z"/>
<rect class="hi" x="10" y="268" width="340" height="60" rx="10"/>
<text x="24" y="293">The game</text><text class="s" x="24" y="314">The toolkit gives your code the shader</text>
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
        // Keep the versions for GPU instancing too, which draws many copies of one thing at once.
        graphics.FindProperty("m_InstancingStripping").intValue = 2;   // 2 is "Keep All"
        graphics.ApplyModifiedPropertiesWithoutUndo();

        // Every shader, compute shader, material and prefab in the folder goes into the bundle.
        string[] assets = Directory.GetFiles(SourceFolder)
            .Where(f => f.EndsWith(".shader") || f.EndsWith(".compute") || f.EndsWith(".mat") || f.EndsWith(".prefab"))
            .Select(f => f.Replace('\\', '/')).ToArray();

        // The toolkit looks for this name: shaders.2022.3.bundle for Unity 2022.3.
        string[] version = Application.unityVersion.Split('.');
        string name = "shaders." + version[0] + "." + version[1] + ".bundle";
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

In Unity's menu, choose **Tools > Build mod bundle**. The Console says `Built Bundles/shaders.2022.3.bundle from ...`. The file is in the folder `Bundles`, next to `Assets`. It's about 47 KB. The files around it, such as the `.manifest`, aren't needed in your mod.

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

Keep the finished bundle in your mod's repo, because the release build on GitHub has no Unity. Graphics Overhaul does that too, with [a script](https://github.com/Wobbly-CWAN/GraphicsOverhaul/blob/v0.1.1/tools/build-shaders.sh) and [a small project](https://github.com/Wobbly-CWAN/GraphicsOverhaul/tree/v0.1.1/ShaderBuild) of its own.

<a id="the-toolkits-build-script"></a>

### Or use the toolkit's script

Toolkit 0.8.0 has [a script](https://github.com/Wobbly-CWAN/ModdingToolkit/tree/v0.8.0/tools/shaders) that does all of this without a project of your own. We run it on Linux and haven't tried it on Windows. Put your `.shader` and `.compute` files in a folder `Shaders` in your mod and run:

```text
path/to/ModdingToolkit/tools/shaders/build-shaders.sh Shaders Shaders/Built
```

It writes `shaders.2022.3.bundle` and a list of checksums. Later, the same line with `--check` at the end tells you whether a shader has changed since. If your Unity is in another folder than `~/Unity/Hub/Editor/2022.3.62f2`, put `UNITY=<path to the editor program>` in front.

**It leaves the fog versions out.** With it, the stripes shader had 8 variants in its first pass instead of 24. For things that stand in the world, build with the project above. The script is fine for compute shaders, effects over the whole picture, and shaders without fog. It also takes shaders only, no materials or models.

## Load it in your mod

Make a folder `Shaders` next to your `.csproj` and copy `shaders.2022.3.bundle` into it. Then add this to the project file:

```xml
<ItemGroup>
  <EmbeddedResource Include="Shaders/*.bundle" LogicalName="%(Filename)%(Extension)" />
</ItemGroup>
```

This puts the bundle inside your DLL, so it can't get lost on the way to a player. Keep the file's name: the toolkit finds it by that. If you used the toolkit's script, the path is `Shaders/Built/*.bundle`.

Set `ToolkitVersion` in the project file and `min_version` in your `.netkan` to `0.8.0` or newer. Then add this at the end of `Awake`:

```csharp
HelloShader.Init(this);
```

And a new file, `HelloShader.cs`:

```csharp
using ModdingToolkit;
using UnityEngine;

namespace HelloWobbly
{
    internal static class HelloShader
    {
        private static Material _material;

        internal static void Init(ToolkitMod mod)
        {
            Shader shader = ModAssets.LoadShader(mod, "HelloShader/Stripes");
            if (shader == null) return;   // the log says why
            _material = ModInterop.Keep(new Material(shader));
            ModConsole.Add(mod, "stripes", "stripes: puts a striped ball in front of you.", call => ShowBall(call.Player));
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

Build, start the game, load a world and type `stripes` in the console (F6). A ball two metres wide appears in front of you, with stripes that move down. Its second colour is always blue, and each new ball has another first colour, between red and green. The picture is from before toolkit 0.8.0, with the same shader and longer loading code. We've built the code above for both editions and haven't run it in the game yet.

<figure class="cwan-preview"><img src="previews/b04-striped-ball.jpg" alt="A large ball with green and blue stripes floats above a street in the game, with its shadow below it." width="960" height="840" loading="lazy"></figure>

What to notice in the code:

- **[`LoadShader`](xref:ModdingToolkit.ModAssets.LoadShader*)** takes the name from the shader's first line, not the file's name. It picks the bundle for the Unity version that's running, and it works the same on Steam and PC Game Pass.
- **It can give `null`:** on a game with another Unity version, with a wrong name, or when the graphics card can't run the shader. The log says which, once. The mod then leaves the command out. Everything else in it keeps working.
- **A [material](https://docs.unity3d.com/2022.3/Documentation/Manual/Materials.html)** is a shader together with its settings. `new Material(shader)` starts with the values from the shader's `Properties`. Change them with `_material.SetFloat("_Width", 0.5f)`.
- **[`ModInterop.Keep`](xref:ModdingToolkit.ModInterop.Keep*)** matters on Game Pass. When a scene loads, Unity frees assets that nothing uses, and there it can't see that your C# field still uses this material. The shader doesn't need it, because the toolkit keeps that one.
- **[`MaterialPropertyBlock`](https://docs.unity3d.com/2022.3/Documentation/ScriptReference/MaterialPropertyBlock.html)** changes a value for one object. All balls share one material. Reading `renderer.material` would make a copy for that object, and [you'd have to destroy that copy yourself](https://docs.unity3d.com/2022.3/Documentation/ScriptReference/Renderer-material.html).

For a compute shader there's [`LoadComputeShader`](xref:ModdingToolkit.ModAssets.LoadComputeShader*). It goes by the name of the file, without `.compute`.

Objects like the ball belong to the world and go when it goes. Textures, meshes and materials you make in code don't, so destroy them when you're done.

## When it doesn't show up

| What you see | Likely cause |
|---|---|
| `there is no shader file in its DLL` in the log | The `EmbeddedResource` line is missing, its path is wrong, or the file has another name than `shaders.2022.3.bundle` |
| `no shaders for Unity 2020.3 in ...` | The game is 1.0 or older, and the mod has [no bundle for it](#one-bundle-per-unity-version) |
| `the shader file ... didn't load`, and Unity's line `not built with the right version or build target` | Built with a newer Unity, or for another platform |
| `no shader "..." in the shader file; it has: ...` | The name differs from the shader's first line. The log lists the names in the bundle |
| `isn't supported by this graphics card` | No version of the shader fits. Check that Direct3D 11 was in the build script |
| `Method unstripping failed`, on Game Pass | `LoadAllAssets<T>()` in code of your own doesn't work there. Load by type, as [`MaterialsIn`](#materials-and-models) does |
| **The object is pink** | The shader has an error, is missing, or was destroyed. Look for `Shader error` in `build.log`, and if you open a bundle yourself, check that nothing called `Unload(true)` |
| The object is invisible | Look at its position and scale first, then its layer, then whether the camera is inside it |
| It's there, and it ignores fog or shadows | That version of the shader was left out: see below. [The toolkit's script](#the-toolkits-build-script) leaves out fog |
| Fine in the editor, different in the game | Colour space, or a setting that no material in the bundle uses |
| Two colours are nearly the same | The stripes are there and you can't see them. Set both colours yourself and look again |

[Find and inspect things in the game](inspecting.md) shows how to look at an object in the running game.

<a id="versions-of-a-shader"></a>

### Versions of a shader

Unity compiles one shader into many versions, called [variants](https://docs.unity3d.com/2022.3/Documentation/Manual/shader-variants.html): with and without fog, with and without shadows, and so on. To save space it [leaves out those it thinks nobody needs](https://docs.unity3d.com/2022.3/Documentation/Manual/shader-variant-stripping.html). It decides that from your project, not from the game. There are three traps:

- **Fog.** Your project has no scene with fog, so Unity drops the fog versions. In our test, the first pass of the stripes shader went from 24 variants to 8. The build script on this page switches this off. You can also do it by hand, in **Project Settings > Graphics > Shader Stripping**.
- **GPU instancing.** Code that draws many copies at once with `Graphics.DrawMeshInstanced` needs its own versions, and Unity drops those as well. The build script on this page keeps them. A shader you write by hand also needs the line `#pragma multi_compile_instancing`. We've checked the versions in the built file, and haven't drawn with them in the game yet.
- **`shader_feature`.** An option declared this way is only kept if a material in the build uses it. If your code switches it on later, use `multi_compile`, or add a material that has it on.

`build.log` shows the numbers for every pass, after "After built-in stripping".

## One bundle per Unity version

The build script puts Unity's version in the file name, and the toolkit takes the file for the version that's running. So to support an older game as well:

1. Install 2020.3.44f1 and make a second project with it. Don't open the first one in another version, because Unity converts it.
2. Copy `Stripes.shader` and `BuildBundle.cs` over, and build.
3. Copy the new file, `shaders.2020.3.bundle`, into your mod's `Shaders` folder. The line in your project file takes both.

The code stays the same. Without the second file, `LoadShader` gives `null` on game 1.0 and 0.9. We haven't run this example on an old game version.

## Use what the game already has

You don't always need a shader of your own. An object with one of the game's shaders fits in with everything around it.

| Shader | Used for |
|---|---|
| `WobblyLife/Default/WobblyDiffuseTexture` | Most of the world. Its picture is called `_MainTexture`, not Unity's usual `_MainTex` |
| `WobblyLife/Default/WobblyColourTransparent` | See-through things, coloured with `_Tint` |
| `WobblyLife/Player/WobblyClothes` | Clothes |
| `Standard` | Unity's own; the game uses it for lamps, buttons and other glowing things |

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

This looks at every loaded material, so do it once, after the world has loaded, and keep the result. Make a new material, as here. If you change the game's own, everything that uses it changes too.

<a id="without-a-bundle"></a>
<a id="a-file-next-to-your-dll"></a>
<a id="unloading"></a>

## Materials and models

[`ModAssets`](xref:ModdingToolkit.ModAssets) takes only shaders and compute shaders out of a bundle. For a material you set up in the editor, or a model from Blender, open the bundle yourself.

Put the material or a prefab of the model in the Unity project's `HelloShader` folder and build again. The script includes both. This gets a material by its name. It writes to the log with `Plugin.L`, which needs [a property and one line in `Awake`](inspecting.md#two-things-your-project-needs):

```csharp
using System.Collections.Generic;
using System.IO;
using ModdingToolkit;
using UnityEngine;

namespace HelloWobbly
{
    internal static class HelloBundle
    {
        private static AssetBundle _bundle;

        internal static Material LoadMaterial(string name)
        {
            if (_bundle == null) _bundle = Open("shaders.2022.3.bundle");
            if (_bundle == null) { Plugin.L.LogWarning("The bundle didn't load."); return null; }
            foreach (Material material in MaterialsIn(_bundle))
                if (material.name == name) return ModInterop.Keep(material);
            Plugin.L.LogWarning("No material named " + name + " in the bundle. It has: " + string.Join(", ", _bundle.GetAllAssetNames()));
            return null;
        }

        private static AssetBundle Open(string file)
        {
            if (!Application.unityVersion.StartsWith("2022.3.")) return null;   // made for this version only
            using (Stream stream = typeof(HelloBundle).Assembly.GetManifestResourceStream(file))
            using (var copy = new MemoryStream())
            {
                if (stream == null) return null;
                stream.CopyTo(copy);
                return AssetBundle.LoadFromMemory(copy.ToArray());
            }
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
    }
}
```

- **For a model,** do the same with `GameObject` in place of `Material`, and make a copy of what you get with `Object.Instantiate`. A prefab can't bring your own C# components along; add those in the mod.
- **`#if IL2CPP`** marks the lines for Game Pass. There, `LoadAllAssets<Material>()` builds without a warning and then stops with `Method unstripping failed`.
- **A bundle can be open only once.** A second load of the same one gives `null` and an error in the log. `ModAssets` closes its file as soon as it has the shaders, so call `LoadShader` first, and then open the bundle yourself.
- **`_bundle.Unload(false)`** closes the bundle and keeps what you took out of it. `Unload(true)` also destroys everything that came from it, and objects still using it turn pink or vanish. For a few things, keep the bundle open for the whole session.

For a large bundle, a separate file next to your DLL keeps the DLL small, and Unity reads from it only what it needs. It has to be in your release zip:

```csharp
string folder = Path.GetDirectoryName(Info.Location);
AssetBundle bundle = AssetBundle.LoadFromFile(Path.Combine(folder, "mymodels.bundle"));
```

Pictures, sounds and shapes made in code don't need Unity: [Your own pictures and sounds](pictures-and-sounds.md).

Only pack what you made or are allowed to share. The game's own models, pictures and sounds don't belong in a mod's download.

## On Game Pass

The Game Pass version runs the same Unity version, so the same bundle goes into both builds of your mod, and `ModAssets` works the same on both. For the rest:

- `LoadAllAssets<T>()` fails, so load by type, as [`MaterialsIn`](#materials-and-models) does.
- Use `ModInterop.Keep` for every asset you hold only in C#.

For your own components, see [Adding a component of your own](steam-and-game-pass.md#adding-a-component-of-your-own).
