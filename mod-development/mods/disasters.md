---
title: How Disasters works
---

# How Disasters works

[Disasters](https://github.com/Wobbly-CWAN/Disasters) brings tornados, floods, tsunamis, a power plant meltdown and a storm sea to the island. The README says how to play it. This page is for people who want to extend it, build something similar, or know why it behaves as it does.

## What it's for

A disaster should look frightening and be fun to get caught in. You're meant to run, hide, fail, and laugh about it. It doesn't have to be realistic, but it has to look believable: a tornado grows and fades instead of popping up, and a boat rolls because of the wave that hits it.

It leaves a few things alone on purpose:

- **Buildings don't break.** Get indoors and a tornado can't take you.
- **It's forgiving.** Falls don't hurt, and if you drown you come back on dry land. Your plane isn't protected in the same way.
- **It isn't a cheat.** It gives you nothing, so it has its own page and its own switch in each world.

## How it works

One part of the mod decides when something happens. There's a single clock for all disasters: when it runs out, the mod draws which kind comes. Adding a new kind therefore doesn't mean more disasters, only more variety. The power plant meltdown is the exception: it isn't on the clock, and comes only when a player starts it.

A tornado is a moving place with wind around it. Far out the wind drags, closer in it lifts, and in the middle it takes over whatever it has caught. The funnel, dust and flying junk are drawn on top and don't push anything.

The sea is a surface of its own, laid over the game's flat one. Boats, swimmers and floating things all ask it the same question: how high is the water here, right now? A flood raises that surface, and the waves come along with it. Nobody scripts a boat to roll over. It rolls because it met a wave at a bad angle.

The part that makes the waves doesn't know that disasters exist. A tornado or a flood brings a storm, and the sea answers to the storm, just as it does to the game's own bad weather.

## What we learned about the game

**You can't push a player who is walking.** While someone holds the stick, the game sets their speed itself, many times a second, and your push is gone. The wind has to knock them over first.

**The sea is one flat height.** Swimming, splashes, boats and drowning all go by it, and it lies under the whole island. Raise it and you also fill caves and sewers that nobody can see from the street. Players then drown in dry-looking rooms, and those who come back at a low bus stop drown again.

**An empty boat may not be floating.** When nobody is near, the game pins it in place and switches its floating off. Waves do nothing to it until you wake it up.

**Objects get swapped for copies.** The island is divided into squares. When a car or a prop first crosses into another square, the game can replace it with a copy and remove the original. A tornado that remembers what it's carrying has to follow the copy.

**Nothing in the game says "this player is indoors".** The areas that load a building's inside look like an answer, but they reach far out into the street. Looking for a roof overhead and for the game's own indoor lighting works much better.

**Forced weather outlives your mod.** The world's save remembers the weather, so a storm you started can still be there when the world is loaded again. Put it back when you're done.

## Why it behaves this way

**Why is it off in online games?** A friend without the mod would be thrown through the air by something they can't see or hear. We thought about warning them with the game's own effects, but dropped it.

**Why does "No knockouts" in Cheats Menu not protect you?** It did at first. A tornado that passes over you and does nothing looks broken. Now it throws you like anyone else, and you get up as soon as you land.

**Why can a tornado ruin my delivery?** Losing the pizza is part of the game, and you can start the job again. What we don't allow is a job that can neither be finished nor failed, so things a job needs come back when they land out of reach.

**Why isn't everything back in its place afterwards?** We're strict about your own vehicles, money and progress. Chairs and barrels are another matter. Putting every one back exactly would take a lot of code to fix something hardly anyone notices, and the game replaces most of them by itself.
