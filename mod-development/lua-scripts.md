---
title: Lua scripts
---

# Lua scripts

**WobblyScript 1.1 is out.** Install it with CWAN: find [WobblyScript](../mods/wobblyscript/) in the list, press Install, then Apply changes. Its page says which editions of the game it's listed for. It needs game version 1.2.

WobblyScript is a mod that runs small Lua programs inside Wobbly Life. A program and its files are called a **script pack**. A pack can add a game mode, such as a race or a round of tag, or something that runs all the time, such as a greeting for everyone who joins.

Only the host needs WobblyScript and the pack. Friends can join with the plain game, because the host's PC runs the world for everybody. So far that has been tested with a second PC on the same network, which had neither WobblyScript nor ModdingToolkit. Joining through a Steam or Xbox invite hasn't been tried yet.

<figure class="dia" id="what-runs-where">
<svg viewBox="0 0 360 335" role="img" aria-label="The host's PC runs WobblyScript, your script pack and the world. Friends with the plain game and friends with mods both see the result. A C# mod runs on each PC that installed it.">
<rect class="hi" x="10" y="10" width="340" height="84" rx="10"/>
<text x="24" y="36">The host's PC</text><text class="s" x="24" y="58">WobblyScript and your script pack</text><text class="s" x="24" y="78">The world, for everybody</text>
<path class="l" d="M92 94V130M268 94V130"/><path class="a" d="M92 144l-7-14h14zM268 144l-7-14h14z"/>
<rect class="b" x="10" y="146" width="165" height="82" rx="10"/>
<text x="22" y="170">Friend, no mods</text><text class="s" x="22" y="191">Sees banners, colours</text><text class="s" x="22" y="210">and can be moved</text>
<rect class="b" x="185" y="146" width="165" height="82" rx="10"/>
<text x="197" y="170">Friend with mods</text><text class="s" x="197" y="191">Sees the same, and</text><text class="s" x="197" y="210">can type commands</text>
<rect class="b" x="10" y="252" width="340" height="72" rx="10"/>
<text x="24" y="278">A C# mod is different</text><text class="s" x="24" y="300">It runs on each PC that installed it.</text>
</svg>
<figcaption>A friend can type your pack's commands only if you made them for everyone, and only with ModdingToolkit installed.</figcaption>
</figure>

## Who it's for

It's a good fit if you want to make up games for your friends and would rather not set up a C# project. If you've scripted in another game, much of this will look familiar. The language is Lua 5.2.

## A small pack

A pack is a folder inside `CWAN/scripts/`, in the folder of the game you play with mods. The smallest useful one has two files:

```
CWAN/scripts/party/
  wobblyscript.json
  server/main.lua
```

How to find the game's folder:

- **Steam:** in CWAN, press **Manage instances...**, right-click your modded instance (a separate copy of the game for mods) and choose **Open folder**. That's the modded instance. The folder Steam opens is the plain game, and a pack there never loads.
- **PC Game Pass:** mods go into the game itself, so there's no copy. Use the folder named `Content` inside the game's folder in `XboxGames`, for example `C:\XboxGames\Wobbly Life\Content`.

If there's no `scripts` folder inside `CWAN` yet, make it. The names have to match exactly.

`wobblyscript.json` says what the pack is:

```json
{
  "id": "party",
  "name": "Party Pack",
  "version": "0.1.0",
  "wobblyscript": "1.0",
  "modes": [ { "id": "round", "name": "Round" } ]
}
```

The `id` has to be the folder's name. `modes` lists the game modes the host can choose, with the same `id` as in the program below.

When something is wrong in this file, the pack doesn't load, and `ws errors` doesn't mention it. Type `ws list` in the console (F6). It shows the reason, for example `party Refused: version must have 2 to 4 numbers`. Fix the file, then load the world again.

`server/main.lua` is the program:

```lua
modes.register{
  id = "round",
  name = "Round",
  on_start = function()
    local seconds = 0
    local ticker
    ticker = timer.every(1, function()
      seconds = seconds + 1
      if seconds == 3 then
        notify.banner(nil, "Three seconds in")
        timer.cancel(ticker)
      end
    end)
  end,
  on_stop = function() log.info("round over") end,
}
```

`"wobblyscript": "1.0"` is the oldest version that can run the pack. A pack that uses calls added in 1.1.0 says `"1.1"`.

When the host starts the mode, `on_start` runs. It counts once a second, and after three seconds everyone sees a banner. The `nil` means "all players"; put a player there and only they see it.

<figure class="cwan-preview"><img src="previews/g04-lua-banner.jpg" alt="A banner reading Three seconds in, with a large yellow exclamation mark." width="683" height="360" loading="lazy"></figure>

You don't have to tidy up after a mode. Its timers and events stop when it does.

There are two ways to play it. On your own, switch the pack on for a world under **Mods** in the pause menu, then load that world again. With friends, open **Play World** on the main menu, press **Custom Game**, and tick the pack in the **Custom Multiplayer Game** window before you start hosting. In both, `mode round` in the console (F6) starts the round and `mode none` stops it. You can also pick the game mode under **Mods** in the pause menu.

The [WobblyScript README](https://github.com/Wobbly-CWAN/WobblyScript#writing-a-pack) has the rest: players, events, commands, and code shared between files.

What friends without mods see and can't do is on [its own page](../mods/wobblyscript/manual/players-without-mods/index.html).

## When something goes wrong

- `ws errors` in the console (F6) shows the last errors of each pack, typing mistakes in the Lua included. `ws list` shows every pack and whether it runs. If a pack was refused, the reason is there.
- The log is `BepInEx/LogOutput.log` in the same game folder. `log.info` writes there.
- Dev mode loads your packs again when you save a script. The running mode stops, so start it again with `mode round`. To switch dev mode on, close the game, set `DevMode = true` under `[Dev]` in `BepInEx/config/cwan.wobblyscript.cfg`, and start the game. The file is there after the game has started once with WobblyScript.
- You can't run a pack without the game. A Lua 5.2 compiler finds typing mistakes, `luac -p server/main.lua`, but not a wrong call or a wrong name.
- With dev mode on, `ws run <pack> <lua>` tries one line in a running pack. Every `"` on that line needs its partner.
- Timers and `wait` keep running while the pause menu is open.
- A known problem: on one Windows PC with the Steam version, loading a pack took about 2.4 seconds now and then instead of a few milliseconds, and the game waits while packs load.

## What goes in wobblyscript.json

| Field | Needed | What it is |
|---|---|---|
| `id` | yes | The folder's name. Small letters, digits, `_`, `.` and `-`, starting with a letter or digit, up to 64 |
| `name` | yes | What the host sees, up to 64 characters |
| `version` | yes | Your pack's version, 2 to 4 numbers: `0.1.0` |
| `wobblyscript` | yes | The oldest WobblyScript version that can run it |
| `modes` | no | The game modes, each with an `id` and a `name` |
| `settings` | no | Up to 12 settings for the host, each a `toggle` or a `choice` |
| `uses` | no | Modules from other mods, with the major version |
| `optional` | no | Modules the pack can do without. Needs `"wobblyscript": "1.1"` or newer |
| `grants` | no | [Permissions](#permissions) the host has to allow |

Settings look like this. `settings.get("gather")` gives `true` or `false` for a `toggle`, and `settings.get("minutes")` gives the text of the chosen value for a `choice`:

```json
"settings": [
  { "id": "minutes", "name": "Round length", "type": "choice", "values": ["2", "5"], "labels": ["2 min", "5 min"], "default": "2" },
  { "id": "gather", "name": "Gather everyone", "type": "toggle", "default": true }
]
```

## Permissions

A pack that spawns things, respawns players or changes the weather lists a permission for it in `grants`:

```json
"grants": [ "spawn", "players.control", "world.weather" ]
```

The host sees a checkbox for each one, "Allow (pack name): (what it covers)", in the **Custom Multiplayer Game** window and on the world's page under pause > Mods. The answer is remembered on that PC, and the host can take it back while the pack runs.

| Permission | What the checkbox says | Calls |
|---|---|---|
| `spawn` | spawn props and vehicles (some, like potions, affect players) | `world.spawn`, `object:move`, `object:fix`, `object:loosen` |
| `players.control` | respawn players and shake their cameras | `player:respawn`, `player:shake` |
| `world.weather` | change the time of day and the weather, and start new days | `world.set_hour`, `world.set_weather` |

Without the tick the pack still loads. These calls then fail with `not allowed`, and the log says whether the manifest or the host is missing the permission. Modules from other mods can have permissions of their own.

[Kinds you can spawn](../mods/wobblyscript/manual/spawn-ids/index.html) lists the 209 things `world.spawn` knows, and `ws spawnables` in the console (F6) shows what your game version has.

## Places in the world

A place is three numbers, always in the order `x`, `y`, `z`. Each one counts metres from a point called zero. `x` and `z` say where on the map it is, and `y` says how high.

| Number | Grows when you go | Gets smaller when you go |
| --- | --- | --- |
| `x` | east | west |
| `y` | up | down |
| `z` | north | south |

Watch the order: the height is the number in the middle. The N on the edge of the round map shows where north is.

<figure class="dia" style="max-width:900px">
<div style="display:flex;flex-wrap:wrap;gap:16px;align-items:flex-start">
<svg viewBox="0 0 360 380" role="img" aria-label="The island from above, with north at the top. Zero is on the east edge of the City, by the water between the City and the Village. The x line runs from west to east and x grows to the east. The z line runs from south to north and z grows to the north. A marked place in the Village has x 300 and z -11: 300 metres east of zero and 11 metres south." style="flex:1 1 300px;width:auto;max-width:440px">
<text x="8" y="18">The island from above</text>
<g transform="translate(0 26)">
<rect class="b" x="8" y="0" width="344" height="350" rx="10"/>
<path class="g" d="M32 62 39 90 40 114 35 119 45 123 49 118 72 116 79 108 83 120 79 134 86 146 99 153 87 161 87 171 79 185 81 193 76 196 81 204 77 228 90 240 90 278 100 280 102 255 115 254 117 278 127 280 129 256 159 255 162 246 171 244 175 247 184 242 190 233 188 217 181 189 163 177 165 174 177 174 165 148 141 143 116 154 105 152 142 140 149 131 169 139 184 134 202 137 219 130 227 113 225 95 216 80 187 67 130 64 119 70 101 57 81 53 64 54 50 60 37 54zM238 96 253 144 274 164 296 161 281 169 293 188 302 189 315 184 329 161 326 151 318 151 328 143 331 109 331 86 324 61 310 49 296 42 262 47 241 75zM172 153 186 175 196 233 200 237 214 236 222 250 236 257 249 258 256 252 270 257 274 233 258 210 265 186 251 169 247 157 227 144 207 149 177 144zM219 321 227 337 235 342 274 342 307 329 314 320 317 299 298 245 293 241 286 243 283 252 286 261 283 266 263 270 239 297 221 307zM30 170 38 182 39 197 43 205 52 212 66 212 67 197 78 163 74 137 63 129 44 128 34 149zM197 271 202 282 203 296 209 302 224 299 233 292 237 277 231 263 205 262zM110 39 115 44 114 52 118 57 128 50 138 53 141 50 138 39 128 32 116 32zM186 46 200 52 204 49 199 39 189 40z"/>
<text class="s" style="font-size:14px" x="122" y="106" text-anchor="middle">Mountain</text><text class="s" style="font-size:14px" x="285" y="112" text-anchor="middle">Jungle</text>
<text class="s" style="font-size:14px" x="60" y="312" text-anchor="middle">Sea</text><text class="s" style="font-size:14px" x="128" y="176" text-anchor="middle">City</text><text class="s" style="font-size:14px" x="222" y="168" text-anchor="middle">Village</text>
<path class="l" d="M14 190H338M180 344V18"/><path class="a" d="M350 190l-14-7v14zM180 6l-7 14h14z"/>
<path class="l" d="M68 185v10M292 185v10M175 78h10M175 302h10"/>
<rect class="b" x="31" y="161" width="48" height="21" rx="6"/><text class="s" style="font-size:14px" x="55" y="177" text-anchor="middle">-1000</text><text class="s" style="font-size:14px" x="292" y="210" text-anchor="middle">1000</text>
<text class="s" style="font-size:14px" x="170" y="83" text-anchor="end">1000</text><text class="s" style="font-size:14px" x="170" y="307" text-anchor="end">-1000</text>
<text x="194" y="20">z grows: north</text><text x="348" y="228" text-anchor="end">x grows:</text><text x="348" y="245" text-anchor="end">east</text>
<path class="l" d="M180 190L150 214M214 191L228 214" style="stroke-width:1.5"/>
<circle class="a" cx="180" cy="190" r="7"/>
<circle class="p" cx="214" cy="191" r="6"/>
<rect class="b" x="80" y="212" width="92" height="42" rx="8"/><text x="126" y="229" text-anchor="middle">Zero</text><text class="m" style="font-size:14px" x="126" y="247" text-anchor="middle">x 0, z 0</text>
<rect class="b" x="200" y="212" width="60" height="42" rx="8"/><text class="m" style="font-size:14px" x="230" y="229" text-anchor="middle">x 300</text><text class="m" style="font-size:14px" x="230" y="247" text-anchor="middle">z -11</text>
</g>
</svg>
<svg viewBox="0 0 360 256" role="img" aria-label="The same two places from the side, looking north. Height zero is at the bottom of the water, 6.5 metres below the surface of the sea. The ground at x 0 is about 20 metres higher than zero. The marked place is at x 300 and y 32: 32 metres above height zero." style="flex:1 1 300px;width:auto;max-width:440px">
<text x="8" y="18">The island from the side, looking north</text>
<rect class="b" x="70" y="166" width="68" height="23"/>
<path class="g" d="M8 210V68L9 68L28 68L36 81L44 95L62 98L70 124L78 165L87 185L130 186L138 160L146 122L155 89L164 79L180 70L206 64L232 59L240 62L248 78L257 93L266 76L282 82L308 86L325 90L334 91L352 86V210z"/>
<path class="l" d="M79 166H135"/>
<path class="l" d="M70 186H338M70 186V46"/><path class="a" d="M352 186l-14-7v14zM70 34l-7 14h14z"/>
<text x="82" y="46">y grows: up</text><text x="350" y="230" text-anchor="end">x grows: east</text>
<text class="s" style="font-size:14px" x="108" y="140" text-anchor="middle">Sea</text><text class="m" style="font-size:14px" x="108" y="158" text-anchor="middle">y 6.5</text>
<path class="l" d="M325 183V100" style="stroke-dasharray:5 4"/><path class="a" d="M325 92l-5 10h10z"/>
<text class="m" style="font-size:14px" x="317" y="146" text-anchor="end">y 32</text>
<rect class="p" x="317" y="60" width="16" height="28" rx="8"/><circle class="e" cx="322" cy="68" r="1.8"/><circle class="e" cx="328" cy="68" r="1.8"/>
<path class="l" d="M325 181v10"/><text class="m" style="font-size:14px" x="325" y="204" text-anchor="middle">x 300</text>
<circle class="a" cx="70" cy="186" r="7"/>
<text x="70" y="230" text-anchor="middle">Zero</text><text class="m" style="font-size:14px" x="70" y="246" text-anchor="middle">x 0, y 0</text>
</svg>
</div>
<figcaption>The yellow marks (300, 32, -11) show the same place: a street in the Village, next to the house where a new game starts. In the side view, heights are drawn about 3.5 times taller than they are.</figcaption>
</figure>

**Where zero is.** On the island, `x` 0 and `z` 0 meet on the east edge of the City, on the steep bank above the water between the City and the Village. Height 0 is lower than you might expect: it's 6.5 metres under the surface of the sea, so all dry land has a `y` above 6.5. Some places under the ground, such as a few of the sewers, have a `y` below 0. At the zero point the ground is about 20 metres up. The island reaches about 1,400 metres from zero in each direction.

**How to read a place.** Take `(300, 32, -11)`, the yellow mark in the drawings. `x` is 300: go 300 metres east from zero. `z` is -11, and the minus means south: 11 metres south. `y` is 32: that's 32 metres above height 0, and about 25 metres above the sea. If you walk east from there, `x` goes up. If you walk north, `z` goes up. On a ladder, only `y` changes.

All of this is about the island. [Space has its own zero](#space-has-its-own-zero).

<!-- preview: g08-debug-screen.jpg -->

**To find a place's numbers,** stand there and type `pos` in the console (F6). Or press F3: the debug screen shows your position, and F3 held with C copies it. You get a line like `tp 300.0 32.0 -11.0`; the three numbers are `x`, `y` and `z`.

<figure class="dia">
<svg viewBox="66 225 324 130" role="img" aria-label="A player standing on the ground. player:position() is a point in the body. player:teleport() takes the point at the feet.">
<path class="l" d="M72 345H384"/>
<rect class="p" x="85" y="312" width="14" height="33"/><rect class="p" x="111" y="312" width="14" height="33"/>
<rect class="p" x="75" y="235" width="60" height="90" rx="30"/>
<circle class="e" cx="95" cy="262" r="4"/><circle class="e" cx="115" cy="262" r="4"/>
<path class="l" d="M135 275.6L168 262M105 345L111 342.8M125 337.7L168 322"/>
<path class="n" d="M105 288L135 275.6M111 342.8L125 337.7"/>
<circle class="e" cx="105" cy="288" r="5"/><circle class="a" cx="105" cy="345" r="5"/>
<text x="174" y="252">Body</text><text class="m" style="font-size:13px" x="174" y="269">player:position()</text>
<text x="174" y="312">Feet</text><text class="m" style="font-size:13px" x="174" y="329">player:teleport(x, y, z)</text>
</svg>
<figcaption>In C#, <code>player.Position</code> is the body and <code>Teleport</code> takes the feet.</figcaption>
</figure>

**Body and feet.** `player:position()` gives the player's body. It can also give nil, when the player has no body right now, so check for that. `player:teleport(x, y, z)` puts the player's feet at the place. The two aren't at the same height, so teleporting someone to their own `position()` doesn't leave them exactly where they were.

**To check whether someone is near a spot,** compare `x` and `z` for the distance on the ground, and `y` separately.

### Space has its own zero

Space is a separate map. `x`, `y` and `z` grow the same way as on the island, but they count from another zero, so the same three numbers are a different place. `(300, 32, -11)` is a street on the island. In Space it's empty space next to the Space Station.

<figure class="dia" style="max-width:900px">
<div style="display:flex;flex-wrap:wrap;gap:16px;align-items:flex-start">
<svg viewBox="0 0 360 380" role="img" aria-label="Space from above, with north at the top. Zero is in the middle of the Space Station, in the Space Station Park. The x line runs from west to east and x grows to the east. The z line runs from south to north and z grows to the north. The marked place in the Asteroid Village has x -758 and z 641: 758 metres west of zero and 641 metres north." style="flex:1 1 300px;width:auto;max-width:440px">
<text x="8" y="18">Space from above</text>
<g transform="translate(0 26)">
<rect class="b" x="8" y="0" width="344" height="350" rx="10"/>
<path class="g" d="M215 284 217 267 223 257 239 245 250 241 254 251 257 238 268 236 282 245 286 267 288 279 282 288 286 292 276 306 263 317 247 318 229 310 219 298z"/><ellipse class="g" cx="85" cy="111" rx="21" ry="18"/><rect class="g" x="100" y="78" width="18" height="18" rx="3"/>
<rect class="g" x="83" y="199" width="12" height="20" rx="2"/><circle class="g" cx="152" cy="269" r="6"/><circle class="g" cx="314" cy="149" r="9"/>
<path class="g" d="M172 176V166L162 160 165 156 174 159V152H178V159H182V152H186V159L195 156 198 160 188 166V176z"/><path class="g" d="M194 194 209 203 203 213 189 205z"/><path class="g" d="M166 194 171 205 162 212 152 203 153 195z"/><circle class="g" cx="180" cy="190" r="17"/><circle class="b" cx="180" cy="190" r="12"/>
<path class="l" d="M14 190H338M180 344V18"/><path class="a" d="M350 190l-14-7v14zM180 6l-7 14h14z"/>
<path class="l" d="M68 185v10M292 185v10M175 78h10M175 302h10"/>
<text class="s" style="font-size:14px" x="60" y="181" text-anchor="middle">-1000</text><text class="s" style="font-size:14px" x="292" y="210" text-anchor="middle">1000</text>
<text class="s" style="font-size:14px" x="190" y="83">1000</text><text class="s" style="font-size:14px" x="170" y="312" text-anchor="end">-1000</text>
<text x="194" y="20">z grows: north</text><text x="348" y="178" text-anchor="end">x grows: east</text>
<text class="s" style="font-size:14px" x="204" y="144">Space</text><text class="s" style="font-size:14px" x="204" y="160">Station</text>
<text class="s" style="font-size:14px" x="85" y="148" text-anchor="middle">Asteroid Village</text>
<text class="s" style="font-size:14px" x="124" y="92">Diner</text>
<text class="s" style="font-size:14px" x="314" y="134" text-anchor="middle">Garage</text>
<text class="s" style="font-size:14px" x="52" y="211" text-anchor="middle">Robot</text><text class="s" style="font-size:14px" x="52" y="227" text-anchor="middle">Factory</text>
<text class="s" style="font-size:14px" x="140" y="290" text-anchor="middle">Museum</text>
<text class="s" style="font-size:14px" x="250" y="337" text-anchor="middle">Asteroid Mine</text>
<path class="l" d="M180 190L150 222M95 118L62 92" style="stroke-width:1.5"/>
<circle class="a" cx="180" cy="190" r="6"/><circle class="p" cx="95" cy="118" r="6"/>
<rect class="b" x="92" y="216" width="80" height="42" rx="8"/><text x="132" y="233" text-anchor="middle">Zero</text><text class="m" style="font-size:14px" x="132" y="251" text-anchor="middle">x 0, z 0</text>
<rect class="b" x="14" y="52" width="68" height="42" rx="8"/><text class="m" style="font-size:14px" x="48" y="69" text-anchor="middle">x -758</text><text class="m" style="font-size:14px" x="48" y="87" text-anchor="middle">z 641</text>
</g>
</svg>
<svg viewBox="0 0 360 256" role="img" aria-label="Space from the side, looking north. Three places float at different heights. The floor of the Space Station Park is at height zero, the Robot Factory is at y 376 and the marked place in the Asteroid Village is at y -168, below zero." style="flex:1 1 300px;width:auto;max-width:440px">
<text x="8" y="18">Space from the side, looking north</text>
<path class="g" d="M152 170H209L203 179H158z"/><path class="b" d="M168 170a12 12 0 0 1 24 0z"/>
<rect class="g" x="82" y="76" width="14" height="10" rx="2"/>
<path class="g" d="M64 212H106L98 224H72z"/>
<path class="l" d="M14 170H338M180 242V46"/><path class="a" d="M352 170l-14-7v14zM180 34l-7 14h14z"/>
<text x="192" y="46">y grows: up</text><text x="350" y="195" text-anchor="end">x grows: east</text>
<text class="s" style="font-size:14px" x="204" y="156">Space Station</text>
<text class="s" style="font-size:14px" x="102" y="76" text-anchor="start">Robot</text><text class="s" style="font-size:14px" x="102" y="92">Factory</text><text class="m" style="font-size:14px" x="76" y="86" text-anchor="end">y 376</text>
<text class="s" style="font-size:14px" x="85" y="242" text-anchor="middle">Asteroid Village</text>
<rect class="p" x="78" y="184" width="16" height="28" rx="8"/><circle class="e" cx="83" cy="192" r="1.8"/><circle class="e" cx="89" cy="192" r="1.8"/>
<path class="l" d="M114 173V202" style="stroke-dasharray:5 4"/><path class="a" d="M114 212l-5-10h10z"/>
<text class="m" style="font-size:14px" x="121" y="200">y -168</text>
<path class="l" d="M95 165v10"/><text class="m" style="font-size:14px" x="95" y="160" text-anchor="middle">x -758</text>
<circle class="a" cx="180" cy="170" r="6"/>
<text x="192" y="218">Zero</text><text class="m" style="font-size:14px" x="192" y="236">x 0, y 0</text>
</svg>
</div>
<figcaption>The yellow marks (-758, -168, 641) show the same place: a bus stop in the Asteroid Village. Only the larger places are drawn, and the side view shows three of them. There, heights are drawn about twice as tall as they are.</figcaption>
</figure>

**Where zero is.** `x` 0 and `z` 0 meet in the middle of the Space Station, in the Space Station Park. Space has no sea and no common ground, so `y` counts from the station: height 0 is about 1 metre under the floor of the park. Many places in Space are lower than that and have a `y` below 0.

**How to read a place.** Take `(-758, -168, 641)`, the yellow mark: 758 metres west of zero, 641 metres north, and 168 metres lower than height 0. It's a bus stop in the Asteroid Village.

**Which way is down.** The places in Space are separate platforms at different heights, and down is the same direction on all of them: someone who falls gets a smaller `y`. Outside, things fall more slowly than indoors.

**How large it is.** Space reaches about 1,400 metres from zero to each side, and about 700 metres up and down. Spaceships are turned round there. The rooms of a few missions lie far above or below that.

**Know which map you're on.** A place you wrote down on the island is wrong in Space, and the other way round. WobblyScript has no call that tells a script which map it's on, so write in your pack's description which map its places are for. A C# mod can read [`ModWorld.Kind`](xref:ModdingToolkit.ModWorld.Kind).

## Banners: what to watch for

- The same text within 10 seconds is refused, unless you give it a key: `notify.banner(nil, "Ann has the hill", { replace = "hill" })`. [All the limits](reference/wobblyscript/lua/notify.md#notify.banner).
- Banners read rich text, so a name with `<` or `>` in it can change how the banner looks. Take them out first: `local name = string.gsub(player.name, "[<>]", "")`
- In `on_stop`, show one banner at most. If another banner went out in the last 4 seconds, it has to wait, and waiting banners are dropped when the mode ends. So don't put anything there that players must see.

## A key for your command

A pack can add console commands with [`commands.register`](reference/wobblyscript/lua/commands.md#commands.register). The host can put one on a key. Type this once in the console (F6):

```
bind K cmd hill
```

Now K runs your pack's `hill` command. The key is saved. [More about `bind`](examples.md#a-key-for-a-command).

## A full example: Tag

Tag comes with WobblyScript, and it's an ordinary script pack. One player turns green, loses their outfit for the time being and is "it". Touch someone and they're "it" instead. When the round ends, whoever was free the longest wins.

It's a good one to read once you've got the small pack working, because it uses calls most party games need:

- **Colour a player.** [`player:tint(0, 1, 0)`](reference/wobblyscript/lua/player.md#player:tint) turns their body green, and `player:tint(nil)` takes it back. Clothes keep their own colours, so a full outfit can hide most of it. That's why Tag also calls [`player:outfit(false)`](reference/wobblyscript/lua/player.md#player:outfit), which takes the outfit off until you give it back.
- **Move a player.** [`player:teleport(x, y, z)`](reference/wobblyscript/lua/player.md#player:teleport) puts them somewhere else. [`player:free_spots(4)`](reference/wobblyscript/lua/player.md#player:free_spots) finds open places next to them first.
- **Check on a player.** [`player.is_dead`](reference/wobblyscript/lua/player.md#player.is_dead), [`player.is_seated`](reference/wobblyscript/lua/player.md#player.is_seated) and a few more tell you what state the player is in. They have no brackets, and they can be `nil` when the game can't say, so write `if player.is_dead == true then`.
- **Give the host settings.** List them in `wobblyscript.json`, and read them with [`settings.get`](reference/wobblyscript/lua/settings.md#settings.get). An on/off setting gives you `true` or `false`; a choice gives you text, so for a number write `tonumber(settings.get("minutes"))`. Tag has four, among them how long a round lasts and how big the play area is.

All of them are in the [Lua calls reference](reference/wobblyscript/lua.md).

Friends without mods see the green body and the messages too. The files are in [Packs/tag](https://github.com/Wobbly-CWAN/WobblyScript/tree/v1.1.0/Packs/tag).

## What it can't do

- **Reach your files or the internet.** Scripts run shut off from the rest of the PC. That's what makes it safer to try a pack from someone you don't know.
- **Run on your friends' PCs.** Everything happens on the host. A script can't add a menu, a key or a new model to anybody's game. It can spawn props and vehicles the game already has.
- **Call the game's own code.** A script can only use the calls WobblyScript gives it. Other mods can add more: [see below](#calls-from-other-mods). For anything deeper, write a C# mod. This also means that when a game update changes the game's code, WobblyScript is what has to be updated, and a script that uses only its calls should keep working once it is.
- **Freeze your game with an endless loop.** A script that takes too long at once is stopped. A pack that keeps failing stays off until you go back to the main menu.
- **Work from the game's own Host button.** A game started that way runs no packs.

One tip: friends without mods have no console, so don't build a game around typed commands.

WobblyScript's calls can still change until version 2.0. From 2.0 on they stay the same, and a script that works then keeps working.

Scripts change once more in 1.2.0. What you write for 1.0 or 1.1 will need changes then.

## Calls from other mods

A mod can give scripts more calls. [Host Tools](../mods/hosttools/) does. Its modules are `hosttools.info`, `hosttools.emotes`, `hosttools.kick` and `hosttools.ban`, and its [list of script calls](https://github.com/Wobbly-CWAN/HostTools/blob/v0.3.0/docs/script-calls.md) says what each one does. List a module under `uses` in your manifest and get it with `use(name, major)`. The host needs that mod too.

## Sharing a pack

A pack is one folder. To share it, zip the folder and send it. Whoever hosts unzips it into `CWAN/scripts/` in their game folder, so that the files end up in `CWAN/scripts/<id>/`. Then they switch it on like any other pack. Friends who only join don't need the pack at all.

A few things to get right before you send it:

- The folder's name is the pack's `id`. Keep them the same, or it won't load.
- Give it a `version` in `wobblyscript.json`, and raise it when you change something.
- A pack can be up to 64 files and 1 MB.
- If your pack uses a module from another mod, say so. The host needs that mod too.

A public GitHub repo with a zip in its releases is a good place to publish a pack. People can see what changed, and you can link it in [Discussions](https://github.com/orgs/Wobbly-CWAN/discussions).

**In the catalog?** Not yet. We want packs to be listed like mods, so that a host installs one with a click in CWAN. The catalog's format already allows it, but the mod manager can't put files in the scripts folder yet. Until then, share the pack as a zip.

Writing a C# mod instead? [Publish your mod](publishing.md) shows how a mod gets listed.

## Adding calls of your own

If you write C# mods, yours can offer a module that scripts use. A vehicle mod could let scripts hand out cars, for example. See [Offering a module](https://github.com/Wobbly-CWAN/WobblyScript#offering-a-module-for-mod-authors).
