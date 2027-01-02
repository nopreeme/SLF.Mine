# SLF.Mine — Shangri-La Frontier in Minecraft

![Minecraft](https://img.shields.io/badge/Minecraft_Java-26.2-brightgreen) ![Data pack](https://img.shields.io/badge/data_pack-format_107-blue) ![Resource pack](https://img.shields.io/badge/resource_pack-format_88-blue)

A data pack and resource pack that turn survival Minecraft into the world of **Shangri-La Frontier**: classes that
evolve, skills you learn by fighting, stats, levels, quests, a currency, and the series' monsters and bosses. It is
all vanilla — no mods — and built from the project's [design document](DESIGN.md).

**What's in it**

- **Classes** that evolve: 8 starting classes and 43 jobs from the series, with an evolution menu
- **Skills learned through play**: focus one, then earn it by attacking, sprinting, jumping or taking hits
- **9 stats**, levels 1–99, and levels 100–150 after the **Altar of Awakening**
- **Monsters** with levels and their own drops: Goblin, Redcap Goblin, Orc, Mud Frog, Ground Sheep, Quad Beetle, Empire Bees and their Queen, General Dullahan, Wyvern Zombies, Crystal Scorpions, the Golden Scorpion, Vorpal Bunny
- **Three area bosses** with 3D bodies (the Ravenous Snake, the Mud Digger, the Humming Lich)
- **The Seven Colossi**: four are in the pack with boss bars (Wethermon, Lycagon, Ctarnidd, Siegwurm); three are
  planned
- **Quests and NPCs** for Firstia and Secondil, Garren's questline, and a quest log
- **Mahni** currency and shops
- **Origins**: the Wanderer's Path, a hard-mode origin with the Dream Penalty; Average Joe; six more origins planned
- **Items**: 69 in the main packs and 28 weapons with 3D held models — see **[ITEMS.md](ITEMS.md)**

---

## Contents

- [Installation](#installation)
- [Getting started](#getting-started)
- [Classes](#classes) · [Skills](#skills) · [Stats and levels](#stats-and-levels) · [Vorpal Soul and Karma](#vorpal-soul-and-karma)
- [Monsters](#monsters) · [Area bosses](#area-bosses) · [The Seven Colossi](#the-seven-colossi)
- [Quests](#quests) · [Mahni and shops](#mahni-and-shops) · [The Diremarsh](#the-diremarsh) · [Origins](#origins)
- [Items and weapons](#items-and-weapons)
- [For server admins](#for-server-admins)
- [For contributors](#for-contributors)
- [Planned](#planned)

---

## Installation

**Just want to play?** [ALPHA.md](ALPHA.md) is the guide to Alpha 1: how to start the world, and the road from Firstia to Thirdrema.

The packs are for **Minecraft Java 26.2** only (they do not load on 1.21.x). Both main packs must be active together.

| Pack | Copy this folder | To |
|---|---|---|
| Resource pack | `resource_pack/` | `.minecraft/resourcepacks/`, then enable it in **Options → Resource Packs** |
| Data pack | `data_pack/` | `<world>/datapacks/`, then run `/reload` |

The 3D weapons used to be a separate pair of packs (`SLF_Weapons`). They are part of the main packs now: remove the old ones.

Worlds using the packs open normally: nothing here uses world generation, so Minecraft does not show its
"experimental settings" warning.

---

## Getting started

```
Join the world
  └─ A white room. Choose an origin: Average Joe, or Wanderer (hard mode)
       └─ Choose a class → you get your class and its starting skills
            └─ Right-click the Status Crystal (always in hotbar slot 9): your status window
                 │  class, level, EXP, health, mana, stats, points and Mahni, with buttons:
                 ├─ [Skills]  focus a skill, then earn it by playing
                 ├─ gold arrows   spend stat points
                 ├─ [Class]   evolve your class once you meet the level
                 └─ [Quests]  your quests (also the Quest Journal in slot 8)
```

The same window opens with `/trigger slf.menu`, and the **Quick Actions key (G by default, in Options → Controls)**
opens a launcher with the window and every page. All of them work **without OP**. The crystal can't be dropped,
moved or lost: whatever you put in slot 9 drops at your feet and the crystal goes back.

The **Quest Journal** sits in slot 8 the same way. Right-click it for your quests: each active one with its current
step and counts, the ones you've finished below. The quest you're on shows on the right of the screen (the newest one
you took, or the one you pick in the journal); Hide tracker turns it off. [Marks and a compass](#finding-your-way) show where to go. Under the compass at the top of the screen
you see your unspent points and Mahni (focus progress instead, while you focus); you can switch these off from the menu. At the bottom right, as in the anime: your name and level,
HP on a curved bar (gold is absorption), armour, MP and stamina (STM); EXP is at the bottom left. Minecraft's own experience bar and level are not shown. Shader mods such as Iris may put
this HUD in the wrong place.

Kill monsters for EXP. Each level gives **5 stat points** (10 above level 99). Talk to NPCs by right-clicking them.

The white room is part of the [world map](tools/world/README.md), under Firstia. The choice comes up in a window there (sneak opens it again), and you leave when origin and class are chosen. In a
world without the room the same choice stands in chat.

### Finding your way

**Marks** float over people who have something for you. Everyone sees their own:

| Mark | Meaning |
|---|---|
| **!** | has a quest for you |
| **?** | is waiting for you: bring it, or tell them |
| grey **?** | you have their quest and aren't done yet |

Gold is the main story, blue a side quest, purple a unique quest.

The **compass** at the top of the screen shows north, east, south and west, houses for the towns, and a diamond in the direction of your tracked quest with its name and the distance below. An arrow at
the edge means: turn that way. With no quest on, it leads to whoever has the next one of the main story. `/function slf:guide/toggle` (admin) turns yours off and on.

---

## Classes

Choose one of **8 starting classes**. Your class decides which skills you learn fastest and which jobs open up.
**Knight** is a ninth line that a Fighter, Swordsman or Brawler can join.

| Class | Japanese | Playstyle | Primary focus |
|---|---|---|---|
| Fighter | 戦士 (Senshi) | Any physical weapon, no magic | DMG |
| Swordsman | 剣士 (Kenshi) | Blade techniques; magic with the right build | DMG |
| Brawler | 闘士 (Tōshi) | Fists and heavy weapons, all offence | DMG |
| Mercenary | 傭兵 (Yōhei) | All-weapon freelancer | DMG / DEF |
| Thief | 盗賊 (Tōzoku) | Speed and evasion | EVADE / MOVE |
| Monk | 修行僧 (Monku) | Bare fists and [Spirit Fist](#spirit-fist), iron defence; can't use weapons | DMG / DEF |
| Priest | 聖職者 (Purīsuto) | Healing and support | DEF |
| Magician | 魔法使い (Majishan) | Magic arts | DEF / DMG |

◆ marks a hidden or specialty job.

```
Fighter ──── Barbarian (蛮兵) ──────── War King (戦王)

Swordsman ─┬─ Sword Master (剣豪) ──── Master Swordsman (剣聖)
           └─ ◆ Magic Swordsman (魔法剣士) ── ◆ Mysterious Swordsman (神秘の剣, Rätzel)

Brawler ──── Destroyer (破壊者) ──────── Berserker (狂拳)

Mercenary ── Veteran (戦巧者) ───────── Warlord

Monk ─────── Monk Soldier (僧兵) ────── Warrior Monk (武僧兵)

Thief ─┬─ Master Thief (大盗賊) ──── Great Stealth (隠密)
       ├─ ◆ Assassin (暗殺者) ──────── ◆ Killing Joker (殺戮の鬼札)
       ├─ ◆ Phantom Thief (怪盗) ───── ◆ Still Joker (華麗なる鬼札)
       └─ ◆ Ninja (忍者) ─┬─ ◆ Star Ninja (星忍) ── ◆ Sacred Star Ninja (星忍聖)
                         └─ ◆ Jonin (上忍) ─────── ◆ Shinobi (忍聖)

Fighter / Swordsman / Brawler
  └── Knight (騎士) ─┬─ Holy Knight (聖騎士) ── Paladin (聖輝士)
                     └─ Dark Knight (暗黒騎士) ── Dark Crusader (黒忌士)

Priest ─┬─ Bishop (僧侶)
        ├─ Cleric (洗礼者)
        ├─ Enchanter (恩寵者)
        └─ Pilgrim (巡礼者) ── ◆ The Saint (大聖者)

Magician ── Sorcerer (魔術師) ── Sage (賢者)
```

Notes from the series:
- **Master Swordsman** (剣聖, *Kensei*) is the job sometimes written "Kansei"; it is also called "Master of the Sword"
- **Berserker** (狂拳) is only partly revealed in the series; the reading "Berse…" points to Berserker. The
  series has no job after **Veteran** yet, so the Mercenary's top job, **Warlord**, is the project's own
- **Magic Swordsman** needs the Swordsman's basics plus extra magical aptitude
- **Holy Knight** comes from raising your faith; **Dark Knight** from raising your slaughter count. In the pack, a
  Knight chooses between them after three Knight Trials
- **Bishop** heals, **Cleric** buffs, **Enchanter** enchants, and the **Pilgrim** is a solo job that only grows by
  travelling on foot; the hidden **Saint** follows from it
- **Killing Joker** needs high Karma and ten player kills while red-named; **Ninja** opens through a Thieves' Guild
  trial for a Thief who knows some magic

Evolve from the menu (**[Evolve]**). An evolution appears once your lineage allows it, and unlocks at a level:

| Evolution | Level |
|---|---|
| Advanced jobs: Barbarian, Sword Master, Magic Swordsman, Destroyer, Veteran, Monk Soldier, Master Thief, Assassin, Bishop, Cleric, Enchanter, Pilgrim, Sorcerer | 20 |
| Knight; Phantom Thief, Ninja | 30 |
| Top jobs: War King, Master Swordsman, Mysterious Swordsman, Berserker, Warlord, Warrior Monk, Great Stealth, Star Ninja, Jonin, Sage | 50 |
| Paladin, Dark Crusader | 70 |
| Killing Joker, Still Joker, Sacred Star Ninja, Shinobi, The Saint | 80 |

Hidden and specialty jobs (◆) will have extra unlock conditions on top of the level.

Knights choose Holy or Dark after three **Knight Trials**: each elite monster or boss defeated as a Knight counts as one.
You never lose a path you have walked; your class history is kept.

---

## Skills

Skills are **earned through play**. Each has a **focus stat** and a **threshold** of skill progress (SP).

1. Open **[Skills]** in the menu and click a skill: you are now *focusing* it
2. Play: attack, sprint, jump, take damage
3. Every second, what you did is added to your SP
4. At the threshold, the skill is learned

| Focus stat | Driven by | Examples |
|---|---|---|
| DMG | Damage dealt | Power Slash, Megaton Swing, Spin Slash |
| MOVE | Sprint distance | Best Step |
| EVADE | Jumps | Tap Step, Moment Sight |
| DEF | Damage taken | Unbreakable, Flash Counter, Ignition |

- **Your class matters:** a skill that fits your class lineage has a much lower threshold
- **Ideal Motion:** SP builds **3×** as fast when you do it well: sprinting for MOVE, jumping close to a monster for EVADE, bracing or countering for DEF
- **On the side:** what you do counts a little for the kinds of skills you are not focusing. The next skill of that kind starts with it, at most 80% done
- **TEC** lowers every threshold by 1% per point, up to 50%
- **Every skill does something once learned:** a permanent bonus that stacks with stats and gear. The full list is in
  [SKILL_EFFECTS.md](SKILL_EFFECTS.md)
- **The Skill Gardener** merges two skills into a new one for good (Accel and Fighting Spirit become Climax Boost), and sells Skill Scrolls for 150 Mahni:
  each makes one kind of focus 50% faster. Both only work beside her. Admins place her with `/function slf:npc/place/gardener`
- **Big Tantrum** (大癇癪) draws nearby monsters to you — use it with care in a party
- Skills come from the series. Names follow the anime: the katakana reading when there is one (Retaliate,
  Moment Sight), otherwise the Japanese romanized (Tsujigiri, Hikkyō Un'yō)

### Combat skills

Some skills are also moves you use in a fight, with **click combos** as in Wynncraft. Have a weapon in your hand and click three times, each within a second:

| Combo | Uses | |
|---|---|---|
| **R-L-R** | slot 1 | right, left, right |
| **R-R-R** | slot 2 | right, right, right |
| **R-L-L** | slot 3 | right, left, left |
| **R-R-L** | slot 4 | right, right, left |

**With a second weapon or a shield in your off hand, hold sneak while you click**, because there the clicks already strike and block. A new skill goes into the first free
slot by itself. **Combat** in the status window shows your skills: use one with a click, or choose its slot. `/trigger slf.skill set 21` to `24` uses
slots 1 to 4, which can go on a key with a macro mod.

| Skill | What it does | Costs | Recharges in |
|---|---|---|---|
| Power Slash | One heavy blow in front of you | 10 stamina | 12 s |
| Spin Slash | Two blows all around you | 12 stamina | 10 s |
| Hekaton Slash | Three quick blows, stronger with a weapon in each hand | 16 stamina | 12 s |
| Shakudanzan | A cutting wave, 10 blocks far | 14 mana | 12 s |
| Fatal Sting | Lunge up to 3 blocks at an enemy and stab | 14 stamina | 12 s |
| Dual Impact | A left and a heavy right | 10 stamina | 9 s |
| Slide Step | Slide 3 blocks the way you look (4 from AGI 25), and nothing hurts you for a moment | 15 stamina | 7 s |
| Flash Counter | For a moment, whoever hits you is struck back | 12 stamina | 12 s |
| Unbreakable | Brace for 3 seconds: 40% less damage | 20 stamina | 30 s |
| Skywalker | A second jump in the air | 15 stamina | 14 s |
| Vorpal Blitz | Lunge and cut twice (Mercenaries) | 18 stamina | 14 s |
| Aegis Bastion | 5 seconds of guard, and a shock wave (Knights) | 18 stamina | 22 s |

- **Every skill recharges by itself**, so one can follow the other. TEC shortens it by 1% per point, up to 50%. Used too early it costs nothing.
- **Combos**, within 4 seconds: Power Slash then Spin Slash, Slide Step then Fatal Sting, Flash Counter then Hekaton Slash or Shakudanzan hit harder.
- **They get better with use.** A skill either has levels, up to V (Power Slash, Unbreakable and others), or it evolves: after 10 uses it is on
  standby, and at your next level-up it becomes the next skill of its line and keeps its slot.
  - Flash Counter → Just Parry → Repel Counter → Parrying Protect → Setsunanomikiri
  - Rurusenbu → Hekaton Slash → Spectrum Slash
  - Ichinen Iwagachi → Eiketsu Tensei → Shining Sting
  - Tap Step → Slide Step → Slide Move → Skate Foot → Drift Step → Formula Drift → Limit Over Accel → Limit Break Race
  - Spin Slash → Rush Slash → Mugen Renzan → Jūō Mujin
  - Best Step → Moon Jumper → Skywalker → Flit Float → Hermes Boots → Dione's Assistance
  - Guardian Heart → Spirit of Guardian
  - Moment Sight → Quantum Gaze → Chronotachysia
- Skills and the off hand don't hurt players or townspeople.

### A weapon in each hand

Put a second weapon in your off hand (F) and **right-click to strike with it**. Left and right in turn build a rhythm: each blow of the off hand gets
harder, and from the third on it ends in a cross cut. Shields work as ever. Swords that need both hands (Dullahan Decapitator, Flame Decapitator,
Antinomy) don't fit in the off hand, and Monks fight bare-handed.

### Spirit Fist

A Monk fights with bare hands. Weapons and tools do no damage in a Monk's hands, and arrows fly without force; in return the fists
gain 1 attack damage every 12 levels. The Monk's art is to call colours onto them:

| Colour | From | Mana | What it does |
|---|---|---|---|
| **Red Impact** | Monk | 10 | Fire round both fists: +2 attack damage and +4 armour for 20 s |
| **Black** | Monk | 10 | +5 attack damage for 6 s. A punch within a second of calling it gets +5 more |
| **Flame Crimson** | Monk | – | Red and Black together: +7 attack damage, +4 armour for 10 s, and it sets the enemy alight |
| **Dark Overstrike** | Monk Soldier | 30 | +16 attack damage for one punch within 8 s, and 6 damage to everything close by. It costs 50 stamina and leaves you slow and weak for 4 s |
| **Daybreak** | Warrior Monk | 20 | +3 attack damage for 10 s. Punch an arrow or another shot just as it reaches you, and it flies back at whoever sent it |
| **Baby Blue Smash** | Warrior Monk | 25 | A leaping finisher: you jump higher, and one punch within 8 s gets +6 attack damage, or +16 if you land it from the air |

- **Sneak twice quickly with an empty hand** to call the chosen colour (Red at first). Do it again while Red or Black burns to add
  the other one
- Choose the colour under **Spirit Fist** in the status window

---

## Stats and levels

### EXP

| Kill | EXP |
|---|---|
| Any mob | 2 |
| Common monsters (zombie, skeleton, creeper, spider, …) | +8 |
| Elite monsters (enderman, witch, blaze, wither skeleton, …) | +38 |
| Vanilla bosses (Ender Dragon, Wither, Warden, Elder Guardian) | +2,498 |
| SLF monsters | + the monster's level |
| SLF area bosses and bosses | + level, + 300 to 2,400 (see below) |

The curve is fitted to what the road from Firstia to Thirdrema pays: about level 5 after the farmer, 8 after the Guard Captain, 10 at the snake, 14 in Secondil, 18 at the Mud
Digger, 20 in Thirdrema. `tests/test_balance.py` walks that road by the numbers in the pack and fails when a change breaks it.

Forest monsters (Goblin, Orc, Vorpal Bunny) give a quarter of their EXP once you reach level 12. EXP beyond what a
level needs carries over.

| Level | EXP to the next |
|---|---|
| 1 → 10 | 30, 45, 60, 75, 90, 110, 130, 150, 170 |
| 10 → 20 | 200, and 60 more each time (740 at 19) |
| 20 → 40 | 800, and 210 more each time (4,790 at 39) |
| 40 → 99 | 5,000 each |
| 99 | The level cap: **99 Extend** (below) |

### Stat points

As in the series, stat points come from levels and from meeting Unique Monsters such as the Seven Colossi:

| Source | Points |
|---|---|
| Each level up to 99 | 5 |
| Reaching level 99 | 50 |
| Each level above 99 | 10 |
| Encountering a Unique Monster (UME), once each | 20 |
| Defeating a Unique Monster (UMB) | 200 |

### The nine stats

Spend points in the status window: the gold arrows next to each stat plan them (one, five, or one back), **Confirm** spends
them and **Reset** forgets the plan. Point at a stat to see what it does. Effects are applied every second.

| Stat | Effect |
|---|---|
| HP | +½ heart of max health per 2 points (up to +20 hearts) |
| MP | Mana pool of 20 + 2 per point; regenerates 1 + MP/10 per second |
| STR | +0.3 attack damage per point (up to +6); pushes monsters back harder at 10 and 20 |
| DEX | Attack speed +0.4 at 5, +0.8 at 10, +1.2 at 20; wider sweeps at 10 and 20 |
| AGI | Speed I at 5, II at 10, III at 20 |
| TEC | −1% skill threshold and recharge time per point (up to −50%); a longer reach at 15 and 30 |
| VIT | +2 / 4 / 6 armour at 5 / 15 / 30, and harder to push; 20% less damage from 15; no poison or weakness at 30. With Phalanx or Guardian Heart also a shield, back 6 seconds after the last hit |
| STM | +5 stamina per point (100 to begin with); Haste I at 10 |
| LUC | Luck 1/2/3/4 at 10/20/40/60. At 1 heart or less, a LUC% chance to hold on (heal and resist); at 50+ this always happens — **clench** (食いしばり). Once every 100 seconds |

### Stamina, food and rest

Nobody gets hungry. The gold bar is **stamina**:

- **Sprinting** uses it (a full bar lasts 20 seconds); a second after you stop it comes back, all of it in 5 seconds
- **Dash:** press sneak while sprinting. A burst of speed for 25 stamina, for getting out of a ring or past a charge. Everyone has it
- At zero you are **out of breath** and can't sprint until a quarter of the bar is back
- **Food is a boost.** A snack (bread, fruit, cookies) gives 40 stamina and 4 health; a meal (cooked meat, stew) gives 40 stamina and 8 health, and stamina comes back twice as fast for
  3 minutes (the bar turns green)
- **Health** comes back slowly by itself, from 6 seconds after the last hit: about 50 seconds for all of it
- **Rest at an inn.** In the common room of every town's inn health, stamina and mana fill up in a few seconds and poison goes, as long as nothing has hit you for 5 seconds

### 99 Extend and the Altar of Awakening

The first level cap is **99**. At level 99, defeat a monster of **level 100 or higher** and you reach **99 Extend**
(the cap is waiting to be released): EXP is banked instead of levelling you. Use the **Altar of Awakening**
(覚醒の祭壇) to release the cap to **150**, and the banked EXP levels you up all at once.

Each world has one altar. When the first player reaches level 99, the pack raises it on dry ground about 320 blocks
away. Every player at 99 Extend is told its coordinates and gets an **Altar Compass** that points to it;
**[Altar of Awakening]** in the menu repeats the directions.

---

## Vorpal Soul and Karma

Two hidden scores shape the world.

**Vorpal Soul** — the Vorpal Bunnies' ideal: beating stronger opponents with style, under handicaps. In the series it
falls for "boring" fights such as grinding or ganging up in a full party. The pack keeps it simple:
- Rises by 1 when you defeat something at least 20 levels above you
- Falls by 5 when you die

**Karma** — the weight of malice, kept against player killers. The higher it is, the worse. The pack keeps it simple:
- Rises by 25 for killing a player, and by 5 for killing a villager, wandering trader or iron golem
- Decays by 1 a minute
- At 100, a **Bounty Hunter** comes for you. It caps at 200

---

## Monsters

SLF monsters are vanilla creatures given a level, stats, a look and their own drops (a data pack cannot add new
creature types). Each shows its level in its name, and a level can be felt: a Goblin of level 3 has 22 health
and 2 attack, one of level 10 has 50 and 6. On the world map monsters are stronger the farther they are from a town.

| Monster | Where it appears | Level | Notable drops |
|---|---|---|---|
| **Goblin** | Forests and taiga, above ground: two in five wild zombies | 3–10 | Goblin Hand Axe 25%, Rust Saber 5%, Mahni Purse 30% |
| **Almiraj** | The Rampant Forest (forests and taiga): half of the wild rabbits and three in twenty wild zombies make way for one | 3–9 | 1–2 Almiraj Meat; 35% a Mahni Purse |
| **Goblin Chief** | The goblin camps of the Rampant Forest | 10–13 | 2–3 Mahni Purses; 1–3 leather; 40% Goblin Hand Axe |
| **Orc** | The Rampant Forest between Firstia and Secondil (forests and taiga): one in twenty wild zombies (one in four near a player on *The Brute Threat*), always leading two goblins | 10–14 | 1–2 Mahni Purses |
| **Vorpal Bunny** | Forests and taiga, rare: one in three wild rabbits, one in twenty wild zombies | 8–30 | **Vorpal Choppers 5%**, Rabbit Neckband 12% |
| **Redcap Goblin** | Swamps (the Diremarsh), **night only**: half of the wild zombies; gone at dawn | 14–22 | Redcap Iron Axe 20%, Red Hood 5%, 1–2 Mahni Purses |
| **Mud Frog** | Swamps: every frog | 14–18 | Mud Frog Skin 50% |
| **Ground Sheep** | The Diremarsh's high, dry ground, day and night: they spawn in `slf:diremarsh`; in swamps one in three wild sheep | 14–20 | 1–3 White Wool, 1–2 Mutton, 1–2 Mahni Purses |
| **Quad Beetle** | The Prismatic Forest Grotto: 1 in 5 zombies of lush caves and all hoglins of the biome `slf:grotto` give way to a Quad Beetle or a swarm of Empire Bees. A beetle comes where it has room and no other is within 24 blocks | 26–32 | Quad Beetle Shell 60%, Horn 40%, Mandible 40%, Elytron 40%, 3–5 Mahni Purses |
| **Empire Bee Worker** | One in every swarm of Empire Bees (see the Quad Beetle); a new swarm comes only where fewer than four bees are within 48 blocks | 18–22 | Empire Bee Pollen Hair 50% |
| **Empire Bee Hunter** | Two or three in every swarm | 20–25 | Empire Bee Stinger 30%, Mandible 30%, Mahni Purse 30% |
| **Empire Bee Queen** | One swarm in ten | 33–36 | Empire Bee Queen Stinger, 1–2 Empire Bee Stingers, 8–12 Mahni Purses |
| **General Dullahan** | Rare: 1 in 30 zombies of the badlands at night, under the open sky (and of the biome `slf:canyon`, the Canyon of the Ancient Souls, once the map has it); one at a time, gone at dawn | 42–48 | General Dullahan's Decapitator 50%, 12–20 Mahni Purses |
| **Wyvern Zombie** | 3 in 10 zombies of the badlands at night, under the open sky (and of `slf:canyon` once the map has it); gone at dawn | 40–46 | 2–5 bones, 2–4 Mahni Purses |
| **Crystal Scorpion** | Ice spikes (and the biome `slf:crystal_nest_cliff` once the map has it): 1 in 5 zombies makes way for two or three, lying hidden | 101–110 | Crystal Scorpion's Carapace 50%, Crystal Leg 50%, Crystal Claw 40%, Crystal Pincer 35%, Crystal Scorpion's Stinger 8%, 6–10 Mahni Purses |
| **Golden Scorpion** | Rare: 1 in 30 zombies of the ice spikes (and of `slf:crystal_nest_cliff` once the map has it) at night, under the open sky; one at a time, gone at dawn | 115–120 | Gleaming Crystal Stinger (cut it off, or 25%), Reaping Crystal Claw 60%, Darkening Crystal Shell 60%, Whipping Crystal Tail 50%, Crystal Lifecore 20%, 20–30 Mahni Purses |

- **Goblin** — small and quick: big ragged ears, red eyes, a tunic, bandaged feet and a stone axe. It walks, winds up, chops and falls over in one smooth movement
- **Almiraj** — a golden, speckled rabbit with one long black horn. It lowers the horn (the warning), then runs 10 blocks straight ahead: its attack + 3. Step aside in
  front of a tree or a wall and the horn gets **stuck for 3 seconds**: strike then. Its meat can be cooked
- **Goblin Chief** — leads a **goblin camp**: a beast's skull on its brow, a fur mantle, an axe twice as big. It bends over and draws breath, then cries: every goblin
  around it is faster and stronger for 8 seconds. Hit it while it draws breath and there is no cry. Counts as a goblin for *Clearing the Outskirts*
- **Goblin camps** — two huts, a fire and a chest, at three places in the Rampant Forest. A chief and four goblins (levels 5–8) come out when you get near. When the last of them is
  down everyone there gets 60 EXP and the chest opens: 3–5 Mahni Purses, 2 Basic Health Potions, bread, iron, sometimes a Goblin Hand Axe. After 20 minutes with nobody near, the camp is full again
- **Orc** — big and slow, hits hard: a brown pig-headed brute with tusks, a wooden club and a tattered loincloth. Orcs roam the Rampant Forest, each leading two goblins
- **Vorpal Bunny** — an upright grey rabbit with a red scarf (a full 3D body). Fast, armoured and hostile. Its rare
  drop, the **Vorpal Choppers**, are the red twinblades. Beating a high-level one early is the classic way to earn Vorpal Soul
- **Redcap Goblin** — a tattered red hood, blank eyes, a shark-toothed grin and a forged iron axe. **It calls for backup if it isn't defeated quickly**
- **Mud Frog** — a full 3D teal frog. Passive, but splashes mud back when attacked (2 damage and Slowness).
  **Slash weapons barely hurt it**; blunt, piercing and fire weapons work
- **Ground Sheep** — a big horned ram: a cloud of wool, a purple mask, yellow eyes and far too many teeth. It screams, scrapes the
  ground (one second), then **charges** 10 blocks straight ahead: its attack + 4, and it throws you into the air. Step aside after the
  scream. **When it stops to turn it stands there for 2 seconds without its 10 armour: that is when to strike.** A wall stops it too
- **Quad Beetle** — the giant beetle with four horns, 5 blocks long. Its **shell** takes nearly all of a blow (armour 20): it cracks after
  4 hits, and at the 8th it breaks, the wing cases fly off and nothing protects it any more. After a warning (it opens its wing cases and rises,
  a good second) it **drills** 16 blocks straight ahead, spinning, for its attack + 5, through monsters too. **Lure it into a wall:** that costs the
  shell four hits at once, and it lies stunned for 3 seconds with its back open. It never breaks blocks
- **Empire Bees** — weak alone, strong together. **Workers** (with balls of pollen on their legs) are peaceful and only sting back; **Hunters** go
  for every player they see. They sting again and again, without venom. The **Queen** is as tall as three blocks: when she rises and shrieks, every
  Empire Bee within 32 blocks attacks at once, faster and for 6 seconds harder, and up to three times two new Hunters come. **Kill the Queen**
  and the swarm falls apart: the others fly off and only fight back when hit
- **General Dullahan** — the headless knight on a headless horse, in violet mist. When the horse rears, a charge follows: 19 blocks straight ahead,
  with the blade at the height of a neck, for its attack + 10. **Duck (sneak) and it goes over your head.** Then the horse has to pull up, and for 1.5
  seconds its armour doesn't count. It is undead: healing potions hurt it, and Smite works
- **Wyvern Zombie** — a small dragon of nothing but bones. When it crouches, a pounce follows: a ring shows where it lands, 22 ticks later. Whoever is still
  in it takes its attack + 4 and the curse of the miasma (a quarter less health for 15 seconds; Holy Water keeps it off). At a third of its health it
  **falls to a heap of bones** and stands up again after 4 seconds with 60% of its health, once. Smash the heap before that; a holy blow scatters it at once
- **Crystal Scorpion** — a giant of white crystal without eyes. Folded up it looks like a heap of crystal, with no name over it; only now and then it glints. Come
  within 6 blocks, or hit it, and it springs up with all the others within 16 blocks. From afar it raises its claws and charges 16 blocks straight ahead (attack + 6). From near it
  draws back its sting: a ring shows where it will land (attack + 12). Then the sting is stuck in the ground for 1.5 seconds, and its armour doesn't count: strike
- **Golden Scorpion** — the rare hunter of its own kind: bigger, faster and with a thinner shell, and it glows in the dark. It charges further than a Crystal Scorpion and sprays
  **poison**: one shot at your feet from afar (attack + 6), a wide spray from near. A green ring shows where; whoever is hit is poisoned and loses 5% of the durability of every
  piece of armour. Below half its health it lifts its claws and **drinks the moonlight**, 8 health every half second: any blow ends that for 20 seconds. **Cut off its stinger**: 60 damage
  while it is stuck in the ground (all its stings count together), and it drops at once. Then it can neither sting nor spray

Like vanilla mobs, they all flash red when hurt, 3D heads and bodies included; so do the Ravenous Snake and the Mud
Digger below.

---

## Area bosses

Area bosses guard the way between zones. One of each exists at a time, with a boss bar.

### The Ravenous Snake — the Rampant Forest

A giant snake built from 3D models: it rears up on a pale banded belly, with a scaled green head, yellow eyes, a crown of
white hair and two locks tied with red beads. Its long body slithers after the head. Up close it rears back, unfolds its
fangs and strikes. When it dies it rolls over and bursts into light.

- Level 15, bite 6. 240 health for one player and 130 more for each further one within 64 blocks. Recommended: level 10
- Every 5 seconds a purple ring appears around its tail; about a second later the white tuft opens like a flower and fills the ring with
  **poison**. It lasts 30 seconds — it is still on you after the fight
- **It guards the bridge to Secondil.** On the world map it waits in a clearing before the bridge, comes out when someone walks in, and does not leave it. With nobody
  left to fight it heals. The bridge stays closed to you until you have beaten it; everyone within 64 blocks when it dies may cross from then on
- It returns 15 seconds later for whoever still has to beat it (for the bridge or for *The Rampant Forest Guardian*), and after 15 minutes for everyone else
- In a world without a lair it appears in forests near players of level 8–25 (2% a minute), or when you accept the quest
- Reward: its level in EXP + 300. Drops the **Ravenous Fang** (貪食の牙, always), **Devourer's Scale** (1–2), **Python White Hair**
  (50%), 5–8 Mahni Purses
- Garren makes the **Ravenous Serpent Spear** (貪食の蛇槍) from its materials — see [Garren's questline](#garrens-questline)

### The Mud Digger — the Diremarsh

A chimera with a shark's head, fins and tail, a mole's body on long webbed legs, and catfish whiskers. It snaps its jaws
at anyone close, and while it is dug in little more than its dorsal fin shows above the mud: watch where it goes.

- Level 25, bite 9. 400 health for one player and 220 more for each further one within 64 blocks. Recommended: level 18
- **Dives and bursts:** 8 seconds above ground, then it dives (it cannot be hurt underground) and its fin comes
  after its target. A red ring shows where it will come up; when it is full, a second later, it bursts out and rams everyone still in the
  ring. Alone, you are always the target
- **Phase 2** (below 20% health): it roars, dives and sets off a quake that paralyses everyone standing in the
  mud, then bursts up right under a **random player**, ramming them and launching them high into the air
- **In the world map** it lives in a canyon at the marsh's western edge and bursts out when somebody comes in: 15 seconds after
  its last death for whoever is on *Path to Thirdrema*, 15 minutes for everyone else. With everyone gone it goes back into the mud
- In a world without that canyon it appears in swamps near players of level 14–30 (2% a minute), or when you accept *Path to Thirdrema*
- Reward: its level in EXP + 800. Drops **Mud Digger Tooth** (1–3), **Digger Hide** (1–2), 10–15 Mahni Purses
- **Beat it alone** and you win the **Solo Killer's Trophy**, once: its head on a shield, to hang in an item frame, and
  the title **[Solo Killer]** before your name. Alone means that nobody else hit it and it hit nobody else

---

### The Humming Lich — the Canyon of the Ancient Souls

A skeleton with wild black hair in a ragged dark red robe, floating, with a staff of broken bones. It hums, and it can be heard long before it can be seen.

- Level 50, 600 health, staff 12. Recommended: level 45, and something **holy**
- **Only holy power hurts it.** Any other blow or arrow does a fifth of its damage; magic does all of it. Holy are: Priests, Clerics, Holy Knights and
  Paladins, a weapon with Smite, the Holy Spear Caledfwlch, and whoever has drunk **Holy Water** (Lysa sells it, 40 Mahni): for 3 minutes your blows are holy
- **The curse:** whatever its miasma touches has a quarter less health for 15 seconds, hits weaker and walks slower. The same holy powers (not the weapons)
  keep it off, and Holy Water lifts it
- **The Grudge:** rings under every player and in three more places; 18 ticks later miasma bursts out of them (9 damage). Keep moving
- **The Song:** two seconds of singing in a ring of 7 blocks. Whoever is still inside at the end takes 8 damage and the curse
- **At half its health it splits into seven.** Six more bodies rise, with a sword, a spear, an axe, a bow, a scythe and a hammer (60 health, 7 damage). They all
  share one health: what one of them loses, the Lich loses too. When it sings they all sing, each in a ring of 3.6 blocks. The one with the bow stands still and
  sends the Grudge after you. The original is the brighter one with the staff
- It appears under the open sky in the badlands (and in the biome `slf:canyon` once the map has it) near players of level 35–65, 2% a minute
- Reward: its level in EXP + 1,500. Drops 2–4 **Grudge Bone Shards** and 20–30 Mahni Purses

## The Seven Colossi

The seven strongest Unique Monsters in the world of Shangri-La Frontier. Four are in the pack; three are planned.

| # | Colossus | In the pack |
|---|---|---|
| 1 | **Wethermon the Tombguard** | Yes |
| 2 | **Lycagon the Nightslayer** | Yes |
| 3 | **Ctarnidd of the Abyss** | Yes |
| 4 | **Siegwurm the Sky Ruler** | Yes |
| 5 | **Goldhuneenay the Inexhaustible** | Planned |
| 6 | **The Orchestra of the Doom Echo** | Planned |
| 7 | **Vysache the Undying** | Planned |

The Colossi in the pack appear near players by chance, rolled once a minute, when the place, the time and the
player's level fit. One of each exists at a time; each shows a boss bar within 64 blocks. Health is 4 × level. Every Colossus is above level 100, so beating one at level 99 reaches 99 Extend.
Killing one gives its level in EXP **+ 2,400** and counts as a Knight Trial. Meeting one gives 20 stat points and
defeating one gives 200 (see [Stat points](#stat-points)).

**All four have 3D bodies** of their own, in moving parts. Wethermon and Lycagon fight with the techniques described below;
Ctarnidd (a beam) and Siegwurm (fireballs) still fight like the mob they are built on.

| Colossus | Appears | Player level | Level | Body | Drops (from the series) |
|---|---|---|---|---|---|
| **Ctarnidd of the Abyss** | Swimming in a deep ocean | 40+ | 110 | 3D: a black, masked figure growing out of a pale octopus, with glowing glyphs | Tome of Truth: Abyss Edition and Abyssal Warning Bell (everyone who fought); 3–5 Flamehair Fins and 1–2 Mirror Bones for [Bilac](#bilacs-smithy), every time; one of Ctarnidd's eight grails each (planned) |
| **Lycagon the Nightslayer** | Open sky at night | 50+ | 115 | 3D: a black wolf with a burning violet back, always hunting | Lycagon's Fang, every time |
| **Siegwurm the Sky Ruler** | Open sky above y=150 | 55+ | 120 | 3D: a golden dragon with four wings and six horns, one of them broken | — |
| **Wethermon the Tombguard** | The Nether | 60+ | 125 | 3D: a horned, armoured swordsman | Tome of Truth: The Tombguard and the Inventoria Key (everyone who fought); the Seiten Skillbook, the Non-Standard Ether Reactor and the Brooch of Faraway Prayer |

**How they fight.** Red on the ground shows where a hit will land: leave it before it fills up. Damage is before armour.

| Attack | What happens | How to avoid it |
|---|---|---|
| Lycagon: **Shadow** | It melts into its own shadow (it can't be hurt), comes after you, and leaps out: 22 damage | Leave the 3-block ring within a second |
| Lycagon: **Terrorizing Howl** | 4 damage, and you can't move for 2 seconds | Be more than 7 blocks away within 1.5 seconds |
| Lycagon below 40% health | Its shadow splits: with each leap, claws come out of the ground under the other players and in random places, 14 damage each | Watch for the small rings |
| Wethermon: **Wind Slash** | A crescent of wind runs 11 blocks straight ahead: 26 damage | Step aside |
| Wethermon: **Nimbus Fist** | A hand of cloud razes the half circle before him: 28 damage, and you are thrown | Get behind him |
| Wethermon: **Thunderclap** | Four times, lightning strikes where each player stands and around him: 16 damage | Keep moving |
| Wethermon below 30% health: **Clear Sky Conquest** | A shock wave (18 damage within 8 blocks), then hardly a pause between techniques | Step back when he kneels |

Lycagon leaves at dawn without dropping anything. The vanilla bosses still count as boss kills too.

**Drops.** As in the series, everyone within 64 blocks when a Colossus falls gets its shared drops (the Tome of Truth
and the rest), and Wethermon's three named drops go one each to different players (a player alone gets all three).
Each player gets a Colossus's drops once: winning again gives the EXP and stat points, but no second set.

**Ctarnidd's grails** — each invert or nullify something for the one who holds it:

| Grail | Effect |
|---|---|
| Blue | Inverts the avatar's gender (genderless characters are unaffected) |
| Green | Inverts colours: photo-negative sight for everyone nearby |
| Indigo | Swaps the values of two random stats |
| Purple | Inverts damage and healing: taking damage heals, healing hurts |
| Red | Nullifies damage from attacks made within 10 blocks |
| Orange | Nullifies damage from attacks made beyond 10 blocks |
| Yellow | Nullifies physical damage |
| Chartreuse | Nullifies magic damage |

---

## Quests

The series skips Firstia, so its quests, people and town lore are this project's own. Secondil's quests and
Garren's questline are original too.

Talk to an NPC by right-clicking it. What they say appears in the **talk box** at the bottom of the screen, with their
portrait: **sneak** goes on (or accepts a quest), **jump** says no or leaves, as does walking away, and right-clicking them again also goes on.
Walking away, being hurt or opening the menu ends the talk. A quest you didn't take leaves a line in chat with an
**[Accept]** button, and **[Quests]** in the menu
shows your progress. Each player gets their own camp or search site for quests that need one; chat gives its
coordinates. The raiders of *The Missing Herd* camp on open ground outside Firstia's walls.

### Firstia — side quests

| Quest | From | What you do | Reward |
|---|---|---|---|
| A Pioneer's Awakening | Town Elder | Talk to the Local Alchemist, then gather 5 **Wild Herbs** (from cutting grass and ferns) | 50 EXP, 3 Basic Health Potions |
| Clearing the Outskirts | Guard Captain | Defeat 5 Goblins | 100 EXP, Iron Dagger, 20 Mahni |
| The Brute Threat | Guard Captain | Defeat 2 Orcs | 150 EXP, Beginner Leather Chestplate, 40 Mahni |

### Firstia — main quests

| Quest | From | What you do | Reward |
|---|---|---|---|
| The Missing Herd | Distressed Farmer | Beat the goblin raiders at their camp, talk to the Farmer's Daughter to free her, lead the 3 cows home | 120 EXP, Fresh Milk Bundle, 30 Mahni |
| The Serpent's Shadow | Distressed Farmer | Speak with the Guard Captain | 50 EXP |
| The Rampant Forest Guardian | Guard Captain | Defeat the Ravenous Snake | 300 EXP, Devourer's Scale, Python White Hair, 100 Mahni |
| Secondil Supply Delivery | Distressed Farmer | Carry the Sealed Beef Package to Garren in Secondil | 250 EXP, Basic Armor Piece, 50 Mahni |

### Secondil

| Quest | From | What you do | Reward |
|---|---|---|---|
| A Soft Bed at Last | Innkeeper Marrow | Lie in a bed: it registers your respawn point | 75 EXP, Secondil Stew |
| Antidote Run | Lysa | Carry 3 Antidote Bundles to Marrow | 100 EXP, 2 Antidotes, 30 Mahni |
| The Night Watch | Guard Halvor | At night, stand watch near Halvor for 45 seconds. Redcaps appear at the tree line — **do not attack them**, or the watch starts over | 125 EXP, Guard Issue Cloak, 40 Mahni |
| Bar Talk | Old Borric | Hear three stories, then tell the Bartender whether the marsh story is true | 60 EXP, Strong Ale, 20 Mahni |

### Rabituza

| Quest | From | What you do | Reward |
|---|---|---|---|
| Every Magician Needs a Book | Emul | Bring a book, 8 lapis lazuli and 16 carrots | 120 EXP, 2 Basic Health Potions, 40 Mahni, and Emul's spell: jump high and run fast for 3 minutes |
| Someone Stronger | Vysache | Defeat a monster at least 20 levels above you: a Vorpal Soul win | 300 EXP, 10 stat points, Vorpal Choppers, 100 Mahni |
| What It Wants to Be | Bilac | Bring a Mud Digger Tooth, a Digger Hide (one Mud Digger has both) and 8 iron ingots | 300 EXP, Battlehorn Helm "4A", and [Bilac's smithy](#bilacs-smithy) |

### Garren's questline

Opens after the beef delivery or The Night Watch.

| Quest | What you do | Reward |
|---|---|---|
| The Iron Pickaxe | Bring back 5 Gray Ore (plain raw iron counts too) | 200 EXP, Basic Iron Leggings, 75 Mahni |
| Splitblade Set | Bring 4 Mud Frog Skins | 250 EXP, Splitblade leather set, 50 Mahni |
| The Missing Miner | Find **Tomic's Journal** at his dig site and bring it to Garren | 300 EXP, Iron Pickaxe (Reinforced), 100 Mahni |
| Red Hoods in the Reeds | Show the journal to Halvor; at night, lead two Secondil Guards against a Redcap camp (two waves) and bring back its banner | 400 EXP, Redcap Iron Axe, 125 Mahni |
| Path to Thirdrema | Defeat the Mud Digger | 500 EXP, Garren's Plated Vambraces, 200 Mahni |

**The Ravenous Serpent Spear** (貪食の蛇槍): talk to Garren carrying a **Ravenous Fang**, two **Devourer's Scales**, a
**Python White Hair** and 100 Mahni, and he makes the spear (any time, alongside his quests; carry just the fang
and he tells you what it takes). It is an iron spear — jab and charge — that poisons what it hits for 6 seconds.
The undead shrug off vanilla poison, so goblins, orcs and Redcaps (zombies underneath) take the pack's own venom
instead, 1 damage a second. Like poison, neither kills.

---

## Mahni and shops

**Mahni** is the currency. Monsters drop **Mahni Purses** worth 10 each; a purse turns into Mahni the moment you pick
it up. Quests pay Mahni too.

| Shop | Sells |
|---|---|
| Local Alchemist (Firstia, west road) | Basic Health Potion 20, Wood Shield 35 |
| Lysa (florist) | Antidote 15 (cures poison), Basic Health Potion 20 |
| The Bartender | Strong Ale 10 (a minute of Strength), Secondil Stew 5 |
| Garren (armour shop) | Basic Iron Helmet 50, Chestplate 80, Leggings 70, Boots 40, and **repairs** |
| Forgemaster (weapon shop) | Iron Sword 60, Iron Dagger 45, Iron Spear 70, Iron Hammer 75; under **Staffs**: Wood Staff 30, Stone Staff 45, Fossil Rod 20 (breaks fast), Wood Shield 35, Stone Shield 55; and his **forge** |

When the talk with a shopkeeper is over, the shop opens: a window in the look of the series, with a picture, the price and a
**Buy** button for every item, and your Mahni. Prices you can't pay are red. If you jump or walk away from the talk, a
**[See the shop]** line in chat opens it later. Garren's shop opens once you are his customer (*Secondil Supply Delivery*, or
*Fellow Survivor* for a Wanderer), and you have to stand at it.

- **Repairs:** he mends everything you are wearing for 1 Mahni per 10 points of wear
- **Trusted of Garren** (*A Brother's Letter*): 10% off everything he sells or mends

---

### The forgemaster

Secondil's blacksmith makes things too, in two more tabs of his window: the **Forge** and the **Marsh** weapons. They show what each thing takes and how much of it you carry:

| At the forge | Gray Ore | Silver Ore | Marshcoffin Fossil | Stone | Mud Frog Skin | Mahni |
|---|---|---|---|---|---|---|
| Two **Marsh Daggers**, one for each hand | 5 | – | 1 | – | – | 150 |
| **Fossil Nail Dagger** | 3 | – | 1 | – | – | 100 |
| **Fossil Tail Sword** | 4 | – | 1 | – | – | 130 |
| **Fossil Spine Spear** | 5 | – | 1 | – | – | 160 |
| **Mire Straight Sword** | 4 | – | – | 2 | 1 | 110 |
| **Bog Spear** | 3 | – | – | 2 | 2 | 120 |
| **Mudclod Stone Hammer** | 2 | – | – | 8 | 1 | 130 |
| Silver Pickaxe | 2 | 3 | – | – | – | 120 |
| Marshcoffin Pickaxe | – | 3 | 2 | – | – | 300 |
| Raise the weapon in your hand to **Version 2** | 5 | – | – | – | – | 80 |
| Raise it to **Version 3** | 6 | 2 | – | – | – | 200 |
| Repair what you hold | – | – | – | – | – | 1 for every 10 points of wear |

- **Fossil weapons** hit harder than iron ones but last only about half as long. The Spine Spear is a real spear: jab, or hold the use
  button and charge
- **Mud weapons** slow what they hit for 3 seconds (Slowness II); bosses don't notice. The Bog Spear and the Iron Spear charge like the Spine Spear
- **Raising** works on the weapons he sells, on Marsh Daggers, and on fossil and mud weapons; not on shields. Each version adds 1 attack damage and half of the first durability,
  mends the weapon, and keeps its enchantments
- **Marsh Dagger:** for ten seconds after a critical hit it wears half as fast
- Only ore from the veins counts, not raw iron from elsewhere


### Bilac's smithy

Once *What It Wants to Be* is done, Bilac in Rabituza works for you: talk to them and the window opens. Two tabs:

| Smithy | Takes | Mahni |
|---|---|---|
| **Vorpal Sledge** | 2 Rabbit Neckbands, 6 Gray Ore, 3 Silver Ore | 250 |
| **Giant-Killing Skewer** | 2 Mud Digger Teeth, a Digger Hide, a Ravenous Fang: only things bigger than you, as in the series | 300 |
| **Super Cat-Teaser Lv.100** | 2 Python White Hair, 2 Silver Ore | 250 |
| Two **Ducusram** | 2 Marsh Daggers **raised to Version 3** by the forgemaster, 6 Silver Ore | 500 |
| **Darkhelm Spear Zanbaralia** | Lycagon's Fang, 6 Silver Ore, 2 Marshcoffin Fossils | 600 |

| Deep Sea | Takes | Mahni |
|---|---|---|
| **Blue Predator** | 3 Flamehair Fins, 4 Silver Ore | 600 |
| **Dis Pater** | 2 Mirror Bones, 4 Silver Ore | 900 |
| **Lacedaemon Helm** | 2 Flamehair Fins, 3 Silver Ore | 450 |
| **Lacedaemon Girdle** | 3 Flamehair Fins, 4 Silver Ore | 500 |

Flamehair Fins and Mirror Bones come from Ctarnidd, Lycagon's Fang from Lycagon: every win gives them again.

## The Diremarsh

Swamps and mangrove swamps are the Diremarsh, and so is `slf:diremarsh`, the biome made for it: a pale grey sky, mist that hides what is
more than about 150 blocks away, murky water and dull grass. New land doesn't have it by itself: the map does, or
`/fillbiome <from> <to> slf:diremarsh`. As with any new biome, **restart** the server or world after installing the pack.

- **The walking state:** standing on marsh ground roots one leg in the mud: −40% movement and −40% jump. Rock, logs
  and planks free you, so fight from high ground. This applies in the Mud Digger fight
- **Splitblade leather resists slashes:** it reduces the damage you take from slash attacks
- **Ore veins:** crystals in a block of rock. Mining one takes about 10 seconds with an iron pickaxe; then it is empty, for
  everyone, and grows back by itself. Halfway there, small crystals show in the rubble

| Vein | Pickaxe | Drops | Back after |
|---|---|---|---|
| Gray Ore | any | 1–3 Gray Ore (smelts into iron), 1–3 Stone | 10 minutes |
| Silver Ore | iron or better | 1–2 Silver Ore, 1–2 Stone | 20 minutes |
| Marshcoffin Fossil | iron or better | 1 Marshcoffin Fossil, 1–2 Stone | 30 minutes |

Take it all to Secondil's [forgemaster](#the-forgemaster): he makes and raises weapons with it.

Four pickaxes have a look of their own, and all of them work on every vein:

| Pickaxe | As strong as | Where from |
|---|---|---|
| Garren's Iron Pickaxe | iron | Given with The Iron Pickaxe |
| Iron Pickaxe (Reinforced) | iron, Efficiency 2, Unbreaking 2 | Reward for The Missing Miner |
| Silver Pickaxe | diamond | the forgemaster: 2 Gray Ore, 3 Silver Ore, 120 Mahni |
| Marshcoffin Pickaxe | netherite, about 6 seconds a vein | the forgemaster: 3 Silver Ore, 2 Marshcoffin Fossils, 300 Mahni |

---

## Origins

New players choose an origin before their class. The series has eight origins. The pack has two of them today:
**Average Joe**, the ordinary start in Firstia with its people and quests, and the **Wanderer**. Their NPC effects,
and the other six origins, need NPC affinity (how much each NPC likes you), which the pack doesn't have yet.

| Origin | Japanese | Effect | In the pack |
|---|---|---|---|
| **Wanderer** | 彷徨う者 (Samayō Mono) | Hard mode: start alone in the wilds (see below) | Yes |
| **Guiding Blood** | 尊き血 (Tōtoki Chi) | NPCs start out liking you more, but NPCs with high Karma target you more often | Planned |
| **Private Hero** | 在野の雄 (Zaiya no Yū) | Clearing a quest raises NPC affinity more; the more quests you clear, the further your name spreads among NPCs | Planned |
| **Beast Child** | 獣の子 (Kemono no Ko) | Moves better in natural areas; starts in an exploration area | Planned |
| **Average Joe** | 凡民 (Bonmin) | NPCs are less wary of you, by the same amount at every level. Starts in Firstia | Yes (the effect is planned) |
| **Swordsman** | 剣客 (Kenkaku) | NPCs like you more while you carry a sword or katana; special rules for who can accept some quests | Planned |
| **Optimist** | 楽天家 (Rakutenka) | NPC affinity shifts with your HP and MP percentages and with how you act | Planned |
| **Bluffer** | 一見の実力者 (Ichigen no Jitsuryoku-sha) | NPC affinity changes with the rank of your equipment | Planned |

The **Swordsman** origin is not the Swordsman class.

### The Wanderer's Path

The **Wanderer** is hard mode — the path Sunraku chose — and cannot be undone.

- **Traits:** +2 Luck (better drops) and −10% armour, permanently
- **Start:** a random spot in a forest, alone. Firstia's people turn away strangers from the wilds
- **The Dream Penalty:** die before you sleep at Secondil's inn (*A Soft Bed at Last*) and you wake in Firstia with
  your level, EXP, Mahni, stat points, skill progress and dropped items gone — it was "only a dream". You keep your
  class, skills and traits, and Firstia is open to you from then on
- **First Survivor:** kill the Ravenous Snake while the penalty is on, then sleep at Secondil's inn. Garren then
  welcomes you with **Fellow Survivor** (150 EXP, 75 Mahni, a full meal) and his questline opens without the delivery
- **The Long Way Back:** return to Firstia as a First Survivor and its people greet you differently. The farmer
  leaves **A Brother's Letter** for Garren (250 EXP, 100 Mahni, Fresh-Baked Bread)

---

## Items and weapons

**[ITEMS.md](ITEMS.md)** lists every item with its icon, stats, description, where it comes from (drop
chances, quest rewards, shop prices) and its give command. It is generated from the packs, so it is always current.
It also marks the 28 items that nothing in survival gives yet.

Every weapon has a 3D model in the hand and a drawn icon in the inventory, and one of six **rarities**, which gives its tooltip a
frame, a badge and a name colour. Under the badge it says **damage**, **speed** and **durability**, then what the weapon does besides
(Effect) and a few words about it (Information). Paired weapons are two items, one for each hand.

| Rarity | Weapons |
|---|---|
| **Common** | Wooden Sword, Stone Sword, Stone Axe, Iron Sword, Iron Dagger, Iron Spear, Thirdrema Guard Spear, Iron Hammer, Wood Staff, Stone Staff, Fossil Rod, Wood Shield, Stone Shield, Mercenary Twinblades, Rust Saber, Goblin Hand Axe |
| **Uncommon** | Marsh Daggers, Fossil Nail Dagger, Fossil Tail Sword, Fossil Spine Spear, Mire Straight Sword, Bog Spear, Mudclod Stone Hammer, Redcap Iron Axe, Crescent Blade; the Reinforced and Silver Pickaxes |
| **Rare** | Vorpal Choppers, Ravenous Serpent Spear, Super Cat-Teaser, Vorpal Sledge, Giant-Killing Skewer; the Marshcoffin Pickaxe |
| **Epic** | Togetsu, Ducusram, Empire Bee Twin, General Dullahan's Decapitator, Blue Predator, Slaughter Bringer, Zanbaralia |
| **Legendary** | Whalelore, Gilta Brille, Dis Pater, Flame General's Decapitator |
| **Unique** | Wethermon's Blade, Antinomy, Holy Spear Caledfwlch. Only for gear tied to the Colossi and for what the series itself calls a unique weapon |

Armour has rarities and the same tooltip, with **armour**, **toughness**, **knockback resistance**, **health** and **durability**. Rarer armour
protects better. A whole set of plain iron gives 15 armour; the Guardian's Great set gives 19, with 4 toughness and 20% knockback resistance.

| Rarity | Armour |
|---|---|
| **Common** | Starting leather and chainmail, Beginner Leather Chestplate, Basic Armor Piece, Garren's Basic Iron, Secondil Guard set, Thirdrema Guard set |
| **Uncommon** | Splitblade set (13 armour), Guard Issue Cloak, Red Hood |
| **Rare** | Battlehorn Helm "4A" (+2 health), Guardian's Great set, Garren's Plated Vambraces |
| **Epic** | Lacedaemon Helm and Girdle (+6 health) |

Everything else has the tooltip too: materials, food, skill books, quest items, trophies, building blocks, the Status Crystal and the Quest Journal.

All of it is in three lists: `tools/weapons.json`, `tools/armor.json` and `tools/items.json`. After changing one, run `tools/gen_weapons.py`,
`tools/gen_armor_items.py` or `tools/gen_items.py`, then the generators named at the top of `tools/gen_weapons.py`.

**[STYLE.md](STYLE.md)** is the style guide: pixel size, colours, movement and effects for anything new.

---

## For server admins

Everything below needs OP.

### Setting up a world

The world map is made by script and is still growing (Firstia, the Rampant Forest, Secondil, the Diremarsh, Thirdrema, the Prismatic Forest Grotto and Rabituza so far): see [tools/world](tools/world/README.md). In a world
of your own the pack does not build the towns, but it has [blocks and houses](#building-blocks-and-houses) for them. Place the people yourself. Each command places the NPC where you stand,
facing you:

```
/function slf:npc/place/<name>
```

| Town | `<name>` |
|---|---|
| Firstia | `elder`, `alchemist`, `guard_captain`, `farmer` |
| Secondil | `marrow`, `lysa`, `halvor`, `borric`, `bartender`, `garren`, `forgemaster` |
| Any town (no quest, a few words when clicked, several looks each) | `townsman`, `townswoman`, `town_guard`, `secondil_guard`, `merchant`, `adventurer`, `child` |
| Thirdrema (no quest) | `thirdrema_guard` (two looks, after the anime; stands to attention, so it doesn't turn to you) |
| Rabituza (no quest yet) | `emul`, `vysache` (seated, needs 3 blocks of room), `bilac` (the smith, swings her mallet), `rabbit` (four looks) |

Everyone has a body of their own and turns to whoever comes close. Worlds where they were placed as villagers
get the new bodies by themselves.

**Townsfolk who walk about.** In Firstia 24 more townsfolk walk the streets: they stop at stalls and doors, keep to the right, step aside for whoever
is in their way, and stop for a player who talks to them. They come by themselves when a player is in town and go when nobody is, in any world
with the town of the world map (the pack looks for its mark at 0 72 0), so there is nothing to place. Their routes are in
`tools/town_walks.json`: change it, run `python tools/gen_walks.py`, and `python tools/gen_walks.py check firstia map.png` to see that nothing
stands in the way (needs numpy). If something is built on a route later, they turn round in front of it. All 24 cost the server about 1 ms of a tick's 50, a hundred about 2 ms; an empty town costs next to nothing.

`/function slf:npc/remove` removes NPCs within 8 blocks.

| Command | What it does |
|---|---|
| `/function slf:wanderer/set_firstia_inn` | Marks where Wanderers wake from the dream |
| `/function slf:wanderer/set_forest` | Marks the Rampant Forest's centre; Wanderers start within 64 blocks |
| `/function slf:mob/boss/ravenous_snake/lair/set` | The Ravenous Snake lives where you stand, and nowhere else (`lair/remove` undoes it) |
| `/function slf:spot/set {id:"miner"}` | The place of a Diremarsh quest is where you stand: `miner` (Tomic's dig), `redcaps` (their camp), `digger` (the Mud Digger's canyon); `spot/remove` undoes all three |
| `/function slf:mob/boss/ravenous_snake/lair/set_gate` | The bridge it guards begins where you stand; look across it |
| `/function slf:town/upper/set` | The gate of Thirdrema's Upper Tier is where you stand, the tier to the west of it: players below level 30 are sent back; `town/upper/remove` ends it |
| `/function slf:town/magic_door/set {id:"secondil"}` | Marks where a magic door is (your back to its wall); the other end is `{id:"rabituza"}`. The world map has both. `slf:town/magic_door/lock`: only players with the tag `slf.rabituza_guest` get in; `unlock`: everyone, as at first |
| `/function slf:town/inn/set` | One rests within 8 blocks of where you stand (`town/inn/remove` undoes it) |
| `/function slf:spot/set {id:"start"}` | Newcomers choose their origin and class where you stand. Keep that chunk loaded |
| `/function slf:area/set/<town>` | Marks the town's centre for its area banner (`firstia`, `secondil`, `thirdrema`, `rabituza`, `vorpal_colosseum`); `slf:area/remove/<town>` undoes it. That one chunk stays loaded |
| `/function slf:area/banner/<area>` | Shows you an area's banner, to check how it looks |
| `/function slf:altar/place` | Builds the Altar of Awakening four blocks south of you (otherwise it rises on its own) |
| `/function slf:altar/remove` | Retires the altar; a new one rises when someone needs it |
| `/function slf:admin/reset_player` | Wipes your own SLF progress |
| `/function slf:setup` | Re-registers the scoreboards (safe at any time) |

**Goblin camps:** `/function slf:mob/camp/place` where you stand (level ground, 5 by 5 blocks free) puts the chest and the goblins; `/function slf:mob/camp/remove` takes the nearest one away.

**Only our own monsters:** with `/function slf:admin/own_monsters {on:1}` no plain zombie, skeleton, creeper, spider or other wild monster of the game is left in this world. Zombies
turn into what lives in the area (Goblins, Orcs, Almiraj and Vorpal Bunnies in the forest, Redcaps in the marsh at night, up to three weak Goblins in the open), the rest goes. It holds about
33 goblins within 110 blocks of a player in the forest at night, for each player; towns stay free of them. Named monsters and those you placed stay. `{on:0}` turns it off, which is how a world starts.

**How fast players level:** `/function slf:admin/exp_rate {n:15}` makes all EXP in this world, from kills and quests alike, count 15 times. 1 is the pack's own pace.
`/function slf:alpha/start` is only our own monsters, EXP at the pack's own pace, and the closing message of the alpha, for whoever first reaches Thirdrema.

### Spawning and giving

```
/function slf:mob/<mob>/spawn          goblin, red_hat_goblin (Redcap), orc, mud_frog, ground_sheep, quad_beetle,
                                       empire_bee_worker, empire_bee_hunter, empire_bee_queen, general_dullahan, crystal_scorpion,
                                       golden_scorpion, vorpal_bunny
/function slf:mob/boss/<boss>/spawn    ravenous_snake, mud_digger, lycagon, ctarnidd,
                                       siegwurm, wethermon
/function slf:give/<item>              any item (tab completion lists them)
```

Set a monster's level first with `/scoreboard players set #spawn_lv slf.mob_level <level>`.

### Ore veins

```
/execute positioned <x y z> run function slf:ore/place/<gray|silver|fossil>    a vein in that block; keep the block above it free
/function slf:ore/remove                                                       takes the nearest one away (within 6 blocks)
/function slf:ore/regrow_all                                                   every loaded vein is back at once
```

The vein's rock is reinforced deepslate, which this pack makes minable and gives the look of marsh rock, also in ancient cities.

### Building blocks and houses

Thirty-eight blocks of our own, which you place and break like any other. Ordinary blocks keep their look, but for some *waxed* copper
(without wax it looks as ever): the oxidized door is the Green Town Door, the exposed one the Arched Town Door; exposed cut copper is Orange Tiles, weathered cut copper
Blue Tiles, both with stairs and slab; exposed copper is Tan Cliff Rock, weathered copper Pale Cliff Rock.
Waxed oxidized cut copper (with stairs and slab) is Rabituza's Red Tile.
For the Grotto: oxidized copper and the plain, exposed and weathered chiseled ones are blossom bark (violet, teal, pink, golden), oxidized chiseled is Pink Mushroom Cap,
the exposed and weathered grates are Red and Pale Cleft Light.
Windows one can look through are iron doors in a state that never comes up by itself (open without power: `tools/glass.py`); real iron doors keep their look. The unwaxed oxidized copper block, chiseled copper and grate are Timber Framing (posts, beam, brace), the unwaxed oxidized bulb is Violet Cliff Rock.
For the streets of Thirdrema: End Stone Bricks are Old Street Bricks (Purpur Blocks the same, turned, for streets that run east to west), in the colours of a brick by a friend of the owner (`old_street` in `tools/block_art.py`).

For Firstia: the plain copper block is Weathered Clapboard, the plain grate a Small Lattice Window; the bulbs are Weathered Boards (plain), the halves of a Lattice Window
(exposed below, weathered above) and Trodden Earth (oxidized); the weathered door is the Weathered Door.

| For | `<block>` |
|---|---|
| Rabituza | `red_roof_tiles`, `cream_plaster`, `timbered_cream_plaster`, `rabbit_crest`, `pale_paving`, `white_town_bricks`, `tan_flagstones`, `grey_house_bricks`, `dark_boards`, `warm_paving` |
| Vysache's palace | `palace_boards`, `palace_wood`, `palace_roof_tiles`, `paper_window` |
| Human towns | `orange_roof_tiles`, `warm_plaster`, `timbered_warm_plaster`, `grey_setts`, `grey_town_stone` |
| City walls and gates | `city_wall_bricks`, `carved_capital` (head of a column), `dentil_moulding`, `carved_frieze` |
| House fronts of Thirdrema | `sage_plaster`, `ochre_plaster`, `grey_plaster`, `rose_plaster`; with a beam: `cream_beam`, `rose_beam`, `sage_beam`, `ochre_beam`, `grey_beam`; `cream_post`, `rose_post`, `cream_braces`; windows, two blocks high: `oak_window_low`/`_high`, `white_window_low`/`_high`; `green_shutters`, `plum_shutters`; `street_bricks` |

```
/function slf:block/give/<block>       a stack of it (slf:block/give_all: a stack of each)
/function slf:build/<building>         rabbit_house, rabbit_shop, round_tower, town_gate, town_wall,
                                       rabbit_statue, town_house
/function slf:build/remove             takes the nearest of those within 16 blocks away again
```

A stonecutter makes the blocks too (bricks into roof tiles, terracotta into plaster, stone bricks into paving ...).
A building appears three blocks in front of you with its door towards you. **It replaces whatever stands there, and
removing it leaves grass, not what was there before**, so try it on open ground first.

They are spare looks of the huge mushroom blocks and their stem, so three things to know: don't put ordinary mushroom blocks
right next to them, don't push them with pistons, and don't copy them with `/clone` or a structure block by an odd
number of blocks or turned (they would change their look). They are all full blocks; use ordinary stairs and slabs with them.

### The palace of Rabituza

`/function slf:build/palace` grows Vysache's palace on its giant tree in front of you: 110 blocks wide and 95 high, in about seven
seconds. It asks first, because it replaces what stands there; stand at the edge of open, flat ground.

- **The way up:** the door at the foot of the trunk, the winding stair inside, the ledge with the two arches, then the long steps to
  the yard. No jumping needed.
- **Inside:** the front hall, and behind it Vysache's hall with him, Emul and an attendant on the seat before the gold screen.
- **Up the ladders:** Bilac's smithy with its brick hearth, anvil and the weapons on the wall (the anvil, smithing table, grindstone and so on all
  work); the Skill Garden with its file cabinets, desk, enchanting table and flower beds; and Vysache's lookout with his bed.
- **Rabituza's air:** the place gets a biome of its own (`slf:rabituza`): mint green leaves, a pale sky, and no monsters. A new biome only
  arrives when the server or world is **restarted** after installing the pack; until then the leaves have the colour of the land around.
- `/function slf:build/palace/remove` takes it away again: grass where the tree stood, and plains as the biome.

The ground is loaded while it is being built, so the view distance doesn't matter. To remove it, stand under the tree or in the palace.

### The showcase

`/function slf:test/showcase` builds a 62 x 49 plaza where you stand (it asks first, because it clears the area: use a
flat test world). Every item floats on a display with its name, SLF's monsters and one mob per card shade stand still
for you to hit, everyone from the towns stands ready to talk, signs hand out kits and summon the area bosses, and the
east wing has **every armour set on an armour stand**.
`/function slf:test/showcase/mobs` puts the monsters back after a fight; `/function slf:test/showcase/remove` takes
the displays, mobs and NPCs away. New items, monsters and NPCs appear after `python tools/gen_showcase.py`
(a new armour set also needs a line in its `SETS`; it stops and says so).

### The full test world

`/function slf:test/world` puts everything in one place: the showcase (with the armour stands) in the middle, the palace on its giant
tree to the north, and to the south a street with all the ready-made buildings and a wall of the building blocks. Purple signs in the plaza take you around. It asks first (it needs about 120 x 250 blocks: use a flat
world) and takes a few seconds; `/function slf:test/world/remove` takes it away again.

There is also a ready-made world for `.minecraft/saves`, with the data packs and resource packs inside, so nothing else
has to be installed: `python tools/make_test_world.py` makes the zip (it needs a server jar, see
[tests/live/README.md](tests/live/README.md)). Minecraft warns about "experimental settings" when you open it, because
the pack has its own biomes: choose "I Know What I'm Doing!".

### The test menu

`/function slf:test/menu` opens a clickable menu with every tool:

| Row | What it does |
|---|---|
| Items | Kits of weapons (Common to Rare, Epic to Unique), armour, skill books, materials and trophies; clear inventory |
| Class | One button per class: resets you, then grants the whole lineage at the level it needs |
| Level | Set your level, jump to 99 (99 Extend), +1,000 EXP, record a boss kill |
| Stats | +10 points, every stat to 20 or 0, fill mana |
| Skills | Learn every skill, try out the combat skills with two daggers (`/function slf:test/combat`), finish the one you are focusing, +1 Knight Trial |
| World | Karma 100 or 0, place or remove the altar, an Altar Compass, build the showcase or the full test world |
| Mobs | Spawn each monster; remove SLF mobs nearby |
| Bosses | Spawn each area boss and Colossus; set midnight or morning |
| NPCs / Secondil | Place each NPC; 5 Wild Herbs; the quest log |
| Rabituza | Place Emul, Vysache, Bilac or a resident |
| Blocks / Buildings / Palace | A stack of every building block; put up or remove a ready-made building or the palace |
| Origin | The origin choice; become a Wanderer; set Firstia's inn and the forest |
| Me | Status sheet, +100 Mahni, the player menu, reset yourself |

---

## For contributors

See **[CONTRIBUTING.md](CONTRIBUTING.md)** for naming conventions, how to add a skill, class or item, and the
scoreboard reference.

### Layout

| Path | What it holds |
|---|---|
| `data_pack/` | The game logic, all in `data/slf/` (`function/`, `advancement/`, `loot_table/`, `tags/`) |
| `resource_pack/` | Models, textures and names |
| `tools/` | Generators (below) |
| `tests/` | File checks, and `tests/live/` for tests on a real server |

### Generated files

Edit the generator, not its output. A test fails while an output is out of date.

| Generator | Writes |
|---|---|
| `tools/gen_classes.py` | Every job: grants, the evolution menu and checks, the class name on the status sheet |
| `tools/gen_test_commands.py` | Give commands, kits, class setups and the test menu |
| `tools/gen_item_docs.py` | `ITEMS.md` |
| `tools/gen_mob_models.py` | Mob bodies and heads, and the newer item icons |
| `tools/gen_mob_anim.py` | Smooth mob movement (`mob/rig`), from the `"rig"` part of a mob's file in `tools/ref_models`. Goblins, Redcaps, orcs, Ground Sheep, Quad Beetles, Empire Bees, General Dullahan, Wyvern Zombies, Crystal Scorpions, the Golden Scorpion, the Mud Digger, the Ravenous Snake, Lycagon, Wethermon, Ctarnidd and Siegwurm |
| `tools/gen_effects.py` | Attack effects (`slf:fx/*`): warning rings, cracks, shock waves, splashes, poison pools, lightning, wind, claws |
| `tools/gen_weapons.py` | The weapons from `tools/weapons.json`: rarity, damage, speed, wear and text (`slf:give/*`, drops), and the rarity frames |
| `tools/gen_armor_items.py`, `tools/gen_items.py` | The armour from `tools/armor.json`, and everything else from `tools/items.json`: numbers, text and tooltip (`slf:give/*`, drops) |
| `tools/gen_weapon_models.py` | How those weapons look: 3D in the hand, an icon in the inventory |
| `tools/ref_models/*.json` | Every weapon, mob and armour set drawn for the packs, from reference art where there is any. Baked by the `minecraft-model` skill (`.claude/skills/minecraft-model/SKILL.md`) into `tools/ref_models/baked`, where the generators above and below pick them up |
| `tools/gen_skill_passives.py` | Skill bonuses and `SKILL_EFFECTS.md` |
| `tools/gen_item_textures.py` | The flat item textures (placeholders: hand-made pixel art is very welcome) |
| `tools/gen_ui.py` | The Holo UI from `tools/ui_config.json`: menus and containers, boss bars, the status pills under the compass (`slf:ui/pills`), notices (`slf:player/hud`), the player HUD (`slf:ui/bars`), area banners (`slf:area/*`), mob health panels (`slf:ui/panel/*`), the LEVEL UP / CLASS CHANGE / boss-defeated banners and boss intro cards (`slf:ui/fanfare/*`, `slf:ui/boss_intro/*`), status-effect cards (`slf:ui/status/*`), the quest tracker (`slf:ui/track/*`), damage numbers (`slf:ui/dmg/*`) |
| `tools/gen_npcs.py` | The people: skins, clothes, hair and what they carry, `slf:npc/body/*` and `slf:npc/place/*`, and what the townsfolk say. Their looks are in `tools/npc_looks.py`; the rabbits of Rabituza are in `tools/rabbit_npcs.py` |
| `tools/gen_walks.py` | The townsfolk who walk about: `slf:npc/walk/data` and a folder for each town, from `tools/town_walks.json`; `check` builds a town and looks for anything in the way. The functions that walk (`slf:npc/walk/step` ...) are written by hand |
| `tools/gen_blocks.py` | The building blocks (`slf:block/*`): blockstates, models, items, drops and stonecutter recipes; their textures are drawn by `tools/block_art.py` |
| `tools/gen_town.py` | Doors, wall lamps, signs, awnings and flower crates for the house fronts of Thirdrema, roof tiles, cliff rock, the bark, mushrooms and giant flowers of the Grotto (`slf:town/*`) |
| `tools/gen_buildings.py` | The ready-made buildings (`slf:build/*`) and their roof models |
| `tools/gen_palace.py` | The palace on the giant tree (`slf:build/palace`): its structure files, the roof model and Rabituza's biome; its textures are drawn by `tools/palace_art.py` |
| `tools/gen_ore.py` | The ore veins: how they look, what they drop and how they grow back (`slf:ore/*`); drawings in `tools/ore_art.py` |
| `tools/gen_spirit_fist.py` | Spirit Fist: the colours, their numbers, flames and window, and Monks without weapons (`slf:fist/*`) |
| `tools/gen_combat_skills.py` | The combat skills: numbers, effects, combos and their window (`slf:combat/*`) |
| `tools/gen_dual_wield.py` | A weapon in the off hand (`slf:dual/*`) |
| `tools/gen_focus_and_stats.py` | What the stats do (`slf:stats/apply`) and how fast skills are learned (`slf:skills/sp_tick`, `slf:focus_plus/*`) |
| `tools/gen_shop.py` | The shops: their windows, prices and buying, from `tools/shops.json` (`slf:shop/*`) |
| `tools/gen_dialogs.py` | The talk box: everything NPCs say and offer, from `tools/dialogs.json`, with portraits (`slf:dialog/*`, `slf:talk/*`) |
| `tools/gen_guide.py` | The marks over quest givers and the compass (`slf:guide/*`). A new quest needs a line in its `NPCS` and `TARGETS`. Run it after `gen_ui.py` |
| `tools/gen_start.py` | The white room's windows and flow (`slf:start/*`) |
| `tools/gen_menu.py` | The status window, the Status Crystal in slot 9 and the Quick Actions launcher (`slf:menu/window`, `slf:menu/crystal/*`) |
| `tools/gen_showcase.py` | The showcase plaza (`slf:test/showcase/*`): every item, monster, boss, person and armour set |
| `tools/gen_test_world.py` | The full test world (`slf:test/world/*`): run it again after adding buildings, blocks, armour or items |
| `tools/make_test_world.py` | That world as a zip for singleplayer, with the packs inside |
| `tools/gen_armor.py` | Worn armour: equipment assets, worn textures and icons, from the finished art in `tools/ref_models/baked`. New armour also needs `gen_showcase.py` re-run; `tools/render_armor_preview.py <set> out.png` draws a player wearing a set |

### Tests

```
python -m pip install -r tools/requirements.txt
python -m unittest discover tests
```

These read files only and take a few minutes. The generators and tests need Python 3.11, NumPy 2.0 and Pillow 11.3 or newer:
older ones draw some pixels differently, and the tests then ask to "bake again" though nothing is out of date. `tests/live/` starts a real 26.2 server, logs a real player in and plays
through the pack (about 300 tests, about 15 minutes); see [tests/live/README.md](tests/live/README.md).

---

## Planned

Described in the design or the lore, but not built yet:

- **Thirdrema's** quests and castle, and everything beyond the city
- **More jobs:** the craft lines (Blacksmith → Master Craftsman, the hidden Ancient Craftsman → Divine Craftsman),
  the hidden Revenger, the Magic Archer, and the hidden **Mastermind** (全能たる叡智, "Omnipotent Wisdom"), which
  follows Sage; open slots in the class tree are kept for hidden and craft jobs
- **The Skill Garden** (combining two skills into a new one, run by Skill Gardeners such as Elke; Firstia's tutorial
  introduces it), skill levels I–X, and skill evolution chains
- **The six other origins** (Guiding Blood, Private Hero, Beast Child, Swordsman, Optimist, Bluffer) and the NPC
  affinity they and Average Joe need
- **Vorpal Soul gates** for heroic skills, and karma affecting how NPCs treat you
- **Arcanum** (神秘): at level 99, Arcanoom, the Monk of Awakening, offers you a card of the Major Arcana — a
  sub-job that raises your stats with a penalty, chosen by how you have played (The Fool: halved skill recast, but
  healing items may fail and debuffs hit twice as hard)
- **Race conversion** in the Altar of Awakening's lower floor (elf, fishfolk, beastfolk, birdfolk, insectfolk,
  dwarf, giant), each with its own stat boost
- **Goldhuneenay the Inexhaustible**, **the Orchestra of the Doom Echo** and **Vysache the Undying**
- Ctarnidd's grails, and techniques from the series for Ctarnidd and Siegwurm
- **Shop armour from the series:** the Mercenary's Helm (傭兵の兜), the Snakeskin set (蛇革) and the Hard Chain set,
  and the Stone Shield
- **Crescent Blade** (formerly Bilac's Crescent Blade) sold in a shop in another town
- Survival sources for the items marked in the catalogue (14 of the weapons: most wait for a monster of their own)
- Balance: every number in the pack is a first pass
