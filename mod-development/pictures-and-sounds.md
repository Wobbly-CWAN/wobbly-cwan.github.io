---
title: Your own pictures and sounds
---

# Your own pictures and sounds

A mod can bring its own pictures and sounds, and make shapes in code. None of this needs Unity. For your own shaders and models, see [Shaders and bundles](shaders.md).

You need a mod that runs, such as the one from [Make your first mod](getting-started.md). This page says `HelloWobbly` where your mod's name goes.

Only pack what you made or are allowed to share. The game's own pictures and sounds don't belong in a mod's download.

## Put the files in your mod

Make a folder `Assets` next to your `.csproj` and copy your files into it. Then add them to the project file, above `</Project>`:

```xml
<ItemGroup>
  <EmbeddedResource Include="Assets/picture.png" LogicalName="hello-picture.png" />
  <EmbeddedResource Include="Assets/tone.ogg" LogicalName="hello-tone.ogg" />
</ItemGroup>
```

The files are now inside your DLL, so players get them with it. `LogicalName` is the name your code asks for.

## Pictures

Save this as `OwnTexture.cs`. It loads a PNG or a JPG:

```csharp
using System.IO;
using ModdingToolkit;
using UnityEngine;

namespace HelloWobbly
{
    internal static class OwnTexture
    {
        internal static Texture2D Load(string resourceName)
        {
            using (Stream stream = typeof(OwnTexture).Assembly.GetManifestResourceStream(resourceName))
            {
                if (stream == null) return null;
                using (var copy = new MemoryStream())
                {
                    stream.CopyTo(copy);
                    var texture = new Texture2D(2, 2, TextureFormat.RGBA32, true);
                    if (!ImageConversion.LoadImage(texture, copy.ToArray())) return null;
                    texture.name = resourceName;
                    return ModInterop.Keep(texture);
                }
            }
        }
    }
}
```

The size of 2 by 2 is only a start; `LoadImage` sets the real one. [`ModInterop.Keep`](xref:ModdingToolkit.ModInterop.Keep*) stops Unity from removing the picture on Game Pass when another scene loads.

Load a picture once and keep it:

```csharp
Texture2D texture = OwnTexture.Load("hello-picture.png");
```

- **On an object in the world:** give it [a material with one of the game's shaders](shaders.md#use-what-the-game-already-has).
- **As an icon in a menu:** you don't need the class above. One call is enough, [`ModIcon.FromResource`](xref:ModdingToolkit.ModIcon.FromResource*).

<figure class="cwan-preview"><img src="previews/b05-picture-on-box.jpg" alt="A box in the game with our own picture on every side: blue and yellow squares with a white triangle in a red circle." width="960" height="540" loading="lazy"></figure>

If `Load` returns `null`, the name differs from the `LogicalName` in the project file, or the file isn't a PNG or JPG.

## Sounds

Unity's `AudioSource` stays silent in this game. The game plays its sounds with a library called FMOD, so your mod hands its sound to FMOD too. Disasters does this with its own recordings, and this class is a shorter version of [its code](https://github.com/Wobbly-CWAN/Disasters/blob/v0.4.0/Disasters/OwnSounds.cs) (Disasters 0.4.0).

Add FMOD to the project file:

```xml
<ItemGroup>
  <GameReference Include="FMODUnity" />
</ItemGroup>
```

Save this as `OwnSound.cs`:

```csharp
using System.IO;
using System.Runtime.InteropServices;
using FMOD;
using FMODUnity;
using UnityEngine;

namespace HelloWobbly
{
    internal static class OwnSound
    {
        // The game makes everything 35 dB louder at the end, so this small number is already a loud sound.
        private const float Loud = 0.0135f;

        private static Sound _sound;
        private static ChannelGroup _group;
        private static bool _ready;

        internal static bool Load(string resourceName)
        {
            if (_ready) return true;
            byte[] file;
            using (Stream stream = typeof(OwnSound).Assembly.GetManifestResourceStream(resourceName))
            {
                if (stream == null) { Plugin.L.LogWarning("No sound named " + resourceName); return false; }
                using (var copy = new MemoryStream()) { stream.CopyTo(copy); file = copy.ToArray(); }
            }

            GCHandle pin = GCHandle.Alloc(file, GCHandleType.Pinned);
            try
            {
                var info = new CREATESOUNDEXINFO { cbsize = Marshal.SizeOf(typeof(CREATESOUNDEXINFO)), length = (uint)file.Length };
                if (!Ok(RuntimeManager.CoreSystem.createSound(pin.AddrOfPinnedObject(),
                    MODE.OPENMEMORY | MODE.CREATESAMPLE | MODE._3D, ref info, out _sound), "sound")) return false;
            }
            finally { pin.Free(); }

            // A group of our own inside the game's sound effects, so the player's volume settings count.
            FMOD.Studio.Bus bus = RuntimeManager.GetBus("bus:/SFX");
            // Another mod may have locked it before us. That's fine: the group is there then.
            RESULT locked = bus.lockChannelGroup();
            if (locked != RESULT.ERR_ALREADY_LOCKED && !Ok(locked, "lock")) return false;
            if (!Ok(RuntimeManager.StudioSystem.flushCommands(), "flush")) return false;
            if (!Ok(bus.getChannelGroup(out ChannelGroup effects), "effects")) return false;
            if (!Ok(RuntimeManager.CoreSystem.createChannelGroup("HelloWobbly", out _group), "group")) return false;
            return _ready = Ok(effects.addGroup(_group), "add group");
        }

        // level: 1 is loud. The sound gets quieter with distance and is gone at 40 metres.
        internal static void Play(Vector3 at, float level)
        {
            if (!_ready || !Ok(RuntimeManager.CoreSystem.playSound(_sound, _group, true, out Channel channel), "play")) return;
            var place = new VECTOR { x = at.x, y = at.y, z = at.z };
            var still = new VECTOR();
            channel.set3DAttributes(ref place, ref still);
            channel.setMode(MODE._3D_LINEARSQUAREROLLOFF);
            channel.set3DMinMaxDistance(3f, 40f);
            channel.setVolume(level * Loud);
            channel.setPaused(false);
        }

        private static bool Ok(RESULT result, string what)
        {
            if (result == RESULT.OK) return true;
            Plugin.L.LogWarning("Own sound, " + what + ": " + result);
            return false;
        }
    }
}
```

`Plugin.L` is [the log for your other classes](inspecting.md#two-things-your-project-needs).

To try it, add a console command at the end of `Awake`:

```csharp
ModConsole.Add(this, "tone", "tone: plays the mod's own sound where you are.", call =>
{
    if (call.Player?.Position is Vector3 here && OwnSound.Load("hello-tone.ogg")) OwnSound.Play(here, 0.2f);
});
```

Load a world, open the console (F6) and type `tone`.

<!-- UNVERIFIED: loading the .ogg passed on both editions (500 ms). Playing it with this shortened class is compiled for both and hasn't been heard in the game. -->

We have loaded a sound this way on Steam and on Game Pass. We haven't listened to this short version in the game yet.

**Start very quietly.** The game makes everything on its main channel 35 dB louder. That's why `Loud` is such a small number: in Disasters, a loud sound has a volume of 0.0135. Turn your headphones down the first time.

The sound starts paused, gets its place and volume, and only then plays. Otherwise you would hear a moment of it at full volume.

## Shapes

For a box, ball or cylinder, use [`GameObject.CreatePrimitive`](https://docs.unity3d.com/2022.3/Documentation/ScriptReference/GameObject.CreatePrimitive.html), as [the striped ball](shaders.md#load-it-in-your-mod) does. Code can also build a [`Mesh`](https://docs.unity3d.com/2022.3/Documentation/ScriptReference/Mesh.html) from points and triangles; Disasters makes its goo that way.

Objects in the world go when the world goes. Pictures, meshes and materials you make in code don't, so destroy them when you're done with them.
