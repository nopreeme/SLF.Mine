---
name: minecraft-model
description: Turns reference images (anime shots, manga, concept art) into finished Minecraft Java 26.2 models for this pack - 3D weapons, mobs and enemies, worn armour, with their textures and icons. Use it whenever someone wants to make, remake or improve how a weapon, tool, mob, boss, enemy, mask or armour set looks, or hands over a picture and wants it in the game.
---

# Reference image to Minecraft model

The bar: someone who knows the series names the thing at a glance, from a screenshot of the real game. A model that only
"has the right colours" is not done. **`STYLE.md` in the repo root sets the pixel size, colours, movement and effects: read it first.**

The method is the same for everything: **trace the art, let the scripts build and paint, compare side by side, fix, repeat,
then look at it in the real client.** Never place boxes by eye from memory.

| Making | Script | Spec to copy from (`tools/ref_models/`) |
|---|---|---|
| Weapon or tool, seen flat in the art | `refmodel.py` | `marsh_dagger.json`, `gilta_brille.json` (traced, shared colours); `togetsu.json` (colours taken from the art itself) |
| Weapon seen at an angle, in a manga panel, or never drawn | `refmodel.py` | `iron_sword.json`, `slaughter_bringer.json`, `giant_killing_skewer.json` (drawn straight on the pixel grid) |
| Shield | `refmodel.py` | `wood_shield.json` (`"pose": "shield"`, a 28 pixel circle) |
| Mob, creature, anything rounded | `mobmodel.py` | `vorpal_bunny.json`, `mud_frog.json`; on two legs with a weapon, moving smoothly: `goblin.json`, `orc.json` (heavy and slow); a variant of another mob: `red_hat_goblin.json` (`extends`); on four legs with a big mouth: `mud_digger.json`, `ground_sheep.json` (small enough to ride its mob); on six legs, with parts that break off: `quad_beetle.json`; flying: `empire_bee.json`, `empire_bee_queen.json`; a rider and its horse in one, a sword in the hand: `general_dullahan.json`; all spikes and facets: `crystal_scorpion.json`; a snake or anything long, in parts that follow each other: `ravenous_snake_head.json`, `_body`, `_tail` |
| Worn armour | `armorpaint.py` | `splitblade.json`; with a 3D helmet `guardian.json`; a cloak `guard_cloak.json` |
| Person (NPC): skin, loose clothes, 3D hair, beard or hat | `skinpaint.py` | `elder` or `person(...)` in `tools/npc_looks.py` |

Scripts are in `.claude/skills/minecraft-model/scripts/` (Python with numpy and Pillow); each explains its options at the top.

## Steps

1. **Get the art.** Use the user's picture, or `getref.py --search <word>` and `getref.py "<File>.png"` for the wiki. Run it
   in the scratchpad: the art is not ours, so it never goes in the repo. Look at it full size. If there are several, choose
   the one that shows the whole thing with the least angle, and use the others for the back and the colours.
2. **Read it before tracing.** Write down the three or four things that make it recognisable (Togetsu: the crescent, the
   notch, the seam, the red bead). These must survive at game size. Everything else is optional.
3. **Trace it.** `grid.py ref.png out.png x0 y0 x1 y1 50 1.8` shows a crop with coordinates in the picture's own pixels.
   Copy the outlines into a spec, back to front. `grid.py ref.png out.png --spec spec.json` lays them over the art: check
   it before building, as an outline that is off here is off for good.
4. **Build.** `<script> spec.json --ref ref.png --out <scratch>` writes a sheet with the reference beside the model from
   several sides. Open it and go through the checklist.
5. **Fix and rebuild** until the checklist passes. Expect three to five rounds.
6. **Bake and wire in** (below), then check in the real client, then run the tests.

## Checklist, with the sheet open

- Squint: is the silhouette the same as the reference? Is each of the recognisable things there?
- Thickness: turned 40 degrees, does it have depth, a thinner edge, a rounder grip? Flat sheets look like stickers.
- Colour: four to six steps from dark to light in each palette, the dark ones shifted towards blue or purple and not just
  black. Sample the art; its shadows are part of the design.
- Faces: eyes are big enough to read (at least 5 texels across), with a dark rim and a white glint.
- Symmetric things are symmetric: same number of texels each side of the middle.
- No stray texels, no colour leaking round a corner (raise that decal's `facing`), no camouflage from too much `fur`.
- The back is designed too. Players see the back of armour and mobs most of the time.
- The 32x32 icon can be told apart from its neighbours in the hotbar.

## What the scripts cannot decide

- **No art exists:** design it from what it is made of in the story, say so in the spec's `source`, and show it to the user
  before calling it final.
- **Pixel size:** see STYLE.md. For a weapon leave out `unit` and `size`: it then gets 1/32 block pixels in the hand by itself, and
  thickness (`depth`) is given in pixels. Leave out `texels` too to draw on the grid: x from the middle, y down from the tip.
  With traced art give `texels`, the length in pixels. +x is the sharp side; use `"mirror": true` in the spec if the art has it on
  the other side. On a part or stroke `"mirror": true` adds its copy on the other side.
- **Calm blades:** set `light` to about 0.4 and `base` near 0.5 on big surfaces, or every step of the outline throws its own stripe.
- **Size limit:** coordinates must stay in -16..32, so 48 units at most. For a long spear make the texels finer and the shaft
  longer; do not just enlarge the head.
- **Face budget:** at most 550 faces for a mob and 520 for a weapon; the scripts print the count and `tests/test_ref_models.py`
  checks it. The scripts already drop buried faces (in a rig: only what the same bone covers, as it stands) and join the rest, so an over-budget model needs simpler shapes: a bigger
  `step`, or `"soft": 0` on arms and shins. Spend faces on the head and outline, not on limbs. Mobs matter most, since a
  whole group can be on screen. A boss, of which there is only ever one, may have 800 for each model.
- **Teeth, hair, webbing:** thin plates with `"flat": true` cost two faces instead of dozens. A few separate teeth of
  different sizes read as teeth; a full row reads as a white fence.
- **Long bodies:** lay the parts along z (`"along": "z"`, `"tube"` for a bent neck) and give every part the same scale lengthwise in
  the game, so that `"scales"` and belly bands run on from one part to the next. Change only the thickness.
- **Armour is painted on boxes.** The game draws only the body's own shape for chest, legs and boots. Only the head slot can
  be a real 3D model: give the helmet no `asset_id` and an item model.

## Wiring in

Add `--bake tools/ref_models/baked`. The generators read the baked files, so the pack builds without the art:

- **Weapon:** add it to `tools/weapons.json` (rarity, damage, speed, text; `art` if the finished model has another name) and run `tools/gen_weapons.py`
  and `tools/gen_weapon_models.py`. The blade for the other hand is a weapon of its own; its spec can be a small one with `extends`.
- **Mob:** add its name and poses to `POSES` in `tools/gen_mob_models.py`, then run that. The red hurt copy is
  made there. A `leap` pose becomes `<name>_leap`.
  In the data pack the vanilla mob turns invisible and the model rides it: copy `mob/body/goblin.mcfunction`. Height above the
  feet: translation = scale / 2 - 2.0125 x the zombie's scale. Clear its invisibility once in the client: the body must cover it.
- **Mob that moves smoothly (use this for new ones):** give the spec a `"rig"` with bones and movements instead of `"poses"`;
  `rig.py` explains the keys and `rig.py spec.json --out <scratch>` draws every movement as a film strip. Each bone becomes its
  own model riding the mob, and the game glides it between steps. List the bones in `POSES`, add the mob to `MOBS` in
  `tools/gen_mob_anim.py` and run it: it writes `mob/rig/<name>`. Then call `mob/rig/<name>/body` from `mob/body/<name>`,
  as the goblin does. What makes it look alive: crouch before a swing, hold the raised weapon, strike in 2 ticks, settle slowly;
  drop the hips (`root.move`) when the legs are apart, or the feet float. A goblin costs the server about 0.4 ms a tick in a
  fight, twice a pose-swapped mob, so keep to six or seven bones. Film it in the client: stills hide jerks.
  Hold the weapon with `{"follow": "arm_m", "carry": <the hand>, "angle": ...}` in `groups`, so it sits in the fist, and list its
  parts under the arm's bone. A variant (`extends`) keeps the movements; its new parts say `"bone": "head"`.
- **Boss:** it has its own folder in `mob/boss`. Give it a `"rig"` too and add it to `BOSSES` in `tools/gen_mob_anim.py`, which also
  starts an effect or a hit at a given tick (`run`). `body` summons the parts, `tick` keeps them on the hitbox, `act` picks the
  movement, `gone` lets it fall. One boss may have eight parts and more: there is only one at a time. A limb it has many of (tentacles) is one bone and copies of it (`"like"`). `bright` lists bones that glow, `light` keeps a black mob visible at night.
  If the vanilla hitbox attacks by itself, time the movement to it: see `act` of `siegwurm` (fireballs) and `ctarnidd` (beam).
  Take the hitbox's own items away with another item (`slf:nothing`), not by emptying the slot: players were already sent what it spawned with.
- **Attack effects:** `tools/gen_effects.py` draws them and `slf:fx/<name>` starts one. First a warning ring as big as the attack, for
  as long as the wind-up, then the burst; whoever has left the ring is not hit. When a new body replaces an old one, raise `VERSION` there and in
  `tick`: `rebuild` then swaps it on bosses that already exist. An attack that strikes later or in several places at once: `mob/boss/strike/place`
  puts a ring and a marker there. The game shades an upright drawing by the side it faces (half as bright at worst); lightning leans back 46° to count as facing up. A model much longer than its hitbox must sit further back, or its head ends up inside the player.
- **Person:** add a look to `tools/npc_looks.py` (`python3 tools/npc_looks.py --sheet <scratch> <name>` draws it), list it in `PEOPLE` or
  `FOLK` in `tools/gen_npcs.py` and run that. `person(...)` mixes skin, hair, clothes and hats for townsfolk; a named character gets a
  function of its own. Shade the head's sides with 3D pieces, keep the eyes free (rows 7 to 10 of the face), and start a skirt below the
  belt. A quest giver also goes in `BUSTS` in `tools/gen_portraits.py`; then run that and `gen_dialogs.py`. What they carry is a weapon
  spec with `"pose": "upright"`. At most 300 faces on a head: a town has many. Shoulder plates and a wide skirt can be 3D too, as
  parts of the head's model (`thirdrema_guard`; the body goes down to y = -20, the model only to -16): then list the person in `ATTENTION`, or the head turns without the body.
- **Bow:** `"pose": "bow"`, drawn upright with the arrow pointing to -x and the string on the right; one spec for each stage (`short_bow`, `short_bow_pulling_0` to `_2`).
  It is held where the game holds its own. An item of kind `ranged` with a `model` in `tools/items.json`; `gen_weapon_models.py` does the rest.
- **Building block or house**: a texture in `tools/block_art.py` and a line in `BLOCKS` of `tools/gen_blocks.py` (one spare state is left: `CODES`); a house is a plan in `tools/gen_buildings.py`. Never tilt a face by exactly 45 degrees: the game shades some of them as walls. A roof's entity (`top`) must be in the open, or the whole roof takes the dark of the attic (or give it `brightness:{sky:15,block:0}`, as the palace has). Something huge is a structure file, see `tools/gen_palace.py`. `BLOCKS` is full (15); new blocks need another kind of spare state.
- **Person who isn't human** (the rabbits of Rabituza): a mob spec with a `"rig"` of `body` and `head` (and `arm`), listed in `PEOPLE` and `SIZE` in
  `tools/rabbit_npcs.py`; `gen_npcs.py` builds it straight from the spec. Copy `rabbit_folk_1.json`, or `vysache.json` for someone seated.
- **Armour:** a line in `SETS` of `tools/gen_armor.py` and, in `tools/armor.json`, `"cmd": true` and an `asset_id` for all but the helmet. A cloak: the `wings` layer, copy `guard_cloak.json`. `tools/render_armor_preview.py` draws the finished set. Then a line in `SETS` of `tools/gen_showcase.py`: every set stands on an armour stand there.
- Change the spec and bake again; never edit generated files. A texture polished by hand can be saved over the baked PNG,
  but the next bake would overwrite it, so say so in the spec's `source`.

## The real client

`tests/live/client/README.md` has the setup. `game.py start`, then `scenes.py held` (list weapons in `HELD`), `mobs` (`CLOSE_UPS`),
`armor` (`ARMOUR_SETS`), `flash` (hurt look). After a change: `game.py reload`. Look for:

- First person: the whole weapon is on screen and clear of the crosshair. Set `size` to `[third, first person]`.
- Third person: the hand is on the grip (`grip` in the spec), the edge faces the right way (`edge`).
- The game darkens side faces, so whites turn grey: judge brightness here, not on the sheet. For mobs set `"sides": 0.2`.
- The game never shows an invisible mob's name; `mob/body/name` puts it on the body. Check that name and level are there.

Finish with `python3 -m unittest discover -s tests -p 'test_*.py'`, and show the user the reference beside the in-game shot.
