---
title: "A whole game: Tag"
---

# A whole game: Tag

Tag comes with WobblyScript, and it's a script pack like the ones you make yourself. This page goes through its code part by part, so that you can use its ideas in a game of your own. At the end you change three things in it.

Read [Your first Lua script](lua-first-script.md) before this page. For events and timers there is [Events, timers and waiting](lua-events-and-tasks.md), for colours [Players and teams](lua-players.md).

## What the players see

One player turns green, loses their outfit for the time being and is "it". When they touch somebody, that player turns green instead. Whoever was free for the longest time wins the round.

<!-- picture: lua12-tag-play | clip, 8 s | A green character without an outfit catches another one; the colour changes over and the banner "(name) is it!" appears. -->

To play it, you need at least two players. A second one on split screen is enough.

- **Hosting:** in the **Custom Multiplayer Game** window, pick **Tag** under **Starting game mode**.
- **In your own world:** open **Mods** in the pause menu, switch **Tag** on and load the world again. Then type `mode tag` in the console (F6). `mode none` ends the game.

**What friends without mods see.** They play along like everybody else. They see the green colour, the missing outfit and the banners, they are brought to the host, and they can be "it". A short round has been played with a joined player who had no mods. They don't have the console or the settings: the host starts the game and chooses.

## How a round runs

The game is always in one of four phases:

| Phase | What happens | What comes next |
|---|---|---|
| `wait` | There are fewer than two players. A banner says so | A second player is there |
| `gather` | Before the first round, everyone is brought to the host | All have arrived, or 15 seconds are over |
| `play` | One player is "it", and the others collect a point for each second | The round length is over, 3 minutes unless the host chose another |
| `rest` | The banner shows who won | After 15 seconds the next round begins |

After the start of a round there are 5 seconds in which nobody can be tagged. A new "it" has to wait 3 seconds before they can tag, and the old one can't be tagged for 5 seconds. Without these times, two players who stand together would tag each other back and forth.

## The files

```
tag/
  wobblyscript.json
  shared/rules.lua
  server/main.lua
```

`wobblyscript.json` describes the pack. `rules.lua` has the rules that can be worked out from numbers and names alone. `main.lua` does everything that needs the game: it looks where players are, colours them and shows banners. Rules in a file of their own are easier to find, and you can check them without starting a round.

You can read the complete files on GitHub, in [Packs/tag](https://github.com/Wobbly-CWAN/WobblyScript/tree/v1.2.0/Packs/tag).
<!-- WAITS: this link works once 1.2.0 is released under the tag v1.2.0. -->

## Settings for the host

The pack has four settings. Each is one line in `wobblyscript.json`. This one is the round length:

```json
    { "id": "minutes", "name": "Round length", "type": "choice", "values": ["2", "3", "5", "10"], "labels": ["2 min", "3 min", "5 min", "10 min"], "default": "3" },
```

A `choice` lets the host pick one of the `values`, and `labels` is what the host reads. There are two other types: `toggle` is on or off, and `number` is a whole number between a smallest and a largest one. Tag has no number setting, but [the race](lua-vehicles-and-camera.md#let-the-host-choose-the-laps) has one. WobblyScript shows the settings in the game, so the pack needs no menu of its own.

When a round begins, `server/main.lua` reads the setting:

```lua
  S.length = tonumber(settings.minutes) * 60
```

A choice is always text, also when it looks like a number. `tonumber` makes a number of it, and `* 60` turns minutes into seconds.

## Rules without the game

This is how `shared/rules.lua` decides how many players are "it":

```lua
function rules.it_count(n)
  if n >= 13 then return 3 end
  if n >= 7 then return 2 end
  return 1
end
```

`return` ends the function, so the first line that fits decides. The file collects its functions in a table called `rules` and gives that table back in its last line, `return rules`. `main.lua` fetches it:

```lua
local rules = require("shared/rules")
```

From there on it can write `rules.it_count(5)`. The second important rule says when two players touch. It's in `shared/rules.lua` too:

```lua
function rules.touches(a, b, seated)
  local dx, dz = a.x - b.x, a.z - b.z
  local reach = seated and 3.0 or 1.2
  return dx * dx + dz * dz <= reach * reach and math.abs(a.y - b.y) <= 1.8
end
```

`a` and `b` are two positions. `dx` and `dz` say how far apart they are along the ground, and the last line compares that with the reach. (`dx * dx + dz * dz` is the distance multiplied by itself, so the reach is multiplied by itself as well.) The height is checked separately: up to 1.8 metres.

`seated and 3.0 or 1.2` is a short way to write an `if`: 3.0 when the runner sits in something, otherwise 1.2. A player in a truck is further from its side than one who stands beside you.

## What the game remembers

All that belongs to one game is in one table, `S`. It's made new each time the mode starts, so nothing is left over from the last game. When a player joins, `server/main.lua` makes a table for them, `P`, and puts it into `S.players`:

```lua
  local P = { id = h.id, n = tonumber(h.id), h = h, name = rules.fit(h.name), score = 0, wait_until = 0, safe_until = 0, returns = 0 }
  S.players[P.id] = P
```

`h` is the player as WobblyScript gives it to you, with calls such as `h:tint(...)`. Around it, Tag keeps its own facts: the `score`, when this player may tag again (`wait_until`), and until when nobody can tag them (`safe_until`). `rules.fit` shortens a name that is too wide for a banner.

## A look ten times a second

Tag doesn't wait for one long round to end. It looks at the game again and again, and each look does a small piece of work. These are the last lines of `on_start` in `server/main.lua`:

```lua
  players.left:connect(function(h) remove(S, h.id) end)
  begin_round(S)
  task.every(TICK, function() tick(S) end)
```

`TICK` is 0.1, so `tick` runs ten times a second. It first works out how much time has passed since the last look:

```lua
local function tick(S)
  local now = time.now()
  local dt = math.min(now - S.last, 0.5)
  S.last = now
```

`time.now()` is a clock that counts seconds. `dt` is the time since the last look, and never more than half a second, so that nobody gets a lot of points at once when the game stood still for a moment.

After that, `tick` reads where everybody is and does what the phase asks for. This is a part of it:

```lua
  elseif S.phase == "wait" then
    if #in_play_list(S) >= 2 then begin_round(S) end
  elseif S.phase == "play" then
    play(S, now, dt)
```

To go to another phase, the script writes another word into `S.phase`. The next look then does something else. This is a good pattern for any game with rounds.

During `play`, each player goes into one of two lists. The runners also get their points here:

```lua
      if P.it then
        its[#its + 1] = P
      else
        runners[#runners + 1] = P
        P.score = P.score + dt
      end
```

`its[#its + 1] = P` puts `P` at the end of the list. Because `dt` is added at each look, a second of freedom is one point.

## Who is it

Two short functions in `server/main.lua` give the role to a player and take it away:

```lua
local function make_it(P, now)
  P.it = true
  P.wait_until = now + TAGGER_WAIT
  P.h:tint(GREEN)
  if bare then P.h:hide_outfit() end
end

local function drop_it(P)
  P.it = false
  P.h:tint(nil)
  P.h:show_outfit()
end
```

`bare` is the host's setting for the outfit. Every part of the script that changes the role uses these two, so the colour always fits the role.

`P.wait_until = now + TAGGER_WAIT` stores a moment in the future. Later, `now >= it.wait_until` asks whether it has come. With this pattern you can give each player a time limit of their own without starting a timer for each.

## The touch

This function in `server/main.lua` gets the two lists and looks for a tag:

```lua
local function touches(now, its, runners)
  local changed = false
  for i = 1, #its do
    local it = its[i]
    if now >= it.wait_until then
      local best, best_d, able = nil, nil, nil
      for j = 1, #runners do
        local P = runners[j]
        -- The widest reach first: the rest is only asked about someone that close.
        if now >= P.safe_until and rules.touches(it.at, P.at, true) then
          if able == nil then able = not (it.h.is_seated or it.h.is_knocked_out or it.h.is_dead) end
          if not able then break end
          local d = it.at:distance_to(P.at)
          if (not best or d < best_d) and rules.touches(it.at, P.at, P.h.is_seated) and not P.h.is_dead then
            best, best_d = j, d
          end
        end
      end
      if best then
        make_it(table.remove(runners, best), now)
        drop_it(it)
        it.safe_until = now + OLD_IT_SAFE
        changed = true
      end
    end
  end
  return changed
end
```

Read it from the outside in:

1. The outer `for` goes through everyone who is "it", and leaves out those who still have to wait.
2. The inner `for` goes through the runners. It leaves out those who are safe or too far away.
3. `able` says whether "it" can tag at all: not while sitting, knocked out or dead.
4. If several runners are in reach, `best` keeps the number of the nearest one. It's the same idea as finding the winner in [Your first Lua script](lua-first-script.md#what-each-part-does).
5. `if best` is the tag itself. The runner leaves the list and becomes "it", the old one is free again and safe for 5 seconds.

`P.at` is the player's `body_position`, the middle of the body, read once at the start of each look. [Feet and body](lua-places.md#feet-and-body) explains the difference to `position`.

## Banners that don't pile up

Banners are shown one after the other, about 4 seconds each. In a fast game, an old "is it!" could still be waiting when the next tag has happened. So `server/main.lua` sends its banners through one function:

```lua
local function say(S, key, text)
  local at = due(S, key)
  S.due[key] = at
  S.last_due = math.max(S.last_due, at)
  players.banner(text, { replace = key })
  return at
end
```

The important part is `{ replace = key }`. A banner with the same key that is still waiting is replaced by the new one. Tag has two keys: `"it"` for who is "it", and `"clock"` for the time and the score. `due` works out when the banner will be seen. The 5 seconds to run count from that moment, not from when the script sent it.

## The end

When the time is over, `server/main.lua` shows the result, takes the colours off and changes the phase:

```lua
  local line = rules.score_line(rules.ranking(scores_of(S)))
  if line then say(S, "clock", line) end       -- before the colours go
  no_its(S)
  S.phase = "rest"
```

`rules.ranking` sorts the scores, and `rules.score_line` makes the text, such as "Ann wins with 142! Bob 98, Cy 40". Two players who are at most one point apart share the win.

Tag never calls `modes.stop`. It plays round after round until the host ends it. Then `on_stop` shows "Tag is over", with the best scores if the round had been running for at least 30 seconds.

## When something unexpected happens

Much of `main.lua` is there for the moments that don't go as planned. Ask the same questions about your own game:

- **"It" leaves the game,** or stays dead for 15 seconds. A runner is picked at random and takes over.
- **Somebody joins in the middle.** They start with 0 points and are safe for 5 seconds.
- **Only one player is left.** After 5 seconds the round ends, and the phase is `wait` again.
- **Somebody runs away.** Outside the play area they are brought back after 8 seconds, up to three times in a round. After that they're out until they come back.
- **There is no room to gather.** Then nobody is moved, there is no play area, and a banner says why.

## Try three changes

Make a copy first. Put the three files into `CWAN/scripts/tag/` in your game folder, in the same folders as above. Your copy then takes the place of the Tag that comes with WobblyScript. To get that one back, delete your copy. Load the world again after each change.

**1. Orange instead of green.** In `server/main.lua`, find this line near the top:

```lua
local GREEN = color.rgb(0.1, 1, 0.1)
```

Change it to:

```lua
local GREEN = color.orange
```

The first banner still says green. Find this line further down:

```lua
    say(S, "clock", "Tag! Green is it. Don't let green touch you")
```

Change it to:

```lua
    say(S, "clock", "Tag! Orange is it. Don't let orange touch you")
```

The name `GREEN` doesn't fit any more. It stands in two places, and the script works the same when you rename both.

**2. Two who are "it" from 4 players on.** In `shared/rules.lua`, find:

```lua
  if n >= 7 then return 2 end
```

Change it to:

```lua
  if n >= 4 then return 2 end
```

**3. Being tagged costs 10 points.** In `server/main.lua`, in the function `touches`, find:

```lua
        make_it(table.remove(runners, best), now)
```

Put these three lines in its place:

```lua
        local tagged = table.remove(runners, best)
        tagged.score = math.max(0, tagged.score - 10)
        make_it(tagged, now)
```

`math.max(0, ...)` takes the larger of the two numbers, so a score never goes below 0.

If your copy doesn't start, `ws list` in the console shows why. [When a Lua script doesn't work](lua-testing.md) helps with the rest.

Next: [Doors, lamps and buttons: a clubhouse](lua-map-things.md), if you play with Build Mode. Otherwise go on to [When a Lua script doesn't work](lua-testing.md), which has a list of things to check before you give your game to friends.
