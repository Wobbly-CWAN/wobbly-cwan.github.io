# Builtins a pack can reach

These are the parts of Lua a pack can use, and the ones that were taken out. The word beside a name says how it is
limited: "cap" means the input is checked first, "bounded" that the work grows only with the input, "constant" that it
does a fixed amount of work. [How the sandbox checks these](#how-the-sandbox-checks-these) has the details.

## Basic
| Builtin | |
|---|---|
| `assert`, `error`, `type` | constant |
| `select`, `tonumber` | bounded |
| `tostring` | bounded (its `__tostring` is charged or runs Lua under the guard) |
| `collectgarbage`, `print` | removed |

## Global constants
`_G`, `_VERSION`: constant. `_MOONSHARP`: removed.

## TableIterators
`ipairs`, `pairs`, `next`: constant per step.

## Metatables
`setmetatable`, `getmetatable`, `rawget`, `rawset`, `rawequal`, `rawlen`: constant.

## String
| Builtin | |
|---|---|
| `rep`, `format`, `byte`, `unicode`, `char` | cap |
| `find`, `match`, `gmatch`, `gsub` | cap; work cap: #subject × (#pattern + 400) ≤ 8,000,000, and a `%b` subject ≤ 4,096; a plain find (fourth argument) has its own: #subject × #pattern ≤ 33,554,432 |
| `len`, `lower`, `upper`, `reverse`, `sub` | bounded |
| `dump` | removed |

The matcher can't be stopped mid-call, hence the work cap: long subjects need short patterns.

## Table
| Builtin | |
|---|---|
| `concat`, `insert`, `remove`, `sort` (our own merge sort; each comparator call and each string comparison charges), `unpack` (also global) | cap |
| `pack` (also global) | bounded |

## ErrorHandling
`pcall`, `xpcall`: constant; the called function runs under the guard. A guard abort passes through both. A builtin or
module function given to them is called through a Lua shim: MoonSharp's direct call leaves the VM's stack wrong.

## Math
All functions and constants: constant.

## Bit32
All functions: constant.

## Coroutine
| Builtin | |
|---|---|
| `create`, `wrap` | cap (16 live); Lua functions only |
| `resume` | only a live scope's own coroutines (and dead ones, which it refuses itself); resumed Lua runs under the guard |
| `status`, `running`, `yield` | constant |

## Core calls that run or pause Lua
| Call | |
|---|---|
| `require` | runs a file compiled at load, in a coroutine of its own under the caller's budget; 8 deep at most; never reads a file |
| `task.spawn` | queued, not run at once; a task counts in the 16 live coroutines until it ends, asleep or not |
| `wait` | only in a task's own body; anywhere else an error |
| `commands.register` | load only; its `run` is queued by `cmd`, never run at once |

## Removed besides the above
`load`, `loadsafe`, `loadfile`, `loadfilesafe`, `dofile`, MoonSharp's `require`, `package`, `getfenv`, `setfenv`. The IO, OS,
Debug, Dynamic and Json modules are never registered.
Also removed: `string.startsWith`, `string.endsWith`, `string.contains` (MoonSharp's own, not Lua: `contains` is quadratic
and `endsWith` takes minutes on long strings on Mono). A call to one fails with "attempt to call a nil value".

## How the sandbox checks these

Every builtin of the nine MoonSharp core modules (plus the global constants) at the pinned commit. "cap" means a
wrapper in `Wrappers.cs` checks the input first, "bounded" that its work is linear in an input that is itself capped
(or in the number of arguments or table entries a call budget already bounds), "constant" that it does a fixed amount
of work. The `..` operator runs in the VM and is covered by the allocation meter on every instruction.
Its result has no length cap of its own: the 64 MB a call may allocate bounds a string at 33,550,336 characters, so
"bounded" below means linear in that. The guard looks at the clock before every instruction, so a slow instruction or
call is followed by a look, never by a second slow one.

**Every CLR function a pack can reach charges the guard once per call.** CLR calling CLR (`pcall`, `__pairs`,
`__tostring`, a sort comparator) runs no Lua instruction, so without the charge the guard would never look at the stack,
budget, memory or deadline. `Sandbox.NewScript` wraps everything reachable from `_G`; module functions, the sort's
comparator calls, gsub's replacement calls, the `gmatch` iterator and the `coroutine.wrap` callbacks charge themselves.
A handle to a module's object has its own `__tostring` and `__eq`, which charge and run no Lua.
`world.spawn`, `world.spawnables`, `world.objects`, `world.hour`, `world.set_hour`, `world.weather`, `world.weathers`,
`world.set_weather`, `areas.circle` and `areas.box` are module functions. An object
handle's `valid`, `position`, `yaw`, `move`, `fix`, `loosen` and `remove`, and an area handle's `contains`, `players`,
`remove` and `valid`, charge like the player's methods; their `__tostring` and `__eq` call nothing.
The player handle's methods (`teleport`, `free_spots`, `tint`, `outfit`, `respawn`, `shake`) and its `valid`, `position` and `has_perm`
charge too: each runs the game's or another mod's code.
Not charged: the player handle's `__tostring` and `__eq` and the iterators that `pairs` and `ipairs` return, which call
nothing.

## What one instruction can cost
No cap applies to these: each counts as one instruction. Milliseconds for one, .NET 6 / system Mono, on a 2026 desktop;
not measured in the game. "4 M" is 4,194,304 characters or 1,000,000 entries; "max" is what a pack can reach within its
memory limit, 33,550,336 characters or about 1,300,000 entries (measured where marked m, else scaled by 8).

| Instruction | 4 M | max | Note |
|---|---|---|---|
| `a == b`, equal content | 0.55 / 14 | 8 / 137 (m) | |
| `a < b`, `a <= b` | 1.9 / 5.3 | 19 / 51 (m) | culture-aware `CompareTo`; non-ASCII the same |
| `t[a]` read, long string key | 1.0 to 1.6 / 17 to 31 | 12 / 250 | the key is hashed again on every access |
| `t[a] = v` | 2.9 / 61 | 23 / 490 | |
| `t[a]` through 100 `__index` tables | 96 / 1,518 | 770 / 12,000 | MoonSharp follows 100 levels in one instruction |
| `s + 0`, `-s`, a `for` bound: a string of digits | 10 / 13 | 80 / 100 | |
| `#t` after a new or removed entry | 24 / 51 per million entries | 27 / 55 at 1.3 M | recounted from 1 |
| a call passing 8,000 values | 0.6 / 1.4 | same | capped by `unpack` and `string.byte` |
| `a .. b` | 3.4 / 5.3 | | charged: the memory meter stops it after 64 MB in one call |
| `#a`, `tostring(n)`, number `..` | constant | | |
