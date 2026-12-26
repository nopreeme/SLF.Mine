# Style guide

How everything in SLF.Mine should look, so that a sword, a goblin and a menu icon seem to come from the same game.
In one line: **anime shapes, Minecraft pixels, big clean colours.**

![Before and now, and the shared colours](tools/ref_models/style.png)

## 1. One pixel size

A vanilla pixel is 1/16 of a block. Ours is **half that: 1/32 of a block**. It is fine enough for an anime outline and
still looks like Minecraft.

| Thing | Pixel | How to set it |
|---|---|---|
| Held weapons, tools, shields | 1/32 block | Automatic: leave `unit` and `size` out of the spec and draw in pixels |
| Mobs | 1/32 to 1/48 | `density` = 2 to 3 times the mob's scale in the game |
| Bosses | 1/24 to 1/32 | They are big and seen from further away |
| Worn armour | 1/32 to 1/64 | `res` 2 to 4 |
| Inventory icons | 32 x 32 | Drawn by the script from the same shape |

Mobs and armour may be finer because a face needs it; nothing else does. The goblin (1/60) and the small
Vorpal Bunny (1/80) were made before this guide; do not copy their pixel size.
A bigger weapon has **more** pixels, never bigger ones. Lengths: knife 32, sword 44, greatsword 60 to 70, spear 75 to 85.

## 2. Colour

- **Five steps from dark to light** for each material. Dark steps lean to blue or purple, light ones to warm. Never plain
  black, grey or white.
- **Use the shared materials** (`"blade": "@steel"`, from `tools/ref_models/palettes.json`). Make a new palette only when the
  art has a colour of its own.
- **Bright and saturated.** The game darkens the sides of everything, so go one step brighter than looks right on the sheet.
- **Three main colours**: a large one, a second one, and a small bright accent (a gem, an eye, a gold ring).

## 3. Big clean shapes

- Colour goes in **patches of at least 3 pixels**. No speckle, no noise, no single stray pixels.
- Light comes from the **upper left**. One light patch and one dark side are enough.
- One or two drawn lines tell the material: a groove in a blade, a crack, three veins. Not ten.
- Squint test: in plain black, can you still tell which weapon or mob it is? If not, change the outline, not the colours.
- Push what makes it special. Bigger fang, longer ear, wider guard.
- **Real thickness**: blades 1 pixel at the edge and 2 in the middle, grips 3, guards and pommels 4.

## 4. Movement

A hit should read from across a field:

1. **Wind up** for 6 to 12 ticks: crouch, weapon back.
2. **Hold** for 2 to 4 ticks. This is the player's warning.
3. **Strike** in 2 ticks. The damage lands here, not before.
4. **Settle** slowly, 8 to 12 ticks.

Heavy things are slower and hold longer, but strike just as fast. Six or seven moving parts for a mob, more for a boss.

## 5. Effects

- **Warn on the ground first**: a ring or line shows where a big attack will land, for as long as the wind-up.
- **Then hit big and short**: a flash, cracks or a shock ring, gone within a second or two.
- The colour says who did it: earth is brown and gold, poison purple, magic aqua, danger red.
- Whoever has left the ring when it is full is not hit. That makes a boss fair, and the ring worth looking at.
- Same pixels as everything else. Prefer one drawn shape to a hundred particles.

Effects are drawn by `tools/gen_effects.py`; start one with `/function slf:fx/<name>`.

## 6. Limits

At most 550 faces for a mob, 520 for a weapon (most need 80 to 250), 850 for a boss (1100 for Siegwurm, 1250 for Ctarnidd with its eight
tentacles) and 300 on a person's head. A test checks this.

## Making something

Use the `minecraft-model` skill (`.claude/skills/minecraft-model/SKILL.md`). Good files to copy from `tools/ref_models/`:
`iron_sword.json` (simple), `marsh_dagger.json` (traced from art), `giant_killing_skewer.json` (big and mirrored). Always
look at it in the real game before calling it done.
