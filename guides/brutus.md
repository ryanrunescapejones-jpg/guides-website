---
title: Brutus
seo_title: "Brutus OSRS Guide – Easiest Boss for New Players"
description: Looking to get into PvM in Old School RuneScape but not sure where to start? This Brutus guide covers the basics of OSRS's easiest entry-level boss.
category: bosses
updated: 2026-12-27
icon: beef
intro: Brutus is Old School RuneScape's easiest boss. PvM has historically been reserved for only the sweatiest of nerds, but now literally anyone can get involved and start learning some real mechanics pretty much straight off Tutorial Island.
glance:
  Difficulty: Beginner
  Where: Lumbridge cow field
  Quest needed: The Ides of Milk
  Free-to-play: "Yes"
  Combat level: 30
  Hitpoints: 58
  Weak to: Earth spells
  Max hit: 3 normal, 19 special
short:
  - Do **The Ides of Milk** first. It's the only thing you need.
  - Use Melee, Ranged or Magic, and bring **as much food as you can fit**.
  - "**Snort:** step back one tile. Wait for the puff of smoke, then click back on the boss."
  - "**Growl:** he's about to charge. Run two tiles out of the way, to the side."
  - Got 43 Prayer? **Protect from Melee** blocks his normal attacks, but not those two.
video:
  id: 2GuzM_7hUZY
  title: The ONLY Brutus Guide you NEED (OSRS COW BOSS)
  date: 2026-03-06
next: [scurrius]
sources:
  Brutus: https://oldschool.runescape.wiki/w/Brutus
  Brutus strategies: https://oldschool.runescape.wiki/w/Brutus/Strategies
  The Ides of Milk: https://oldschool.runescape.wiki/w/The_Ides_of_Milk
  Cowbell amulet: https://oldschool.runescape.wiki/w/Cowbell_amulet
  Yew shortbow: https://oldschool.runescape.wiki/w/Yew_shortbow
  Maple shortbow: https://oldschool.runescape.wiki/w/Maple_shortbow
  Earth Strike: https://oldschool.runescape.wiki/w/Earth_Strike
---

## Before you go

If you're looking at getting into PvM and have no idea where to start, this is the boss for you. Even if you feel extremely over-levelled, it's worth trying this out to get a feel for basic mechanics.

The only prerequisite is **The Ides of Milk** quest. You'll kill Brutus once during it, so this guide can help you out there too.

To start the quest, talk to Cassius by the pond in Lumbridge, just south of the windmill. It has no requirements.

## Gear

You can kill Brutus with Melee, Ranged or Magic. This is the bare minimum:

| Style | Weapon | Level to use it |
|---|---|---|
| Melee | {icon:adamantScimitar} Adamant scimitar | 30 Attack |
| Magic | {icon:staffOfEarth} Staff of earth, with air and mind runes | 9 Magic, for Earth Strike |
| Ranged | {icon:yewShortbow} Yew shortbow (members) with the best arrows you can afford | 40 Ranged |

**Which arrows?** Rune arrows are overkill. Anything between steel and adamant is the sweet spot between price and performance at this level.

**On free-to-play?** The yew shortbow is members only. Use a maple shortbow instead, at 30 Ranged.

The rest of your gear is going to make barely any impact. Just wear the best gear you've got for whatever combat style you have.

### Inventory

- As much food as you can fit. The higher healing the better.
- Your **cowbell amulet**, once you've completed the quest. Ringing it speeds up the respawn time.

## Getting there

1. Go to the **Lumbridge cow field** and find Gillie Groats.
2. Go through the gate just **north-east of her** to start the fight.

After the quest, Gillie gives you the cowbell amulet. Put air runes on it and it teleports you to the cow field.

Ring it straight after a kill. Brutus comes back in about 8 seconds instead of 22.

## The fight

You'll be avoiding most of the damage here by using movement.

| Attack | Max hit | What to do |
|---|---|---|
| Normal attack | 3 | {icon:protectFromMelee} Eat through it, or use Protect from Melee |
| Snort (ground slam) | 19 | Step back one tile |
| Growl (charge) | 19 | Run two tiles to the side |

### Normal attacks

These will damage you, but they don't hit too hard and they're super easy to eat through. With a high enough Defence level and some half decent gear, most of these will be 0s.

If you have 43 Prayer, Protect from Melee protects against all damage from the normal attacks. It won't stop the snort or the growl.

### The snort: step back

The snort is a ground slam that you need to step back for.

```mechanic
name: snort
alt: Brutus snorts at tick 0. The player steps back one tile, the three tiles in front of Brutus are hit at tick 4, then the player steps back in.
grid: [7, 6]
boss: {icon: beef, size: 3, at: [2, 0]}
player: [3, 3]
ticks:
  - {text: He snorts, say: "*snorts*", warn: [[2, 3], [3, 3], [4, 3]]}
  - {text: Step back one tile, player: [3, 4], warn: [[2, 3], [3, 3], [4, 3]]}
  - {text: Wait, warn: [[2, 3], [3, 3], [4, 3]]}
  - {text: Wait, warn: [[2, 3], [3, 3], [4, 3]]}
  - {text: Puff of smoke, hit: [[2, 3], [3, 3], [4, 3]], smoke: true}
  - {text: Click back on him, player: [3, 3]}
```

1. As soon as you see that snort, click **one tile behind your character**.
2. Brutus will stomp on the ground in front of him. **Wait for the big puff of smoke** to appear.
3. Click back on the boss.

You'll avoid all damage if you do this right.

### The growl: sidestep

He's going to charge directly at you. Run **two tiles out of the way**, to the side.

```mechanic
name: growl
alt: Brutus growls at tick 0. The player runs two tiles to the side, Brutus charges four tiles forward at tick 3 and misses, then the player attacks again.
grid: [7, 7]
boss: {icon: beef, size: 3, at: [2, 0]}
player: [3, 3]
ticks:
  - {text: He growls, say: "*growls*", warn: [[2, 3], [3, 3], [4, 3], [2, 4], [3, 4], [4, 4], [2, 5], [3, 5], [4, 5], [2, 6], [3, 6], [4, 6]]}
  - {text: Run two tiles, player: [5, 3], warn: [[2, 3], [3, 3], [4, 3], [2, 4], [3, 4], [4, 4], [2, 5], [3, 5], [4, 5], [2, 6], [3, 6], [4, 6]]}
  - {text: Wait, warn: [[2, 3], [3, 3], [4, 3], [2, 4], [3, 4], [4, 4], [2, 5], [3, 5], [4, 5], [2, 6], [3, 6], [4, 6]]}
  - {text: He charges past, boss: [2, 4], hit: [[2, 3], [3, 3], [4, 3], [2, 4], [3, 4], [4, 4], [2, 5], [3, 5], [4, 5], [2, 6], [3, 6], [4, 6]]}
  - {text: Click back on him, player: [5, 4]}
```

### New to tiles and movement?

This boss is a great introduction to it. The **Tile Indicators** plugin on RuneLite is super handy for working this out.

## Combat achievements

This is a great place to pick up your first combat achievements. You can definitely get the basic ones for kill count.

| Achievement | Tier | What to do |
|---|---|---|
| Brutus Novice | Easy | Kill Brutus |
| Brutus Champion | Medium | Kill him 10 times |
| Beef vs Beef | Medium | Kill him with nothing equipped, and without eating or drinking |
| Smarter than a Cow | Hard | Kill him without being attacked |
| Brutus Speed-Trialist | Elite | Kill him in under 2 seconds |

**Beef vs Beef** is the one that will test you as a low level player. It really makes you demonstrate that you've mastered basic movement mechanics.

**Brutus Speed-Trialist** is where it gets spicy. It's usually reliant on some spicy special attack weapons, like the crystal halberd or a Voidwaker.

## Loot

Every kill drops bull bones and at least one raw t-bone steak. These are the drops to look out for:

| Drop | What it is | Chance per kill |
|---|---|---|
| {icon:mooleta} Mooleta | Off-hand for Melee | 1 in 30 |
| {icon:bottomlessMilkBucketEmpty} Bottomless milk bucket | Holds milk | 1 in 37.5 |
| {icon:cowSlippers1} Cow slippers | Footwear | 1 in 150 |
| {icon:beef} Beef | Pet | 1 in 1,000 |

## Common questions

### Can free-to-play players kill Brutus?

Yes. The quest, the boss and the cowbell amulet are all free-to-play.

### What is Brutus weak to?

Earth spells. That makes the staff of earth a good pick at low levels.

### I'm still struggling. What now?

If you're struggling with this boss, or any others, get on the [Discord server](https://discord.com/invite/3hx3jBcs7Z). There are no stupid questions.
