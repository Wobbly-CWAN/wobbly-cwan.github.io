# Script calls: Test Mod 1.0.0

Format: 2

## test.thing 1

### class test.thing.lamp
- since: 1.0.0

Text.

### test.thing.lamp.name -> string
- since: 1.0.0
- works for: everyone

Text.

### test.thing.lamp.color -> color
- since: 1.0.0
- works for: everyone
- set: host
- needs: test.paint
- cheats: on

Text.

### test.thing.lamp.watts -> number
- since: 1.0.0
- works for: everyone
- needs: test.paint

Text.

### test.thing.lamp:switch(on: boolean) -> boolean
- since: 1.0.0
- works for: host

Text.

### event test.thing.lamp.lit(lamp: test.thing.lamp)
- since: 1.0.0
- works for: everyone

Text.
