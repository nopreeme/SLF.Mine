# SLF.Mine design document

What we are building, what has been decided and what is still open. **Read this before starting, and update it in the
same change that makes or alters a decision**, so that nobody works from old information. How the finished parts play
is in [README.md](README.md), how to add things in [CONTRIBUTING.md](CONTRIBUTING.md), how things should look in
[STYLE.md](STYLE.md).

This continues the design documents V2–V6 (May 2026). Comments in the pack also mention a V9; where that differs from
this page, ask.

## The idea

The world of *Shangri-La Frontier* in vanilla Minecraft Java 26.2, no mods: explore a large continent, learn skills by
fighting, evolve classes, meet the series' people and monsters. Everyday players start in **Firstia** and travel west,
town by town. Firstia and Secondil's quests and people are the project's own, since the series skips over them.

## The world map

The owner's map of the whole continent is the layout to follow. It is traced into
[`tools/world_map.json`](tools/world_map.json): towns, roads, coast, special places and the outer lands. The pictures
themselves are not in the repo.

- **15 towns.** Largest: Thirdrema and Nineshill. Then Fifticia, Fourfolkshire and Eighthold. Firstia, in the far
  east, and Secondil are the smallest. Fifticia is in the far west.
- **Travel goes west:** Firstia, Secondil, Thirdrema. From Thirdrema the road splits three ways, and four roads arrive
  in Fifticia.
- **Towns first:** build the towns as anchor points, then the land between them. First region: Firstia to Thirdrema.
- Terrain details of the Rampant Forest, the Diremarsh and the west coast can follow the maps shown in the anime.

| Road | Area |
|---|---|
| Firstia – Secondil | The Rampant Forest |
| Secondil – Thirdrema | Diremarsh Waste |
| Thirdrema – Fourfolkshire | Prismatic Forest Grotto |
| Fourfolkshire – Eighthold | Canyon of Ancient Souls |
| Eighthold – Eleventar | Ruins of Past Glories |
| Eleventar – Fifticia | Barren Darkruin |
| Thirdrema – Fivelle | Deathcrater Lake of Fortunes |
| Fivelle – Sevenburg | The Great Crater of Zenith Decay |
| Sevenburg – Twelmus | The Indomitable Path to The Underworld |
| Twelmus – Fifticia | The Subterranean Labyrinth of Tragic Jade Gloom |
| Thirdrema – Sixenveldt | Iron Ruin of the Divinity |
| Sixenveldt – Nineshill | The Torrential River of Soaring Winds |
| Nineshill – Thirteed | The Great Desert Of Scorching Wastelands and Toxic Rain |
| Thirteed – Fifticia | Great Mythological Forest |
| Sixenveldt – Tenverdt | The Floating Sea of Woven Clouds |
| Tenverdt – Fourtian | Magnanimous Sanctuary |
| Fourtian – Fifticia | The Boardwalk of Flashing Thunder and Countless Harvests |

| Special place | Where | Boss |
|---|---|---|
| Hidden Garden | by the Prismatic Forest Grotto | Wethermon the Tombguard |
| Crystal Nest Cliff | between Eighthold and Fourfolkshire | Goldy Scorpion |
| Weapons Development Lab | north-west of Eighthold | |
| Tearlight Lake | east of the Iron Ruin of the Divinity | |

The towns, the areas and the order of the roads match the table the series' author published; its Japanese names, and what
the wiki says about the terrain, are in `world_map.json`. "Barren Darkruin" and "The Castle Ruins of Endless Fallen
Radiance", both on the owner's map, are two translations of the same place. The Tearlight Lake is a cavern under the Iron
Ruin, the Crystal Nest Cliff lies on top of the canyon, and Siegwurm sits on the continent's highest plateau, in the
Magnanimous Sanctuary. West of Fifticia the **Severed Sea** leads to the **New Land**, another continent.

The Mud Digger holds the Diremarsh. One version of the map also marks "Triathlon", in the colour used for bosses, south
of Tenverdt.

**The continent is the corpse of an ancient giant turtle.** Seen from above, its outline is the turtle's: the outlined
lands around it (north-west, north-east, south-west, south and south-east) are its limbs, part of the continent. They are
**important lands with points of interest**, not decoration: keep room for them in every plan and scale. Their names and
contents are still to come from the owner: don't make them up. The colour legend on the owner's map has no meaning.

## Decided

- Names follow the official English ones: Emul, Vysache, Rabituza, Bilac. "Wethermon" stays.
- NPCs talk in the box at the bottom of the screen; money is Mahni.
- Models follow STYLE.md. Armour isn't made with Meshy. The owner will polish armour and icon textures by hand later.
- Thirdrema and the Diremarsh lie west of Secondil.
- **Map scale: 8 blocks to a unit** of `world_map.json`. The continent is about 18,000 x 11,000 blocks; Firstia to Secondil
  is about 5 minutes on foot at base speed, to Thirdrema 10, to Fifticia a bit over an hour. Stats, armour and items make
  it quicker. The world is for a **server**.
- The land is made by our own generator, [`tools/world`](tools/world/README.md), from the map data.
- Firstia, the town of beginnings, has a simple low stone wall with timber gates.

- **Rabituza's quests** (Emul, Vysache, Bilac) follow who they are in the series: Emul's magic book and carrots, Vysache's
  Vorpal Soul (beat something 20 levels above you), Bilac's Battlehorn Helm "4A". Each can be taken on its own, in any
  order. The series' own scenarios ("Tour of Rabituza", "Invitation from Rabituza", "Rabituza Defensive") are not built.

## Still open

- **Map:** names and contents of the outer lands; the exact shape of forest, marsh, rivers and mountains in the first
  region (now a proposal after the anime's maps).
- How clenching behaves; the five generic skill books; automatic skills for the newer jobs; whether the Splitblade mask
  can be worn.

## Being worked on

| Work | Branch |
|---|---|
| Quests for Emul, Vysache and Bilac (built; not in `Dev` yet) | `claude/dreamy-babbage-3s5lpa` |
| World map: plan of the continent, Firstia with the forest's edge and the coast (built); next the way to Secondil | `claude/map-building` |

## Working together

- Work on your own branch. Pull requests into `Dev` are opened and merged only when the owner says so.
- Edit the generators and their data, never the generated files. Run the tests before pushing.
- Check visible changes in the real game (`tests/live/client`).
- Reference pictures, large world files and anything personal stay out of this public repo.
