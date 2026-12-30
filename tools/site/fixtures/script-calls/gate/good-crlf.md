# Script calls: Test Mod 1.0.0

## test.thing 1

Things a test pack can do.

### test.thing.poke(target: player, strength?: number, options?: {reason?: string, done?: function(ok: boolean, why?: string)}) -> boolean, string?
- since: 1.0.0
- works for: everyone
- needs: test.thing

Pokes a player; returns true, or false and why.

An example:

```lua
### not a heading
## nor this
```

### test.thing.count() -> number
- since: 1.0.0
- works for: host
- needs: test.thing

How many pokes there were.

### event test.thing.poked(player: player)
- since: 1.0.0
- works for: everyone
- needs: test.thing

A player was poked.

### test.thing.last -> player?
- since: 1.0.0
- works for: everyone
- needs: test.thing

The player poked last.
