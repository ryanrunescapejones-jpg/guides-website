---
title: Scurrius
seo_title: "Scurrius OSRS Guide – The Rat King for Beginners"
description: New to OSRS bossing? This Scurrius guide covers the gear to bring, how to dodge the falling debris, and your first prayer switches against the Rat King.
category: bosses
group: false
updated: 2026-12-27
icon: scurry
intro: Scurrius is a low-level boss, designed to be any OSRS noob's first PvM encounter. He's a great place to begin your journey into Old School RuneScape bossing, and I'm going to show you everything you need to know to tackle him.
glance:
  Difficulty: Beginner
  Where: Varrock Sewers
  Quest needed: None
  Free-to-play: "No"
  Suggested stats: 50+ combat stats, 43 Prayer
  Combat level: 200
  Hitpoints: 500 solo
  Max hit: 13 attacks, 22 falling debris
short:
  - Wear adamant or proselyte, green d'hide or mystic. Bring **5 prayer potions** and fill the rest with food.
  - Right-click the broken bars and pick the **private instance**.
  - Keep **Protect from Melee** up, and step off any **shadow** on the floor.
  - "**Green cheese:** pray Ranged. **Lightning bolt:** pray Magic. Then go back to Melee."
  - Rats die in **one hit**, so clear them.
video:
  id: agJ_R6m0o3k
  title: OSRS Scurrius Ultimate Quick Guide FOR NOOBS (best first boss)
  date: 2024-07-03
sources:
  Scurrius: https://oldschool.runescape.wiki/w/Scurrius
  Scurrius strategies: https://oldschool.runescape.wiki/w/Scurrius/Strategies
  Perfect Scurrius: https://oldschool.runescape.wiki/w/Perfect_Scurrius
  Food Pile: https://oldschool.runescape.wiki/w/Food_Pile
  Historian Aldo: https://oldschool.runescape.wiki/w/Historian_Aldo
  Rat bone weapons: https://oldschool.runescape.wiki/w/Rat_bone_weapons
  Bone mace: https://oldschool.runescape.wiki/w/Bone_mace
  Bone shortbow: https://oldschool.runescape.wiki/w/Bone_shortbow
  Bone staff: https://oldschool.runescape.wiki/w/Bone_staff
  Dragon scimitar: https://oldschool.runescape.wiki/w/Dragon_scimitar
  Magic shortbow: https://oldschool.runescape.wiki/w/Magic_shortbow
  Mystic air staff: https://oldschool.runescape.wiki/w/Mystic_air_staff
  Mystic robes: https://oldschool.runescape.wiki/w/Mystic_robes
  Green d'hide body: https://oldschool.runescape.wiki/w/Green_d'hide_body
  Adamant platebody: https://oldschool.runescape.wiki/w/Adamant_platebody
  Proselyte armour: https://oldschool.runescape.wiki/w/Proselyte_armour
  Wind Blast: https://oldschool.runescape.wiki/w/Wind_Blast
  Solo hitpoints: https://www.tonsofxp.com/blog/osrs-scurrius-guide
---

## Before you go

There's no quest to do first, but you do need to be a member.

Aim for about 50 in your combat stats, and **43 Prayer**. That gives you all three protection prayers, and you'll use every one of them here.

Never killed a boss before? [Brutus](/brutus/) is an easier place to learn how to move.

## Gear

All three combat styles are viable at Scurrius. This is the minimum I'd bring:

| Style | Weapon | Armour |
|---|---|---|
| Melee | {icon:runeScimitar} Rune or dragon weapon, a scimitar ideally | Full adamant, or proselyte for the prayer bonus |
| Ranged | {icon:yewShortbow} Yew or magic shortbow, with adamant arrows | Full green dragonhide |
| Magic | {icon:staffOfAir} Mystic or regular air staff | Full mystic |

**What levels is that?** The dragon scimitar needs 60 Attack and Monkey Madness I. The magic shortbow needs 50 Ranged. The green d'hide body needs 40 Defence and Dragon Slayer I.

**Adamant or proselyte?** Both need 30 Defence. Proselyte also needs 20 Prayer and The Slug Menace quest, but its prayer bonus makes your prayer points last longer. You'll be praying the whole fight, so wear it if you've got it.

**Which runes?** The air staff covers your air runes, so bring the best catalytic rune for your spell. For Wind Blast, at 41 Magic, that's death runes.

After that, fill up your slots with accessories for your attack style. Whatever you've got will do. Your bonuses aren't too important on this boss. Mastering the mechanics is what will get you the kills!

### Inventory

- **5 prayer potions** for your first time
- An emergency teleport, just in case
- Stat boosting potions for your attack style, if you have them. They're not essential.
- Fill the rest up with food. Lobsters are fine.

## Getting there

1. Go down the manhole just **east of Varrock Palace** into the Varrock Sewers.
2. Head **east** until you find the broken bars. That's the entrance to his lair.
3. **Right-click the bars** and choose the private instance. It's free.

Don't solo him in the public room. He has three times the Hitpoints in there and hits harder.

## The fight

Scurrius loops between two phases until you get him low, then throws everything at you at once.

| Attack | Max hit | What to do |
|---|---|---|
| Tail swipe | 13 | {icon:protectFromMelee} Protect from Melee |
| Lightning bolt | 8 | {icon:protectFromMagic} Protect from Magic |
| Green cheese | 7 | {icon:protectFromMissiles} Protect from Missiles |
| Falling debris | 22 | Step off the shadow |

These are the numbers for the private instance.

### Phase 1: melee and falling debris

He only uses his melee attack here, so keep **Protect from Melee** up the whole time. Keep an eye on your prayer points and sip a potion if they're dropping low.

You'll also have to deal with the falling debris. Watch out for the **shadows on the floor**. One of them is always on the tile you're standing on.

```mechanic
name: debris
alt: Shadows appear on the floor at tick 0, one of them under the player. The player steps one tile to the side, stays next to Scurrius, and the debris lands on the empty tiles.
grid: [7, 6]
floor: stone
boss: {icon: scurry, size: 3, at: [2, 0]}
player: [3, 3]
ticks:
  - {text: Shadows appear, warn: [[3, 3], [1, 2], [6, 1], [5, 4], [1, 5]]}
  - {text: Step off the shadow, player: [4, 3], warn: [[3, 3], [1, 2], [6, 1], [5, 4], [1, 5]]}
  - {text: Keep attacking, warn: [[3, 3], [1, 2], [6, 1], [5, 4], [1, 5]]}
  - {text: Keep attacking, warn: [[3, 3], [1, 2], [6, 1], [5, 4], [1, 5]]}
  - {text: Debris lands, hit: [[3, 3], [1, 2], [6, 1], [5, 4], [1, 5]], smoke: true}
  - {text: Carry on}
```

**Click once with purpose.** Avoid spamming clicks. It doesn't matter too much for this fight, but it's great practice for end-game PvM, where you need to be precise at a much faster pace.

### Phase 2: the cheese piles

At about 80% health, Scurrius goes to the cheese piles to heal up. Whilst he's there, the little minions on his back attack you instead.

- **Green cheese:** pray Ranged.
- **Lightning bolt:** pray Magic.

```mechanic
name: prayers
alt: The player stands next to Scurrius. A blue lightning aura surrounds Scurrius and the player turns on Protect from Magic. The lightning bolt hits for 0, which is the cue to get ready for the next one. A green cheese aura surrounds him, the player turns on Protect from Missiles, and that hits for 0 too. When he stops eating, the player goes back to Protect from Melee.
count: false
grid: [5, 6]
floor: stone
boss: {icon: scurry, size: 3, at: [1, 1]}
player: [2, 4]
ticks:
  - {text: Watch for the aura, pray: melee}
  - {text: "Lightning aura: Magic", pray: magic, aura: lightning}
  - {text: "Lightning aura: Magic", shoot: {what: lightning, ticks: 1}}
  - {text: "0! Ready for the next"}
  - {text: "0! Ready for the next"}
  - {text: "Cheese aura: Ranged", pray: ranged, aura: cheese}
  - {text: "Cheese aura: Ranged", shoot: {what: cheese, ticks: 1}}
  - {text: "0! Ready for the next"}
  - {text: "0! Ready for the next"}
  - {text: "Stopped eating? Melee", pray: melee}
```

Turn the prayer on when the lightning or cheese **aura surrounds Scurrius**. Once you see the **0 hitsplat**, you can get ready for the next one.

This might be your first introduction to prayer switching, but don't panic. You have until the projectile **hits you** to get the correct prayer up. If you're keeping your distance with Ranged or Magic, you'll have more time to react than a melee fighter.

Something that really helped me when I was first learning is to **say the type of attack out loud**.

After a while he'll finish eating and go back to melee. Put **Protect from Melee** back on and fight him the same as you did at the start.

### The rats

Sometimes he'll summon six giant rats. They're a guaranteed one hit kill, so they're worth taking care of unless you're super close to the end of the fight.

### Phase 3: everything at once

Below 30% health he returns to the centre. Now it's lightning, cheese, falling debris and rats, all at the same time.

1. Keep **Protect from Melee** up. The rats are still biting you.
2. Only switch to Ranged or Magic if you spot the cheese or lightning coming at you.
3. Move out of the shadows with purpose. The debris can fall several times in a row.
4. Click on the rats one after the other.

```mechanic
name: enrage
alt: Scurrius is in the centre of the room. A shadow appears under the player, who steps off it. A cheese aura surrounds Scurrius, so the player turns on Protect from Missiles and blocks it as the debris lands. Six rats appear and the player goes back to Protect from Melee, killing them one after the other with one hit each, while blocking a lightning bolt and dodging more debris.
count: false
grid: [7, 7]
floor: stone
boss: {icon: scurry, size: 3, at: [2, 2]}
adds: {icon: brineRatIcon, size: 2, hp: 15}
player: [3, 5]
ticks:
  - {text: Keep Melee up, pray: melee}
  - {text: "Shadow under you!", warn: [[3, 5], [0, 1], [5, 1], [1, 3], [6, 4], [5, 6]]}
  - {text: One click off it, player: [2, 5], warn: [[3, 5], [0, 1], [5, 1], [1, 3], [6, 4], [5, 6]]}
  - {text: "Cheese aura: Ranged", pray: ranged, aura: cheese, warn: [[3, 5], [0, 1], [5, 1], [1, 3], [6, 4], [5, 6]]}
  - {text: "Cheese aura: Ranged", shoot: {what: cheese, ticks: 1}, hit: [[3, 5], [0, 1], [5, 1], [1, 3], [6, 4], [5, 6]], smoke: true}
  - {text: "0! Ready for the next"}
  - {text: "Rats! Back to Melee", pray: melee, adds: [[0, 0], [5, 0], [0, 2], [5, 2], [0, 5], [5, 5]]}
  - {text: One hit each, adds: [[0, 0], [5, 1], [0, 3], [5, 3], [0, 5], [3, 5]], kill: [4]}
  - {text: One hit each, adds: [[0, 1], [5, 2], [0, 4], [5, 4], ~, [3, 5]], kill: [5]}
  - {text: "Lightning aura: Magic", pray: magic, aura: lightning, adds: [[0, 2], [5, 3], [0, 4], [4, 5], ~, ~], kill: [2], warn: [[2, 5], [6, 1], [1, 1], [0, 6], [5, 0]]}
  - {text: Move off the shadow, player: [3, 5], shoot: {what: lightning, ticks: 1}, warn: [[2, 5], [6, 1], [1, 1], [0, 6], [5, 0]]}
  - {text: "0! Ready for the next", adds: [[0, 3], [5, 3], ~, [4, 5], ~, ~], kill: [3], warn: [[2, 5], [6, 1], [1, 1], [0, 6], [5, 0]]}
  - {text: Back to Melee, pray: melee, adds: [[0, 4], [4, 5], ~, ~, ~, ~], kill: [1], hit: [[2, 5], [6, 1], [1, 1], [0, 6], [5, 0]], smoke: true}
  - {text: "Last rat, then the boss", adds: [[1, 5], ~, ~, ~, ~, ~], kill: [0]}
  - {text: Finish him off}
```

### After the kill

Low on health? Eat the cheese at the edge of the room to **restore all your Hitpoints**. You can do this every 10 minutes, but only out of combat, so finish off any leftover rats first.

## Combat achievements

| Achievement | Tier | What to do |
|---|---|---|
| Scurrius Novice | Easy | Kill Scurrius |
| Sit Rat | Easy | Finish him off with a rat bone weapon in a private instance |
| Scurrius Champion | Medium | Kill him 10 times |
| Efficient Pest Control | Medium | Kill 6 giant rats in his lair within 3 seconds |
| Perfect Scurrius | Medium | Private instance, no damage from his tail or the debris, and every cheese and bolt prayed correctly |

## Loot

These are the drops to look out for:

| Drop | What it is | Chance per kill |
|---|---|---|
| {icon:scurriusSpine} Scurrius' spine | Makes a rat bone weapon | 1 in 33 |
| {icon:scurry} Scurry | Pet | 1 in 3,000 |

### Use your first spine on a weapon

Rat bone weapons add 10 to your max hit against Scurrius, which makes them best in slot for this fight. They only work on rats. You need level 50 in Attack, Ranged or Magic to use one, so pick the one for your style:

| Weapon | Combine the spine with | Level to make it |
|---|---|---|
| {icon:boneMace} Bone mace | Rune mace | 35 Smithing |
| {icon:boneShortbow} Bone shortbow | Yew shortbow | 35 Fletching |
| {icon:boneStaff} Bone staff | Battlestaff and 1,000 chaos runes | 35 Crafting |

Don't have the level to make it? Historian Aldo, just outside the lair, will do it for 50,000 coins. He'll also swap spare spines for combat XP.

## Common questions

### Can I fight Scurrius with friends?

Yes, in the public room. He has three times the Hitpoints there, and only one player can get a spine from each kill.

### What is Scurrius weak to?

Nothing in particular, so use whichever combat style you like. A rat bone weapon is the real upgrade.

### Where can I use prayer switching next?

In your first raid. Entry mode [Tombs of Amascut](/tombs-of-amascut/) uses the same skill.

### What happens if I die?

Your grave appears next to Historian Aldo, just outside the lair.

### I'm still struggling. What now?

If you're struggling with this boss, or any others, get on the [Discord server](https://discord.com/invite/3hx3jBcs7Z). There are no stupid questions.
