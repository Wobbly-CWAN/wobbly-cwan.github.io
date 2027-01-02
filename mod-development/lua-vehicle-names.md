---
title: Vehicle names for Lua scripts
---

# Vehicle names for Lua scripts

A vehicle's name goes into [`player:drive`](reference/wobblyscript/lua.md#player:drive), which puts a player at the wheel, or into [`world.spawn`](reference/wobblyscript/lua.md#world.spawn), which sets a vehicle down at a place. Type the name exactly as it is written here, in small letters with underscores. This example gives you a sports car when you type `cmd car` in the console (F6), in a pack with the permissions `world.spawn` and `players.control`.

```lua
commands.register{ id = "car", run = function(player)
  local ok, why = player:drive("sports_car")
  if not ok then return false, why end
end }
```

The list is for game version 1.2. In our tests we drove only some of these vehicles, among them the sports car, the police super car, a plane and a boat. The other names come from the game's list. The second column has the game's own name for each vehicle, spelled as the game spells it.

The [Race pack](https://github.com/Wobbly-CWAN/GameMode-Race/blob/main/packs/race/README.md) uses these names too: type one as the value `vehicle` of start place number 1 on your course, and everybody starts in that vehicle. The same value on a checkpoint changes the vehicle there.

For props and number boards too, see [everything that can be spawned](https://github.com/Wobbly-CWAN/WobblyScript/blob/v1.3.0/docs/spawn-ids.md).

## Land vehicles

| Name to type | The game's own name |
|---|---|
| `ambulance` | Ambulance |
| `bus` | Bus |
| `camper_van` | CamperVan |
| `caveman_car` | CavemanCar |
| `clown_car` | ClownCar |
| `combine_harvester` | Combine Harvester |
| `convertible` | Convertable |
| `delivery_truck` | Delivery Truck |
| `destroyed_car` | Destroyed Car |
| `dump_truck` | DumpTruck |
| `estate` | Estate |
| `fbi` | FBI |
| `fire_truck` | FireTruck |
| `flat_bed` | FlatBed |
| `flat_bed_2` | FlatBed 2 |
| `flying_car` | Flying Car |
| `forklift` | Forklift |
| `formula_wobbly` | FormularWobbly |
| `garbage_truck` | Garbage Truck |
| `go_kart` | Go Kart |
| `golf_cart` | GolfCart |
| `hamster_ball` | Hamster Ball |
| `hatch_back` | HatchBack |
| `hover_board` | HoverBoard |
| `hover_craft` | HoverCraft |
| `ice_cream_truck` | IceCreamTruck |
| `jeep` | Jeep |
| `jelly_car` | JellyCar |
| `lab_race_car` | Lab Race Car |
| `lab_water_bottle` | Lab Water Bottle |
| `limo` | Limo |
| `monster_truck` | MonsterTruck |
| `motor_chopper` | MotorChopper |
| `muscle_car` | Muscle Car |
| `old_car` | Old Car |
| `pickup` | Pickup |
| `pizza_delivery` | Pizza Delivery |
| `police_car` | Police Car |
| `police_super_car` | PoliceSuperCar |
| `quad_bike` | QuadBike |
| `road_roller` | Road Roller |
| `rocket_bike` | Rocket Bike |
| `saloon` | Saloon |
| `scooter` | Scooter |
| `sewer_bike` | SewerBike |
| `space_hopper` | Space Hopper |
| `sports_car` | Sports Car |
| `talking_sofa` | TalkingSofa |
| `taxi` | Taxi |
| `temple_segway` | TempleSegway |
| `three_wheeler` | Three Wheeler |
| `toxic_waste_truck` | Toxic Waste truck |
| `toy_car` | Toy Car |
| `tractor` | Tractor |
| `tree_cutter` | Tree Cutter |
| `water_tank` | Water Tank |
| `wrecking_ball` | Wrecking Ball |

## Air vehicles

| Name to type | The game's own name |
|---|---|
| `fighter_jet` | Fighter jet |
| `fighter_plane` | Fighter Plane |
| `glider` | Glider |
| `helicopter` | Helicopter |
| `helicopter_big` | Helicopter Big |
| `helicopter_police` | Helicopter Police |
| `hot_air_balloon_1` | HotAir Baloon1 |
| `hot_air_balloon_2` | HotAir Baloon2 |
| `large_plane` | Large Plane |
| `rescue_helicopter` | Rescue Helicopter |
| `sea_plane` | Sea Plane |
| `ufo` | UFO |
| `weather_drone` | WeatherDrone |
| `wobbly_plane` | WobblyPlane |
| `yellow_plane` | Yellow Plane |

## Sea vehicles

| Name to type | The game's own name |
|---|---|
| `bumper_boat_1` | BumberBoat1 |
| `bumper_boat_2` | BumberBoat2 |
| `bumper_boat_3` | BumberBoat3 |
| `jet_ski` | JetSki |
| `motor_boat` | MotorBoat |
| `speed_boat` | Speed Boat |
| `transport_boat` | Transport Boat |
| `tug_boat` | TugBoat |
| `yacht` | Yacht |
