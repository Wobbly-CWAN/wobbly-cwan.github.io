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

<figure class="cwan-preview"><img src="previews/p01-island-village.jpg" alt="A player on a road in the Village, with coloured houses, white fences and snow on the roofs and the mountain behind." width="960" height="540" loading="lazy"><figcaption>The example place on the island, (300, 32, -11), in winter.</figcaption></figure>

All of this is about the island. [Space has its own zero](#space-has-its-own-zero).
