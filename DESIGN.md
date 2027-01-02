# SLF.Mine design document

What we are building, what has been decided and what is still open. **Read this before starting, and update it in the
same change that makes or alters a decision**, so that nobody works from old information. How the finished parts play
is in [README.md](README.md), how to add things in [CONTRIBUTING.md](CONTRIBUTING.md), how things should look in
[STYLE.md](STYLE.md).

This continues the owner's design document **V9**, which comments in the pack refer to. Nearly all of V9 is built; what it
says about places and story, and what is still missing from it, is below.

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
- **Terrain:** on a grand scale (V9). It is made by our own generator, [`tools/world`](tools/world/README.md), not with
  WorldPainter as V9 planned.
- Terrain details of the Rampant Forest, the Diremarsh and the west coast can follow the maps shown in the anime.
- East of Firstia the continent is about 200 blocks longer than on the owner's map: the anime shows a river, a lake with an island, a hill and woods there.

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

**The continent is the corpse of an ancient giant turtle**, with its head at Fifticia in the west. Seen from above,
its outline is the turtle's: the outlined lands around it (north-west, north-east, south-west, south and south-east)
are its limbs, part of the continent. They are **important lands with points of interest**, but what they are is not
decided. Until it is, they are there, **covered in fog and closed to players**. Keep room for them in every plan and
scale, and don't make up names or contents. The colour legend on the owner's map has no meaning.

## The places of the first region

What V9 asks for. Compass directions follow the map: V9's part 6.6 has Firstia north of the forest, but it is to the east.

- **Firstia**, the Town of Origins: a busy frontier town in a rustic, medieval style. Wooden cottages, farmland, many
  stalls that teach beginners the game, a town guard and walls. Its gates face the forest.
- **The Rampant Forest** (levels 1–12): a classic beginner forest, peaceful at the edge, with thicker canopy and more
  dangerous animals further in. Wanderers start somewhere inside. No quest givers. The only way out is the **bridge** to
  Secondil, held by the Ravenous Snake: it waits in a small clearing, a round of bare dirt, before the bridge, and nobody crosses before beating it. As in the anime the
  bridge points straight at Secondil's gate, over a canyon with red and brown layers, and at both its ends lies open yellow-green
  meadow with a few trees (biome `slf:bridge_meadow`). From the cave in one of the great slanting rocks one sees two others, as in episode 1.
- **Secondil**, the Crafted City: far more developed, wood and brick on a rising slope, cobbled main streets with stalls,
  tall black iron street lamps. The gates stand in three layers as in the anime: square towers far out, banner piers behind them, the framed door deepest.
  An inn (the first stop, near the bridge side), Garren's armour shop, a weapon shop with
  a blacksmith, a bar, a florist, a western gate towards the marsh. On the hilltop in the middle a **castle**, seen from
  everywhere, closed for now. The long main street ends at the white inn on its own terrace; beside it lie the market square
  with its pale tower and a back alley with a dead end, where the magic door to Rabituza is.
  After the anime: a wall of tan brick, gates with two square towers and red-and-gold cloths, cream half-timbered and brick houses under
  orange roofs, black iron lamps, and over every shop a sign of light. The castle on top is this project's own.
- **Rabituza**, the rabbits' kingdom, through that door only. After the anime: a round town in the forest, a straight avenue to a pale ring wall, behind it the giant tree with
  Vysache's palace, white towers shaped like rabbits, red barrel roofs and round windows, the inn where the door comes out, the Vorpal Colosseum in its hill. Where it lies is not
  on the owner's map; it stands far out in the southern sea. The door is open to everyone for now; in the series one is invited (a quest could give the tag `slf.rabituza_guest`).
- **The Diremarsh Waste** (levels 14–22), as in the series: a wasteland of rock and mud. Level brown mud and murky pools between
  banks of pale rock, and horns of rock that curve up like the fins of sharks. Accents: reeds taller than a player round the
  pools, twisted dead trees, purple algae. The rock is warm and pale. A clear blue sky (biome `slf:diremarsh`): the low fog is off for now, as the owner asked (it began at 4 blocks and was full at 150: `fog_start_distance`, `fog_end_distance`, and `sky_fog_end_distance` 120, with a grey sky `#b3b8b8` and fog `#bcc1bd`). Mud slows you; rock, logs and planks
  free you. A broken boardwalk leads through. Near Secondil the Redcaps' camp in the reeds and Tomic's dig site, three deep pools
  (they are to hum at night), in the far west the Mud Digger's canyon: long, between high folded cliffs, with a gap at each end and low rocks to stand on. Ore veins on the banks: Gray Ore
  everywhere, Silver away from the track, fossils by the deep pools and far out. Redcaps at night, also at Secondil's western edge.
- **Thirdrema**: the capital, where Garren hopes for answers. Built on the world map after the street map in the anime: crooked streets between closed rows of houses, one great gate in the east, three tiers with the
  castle on its hill in the south-west. The Upper Tier opens at level 30, the castle and the exits to the west and south are shut for now. They follow the map: north-west to the Grotto and
  Fourfolkshire, west to the Crater Lake and Fivelle, south to the Iron Ruin and Sixenveldt.
- **Prismatic Forest Grotto**: built on the world map, from Thirdrema's north-west gate (open now) to a shut gate before Fourfolkshire, at half the length of the owner's map. Halls joined by winding aisles: big mushrooms, a pool,
  the nests of the Empire Bees, one huge tree, webs, and the round lair of the Clown Spider last; loops and dead ends beside the way. Quad Beetles and swarms of Empire Bees live there. The Hidden Garden lies beside it.
- **The Hidden Garden**, after the anime: one round, even field of red spider lilies, one huge old tree in the middle, pointed dark crags all round, and always night, with a moon larger than any real one.
  On nights of the full moon the glowing moss goes dark on one small patch of wall in a side hall of the Grotto; whoever looks at it closely opens the passage. From inside it always opens. Setsuna and the Reverse Grave are still to come.

What the manga's own "Strategy Forum" pages (volumes 7 and 14, sent by the owner) say about the towns and beyond:

- **Firstia** is a bit rustic and full of stalls for the waves of new players, so high-level players draw attention there.
- **Secondil** is the outpost for crossing the marsh: inns, weapons and items for sale. You dig for ore in the Diremarsh and the
  **forgemaster**, an old man with a beard behind a counter, makes and "raises" weapons from it.
  Its **guards** wear what the anime shows: a round grey-green helmet with ear flaps, smooth plate, white cloth under the belt
  (`secondil_guard`). Ours: the front of the legs and boots, their words and their spear. Other towns keep the teal `town_guard`.
- **Thirdrema** is the big city, on a mountain like a wedding cake with three tiers: the castle tier for the nobility, the upper
  tier for high-level players, the lower tier for commoners. Alert guards at the gates stop whoever looks odd. They look as in the
  anime (`npc/place/thirdrema_guard`; the generic `town_guard` in teal is for the other towns); what they say is ours.
  The Lower Tier's streets follow the anime: long and short flat bricks, thin pale joints, a few dull pink or ochre, in the browns
  a friend of the owner picked (they match the show's sunlit street). On the main street they lie across it, as in the show;
  the side streets have them the other way.
  Players can wear their armour (`thirdrema_guard`): a pointed helmet over a rust hood, white shoulder plates, a long rust skirt, and carry
  their spear. Ours: the front of the boots.
- **The Iron Ruin of the Divinity** joins Thirdrema to Sixenveldt: a ruin of the Age of Divinity, dark walls with lines like
  circuits, floating blocks of metal, more ruined the deeper you go.
- **Tearlight Lake** is hidden there: a deep blue underground lake with light drifting over it like snow. The Livestide Lake Serpent
  can be fished from it for a lot of EXP.
- **Monk**, a starter job, can't equip weapons or learn weapon skills. It has **Spirit Fist**, a buff started by saying the name of a
  colour; red raises Strength and Vitality.

## Open stories

Planted on purpose and not answered in Secondil. Later areas should pay them off:

- **The sigil** on the Redcaps' banner: nobody in Secondil knows it. Garren thinks somebody in Thirdrema might.
- **The humming** in the marsh's deep pools (Tomic's journal, Old Borric): it leads to the Humming Lich in the Canyon of
  Ancient Souls (built: it hums the same tune before it is seen).
- **Who teaches the Redcaps** to forge iron, plan and call for help: the trail leads west.

## Decided

- Names follow the official English ones: Emul, Vysache, Rabituza, Bilac. "Wethermon" stays.
- NPCs talk in the box at the bottom of the screen; money is Mahni.
- **Townsfolk who walk about** (Firstia first; Secondil and Thirdrema to follow) are extra people: quest givers, shopkeepers and the townsfolk
  placed in the world stay where they are. A walker is the usual mannequin, moved 0.2 blocks every second tick: the game moves its legs by
  itself, so no hidden mob is needed. They follow points joined by lines and don't search for a way, which keeps them cheap; they only step aside for each other and for players. They are
  made when the first player comes to town and removed when the last has left, so nothing about them is in the world's files.
- Worn looks: the Battlehorn Helm "4A" follows episode 17 (one long and one short horn, a curved pair at the sides, a beak between red eyes); its back is ours.
  The Guard Issue Cloak is Halvor's teal cloak and hangs down the back. Basic Iron follows a tiny plate wearer in the street of Eleventar in the anime (not named there); the Red Hood is the
  Redcap Goblin's own. The Guardian's Great, leather and chainmail pieces, the Beginner Leather Chestplate, the Basic Armor Piece and the Lacedaemon pieces are
  our own design: we found no picture of them. Lacedaemon is an old Greek helmet in the Arctus Regalecus's silver, with its burning fins as the crest.
- Models follow STYLE.md. Armour isn't made with Meshy. The owner will polish armour and icon textures by hand later.
- Thirdrema and the Diremarsh lie west of Secondil.
- **Map scale: 2.62 blocks to a unit** of `world_map.json`: the continent is about 6,000 x 4,000 blocks, in the exact shape of
  the owner's map. Towns keep their size. Firstia to Secondil is about 3 minutes on foot at base speed, to Thirdrema 6 (the
  roads wind). Stats, armour and items make it quicker. The world is for a **server**.
- **The land follows the maps shown in the anime** wherever they show it (forest, mountains, lake, river with its three islets,
  bridge), laid on the owner's towns. Compare with them before changing it.
- Firstia has much simpler walls than a castle: a tall wooden palisade; the gates are two huge roped logs with an EXIT board, as in the anime.
- Firstia looks as in the anime's two pictures of it: grey boards, green-grey shingles, sandy streets, a wooded ridge to the west. Boards Lane is that very street.
- **Rabituza's quests** (Emul, Vysache, Bilac) follow who they are in the series: Emul's magic book and carrots, Vysache's
  Vorpal Soul (beat something 20 levels above you), Bilac's Battlehorn Helm "4A". Each can be taken on its own, in any
  order. The series' own scenarios ("Tour of Rabituza", "Invitation from Rabituza", "Rabituza Defensive") are not built.
- **Shop windows** look like the weapon shop in the series: a dark panel with bright blue edges, a glowing tile for each item, its
  name over a green line. One design for every shop, made from `tools/shops.json`; a new shop is an entry there. The shop opens when
  the talk ends, and offers a line in chat instead if the player walked off.
- **The status window** looks like Sunraku's: name and level on top, the job, Mahni over a line, stats in two columns, page names
  down the left side, and gold arrows beside every number while there are points to spend. EXP and skill focus are ours.
- **English only**: no kanji or kana in anything players see.
- **The player HUD is MCGUI Maker's Player HUD** (the owner's wish) in its Ocean look, which is the anime's status bar: light blue name, big orange HP number, green bars. Bottom right: name, level,
  HP on an arc, armour, MP and stamina; bottom left: EXP. The chat stays clear of both.
- **Points and Mahni (or focus) are in a row under the compass** at the top of the screen (the owner's wish: beside the hotbar they looked bad, and above it the chat covered them).
- **Firstia's shop** is the alchemist's, at her house on the west road: health potions and a Wood Shield, for the Mahni of the first quests. She never
  sells antidotes, and no shop's stock hangs on what one player has done for the town: everybody shares it.
- **The Iron Pickaxe** pays Basic Iron Leggings, not V9's chestplate (the owner's decision).
- **Garren's shop** opens to his customers only (after the beef delivery, or as a Fellow Survivor). He sells plain iron
  armour, about 10 Mahni for each ingot in it, and repairs what you wear for 1 Mahni per 10 points of wear. "Trusted of
  Garren" takes 10% off both. Armour from the series can join his stock later.
- **Ore of the Diremarsh**, as in the series: Stone, Gray Ore (plain iron), Silver Ore (gear from it will resist magic) and the rare
  Marshcoffin Fossil (Marsh Daggers are made from it). A vein is shared by everyone, takes about 10 seconds with an iron pickaxe,
  gives little and grows back: 10 minutes for Gray Ore, 20 for silver, 30 for a fossil. The forgemaster asks for
  five or six Gray Ore for a good weapon, as Sunraku is told. Veins stand on rock with free air above; on the map a vein is only
  its marker entity (`slf:ore/place/<kind>`), which puts its own rock there.
- **Pickaxes**: the series only describes one (brown handle, silver pick, very heavy), which is Garren's. The Reinforced, Silver and
  Marshcoffin ones are our own designs. They are real iron, diamond and netherite pickaxes underneath, so they mine every vein.
  The forgemaster makes the last two, from Silver Ore and from Marshcoffin Fossils.
- **Weapons** are one pack and one list, `tools/weapons.json` (the separate 3D weapons pack is gone; its old cube models are in the git
  history). Six rarities: Common, Uncommon, Rare, Epic, Legendary, and Unique for gear tied to the Colossi and for
  what the series itself calls a unique weapon (Antinomy, and Hero Weapons like Caledfwlch). The tooltips are
  MCGUI Maker's: frame, badge, damage, speed and durability with icons, then Effect and Information. The game's own damage lines
  are hidden, so anything that changes a weapon's numbers has to write its text again (`tooltip` in `tools/gen_weapons.py`). Armour works the same from `tools/armor.json`; its rarities are ours, and so are its
  numbers: Common pieces are about vanilla's, rarer ones have more armour, then toughness, then a bonus of their own (health where the series gives Vitality). Everything else is in
  `tools/items.json`: **every item a player can get has our tooltip**, so nothing is handed out with a plain `/give` (`slf:give/<item>` instead; a test checks it).
  The eight starting classes begin with our weapons too, the Short Bow (four models: at rest and three stages of the draw) among them; an arrow in flight still looks like vanilla's. Rarities and numbers are ours: the series has neither, though it calls Gilta Brille and
  Dis Pater "Re-Legacy" gear (both Legendary here). A target can only be hurt twice a second,
  so what counts is damage x speed, with speed above 2 counted as 2: about 6 to 10 for Common, 10 to 12 Uncommon, 11 to 14 Rare,
  15 to 16 Epic, 17 to 20 Legendary, 17 to 22 Unique; heavy weapons sit lower, because they hit hard at once. Paired weapons are two items.
- **Spirit Fist** (`tools/gen_spirit_fist.py`) is the Monk's art, as Oikatzo uses it: naming colours sets the fists on fire. Red,
  Black, Flame Crimson (both), Dark Overstrike (red, blue, yellow), Daybreak (yellow, red, light purple) and Baby Blue Smash (blue,
  white, green) come from the series as the fan wiki (page "Kei Uomi") describes it: what each boosts, the colours, the stamina Dark
  Overstrike costs, Daybreak's punch that sends a shot back, and Baby Blue Smash as the leap that finishes Slash Shadow (page
  "Wolfgang vs. Schwarz Vulf"). Ours are the numbers and times, which job teaches which, the second after Black in which a punch
  counts as perfect, Flame Crimson's fire, and Dark Overstrike's shock and the weakness after it. The game can't hear a player call
  out, so sneaking twice stands for it. As in the series, Monks can't use weapons. The series also bars them from equipment; ours
  may still wear armour, because so many quests give it. Left for later: the tandem and alchemic fists.
- **The forgemaster** (`slf:npc/place/forgemaster`) is Secondil's blacksmith, after the anime's episode 2: grey hair combed back, a
  beard along the jaw, cream shirt, blue-grey apron, a big stone-grey hammer. He has no name in the series, so he has none here. He
  serves everyone from the start. One window, four tabs: weapons, and staffs and shields, for Mahni; the forge, where things cost marsh
  ore as well; and the weapons of the marsh, from fossils and mud. Together that is the whole stock of the anime. He makes Marsh Daggers two at a time, as for Sunraku. "Raising" goes to
  Version 3, as with Sunraku's daggers. The Fossil Nail Dagger, Tail Sword and Spine Spear are
  in the anime's stock too, but only by name: their look (cream bone, Marshcoffin crystal in the seams) is ours, and so is making them
  from ore. What they share is the Fossil Rod's one known trait: hard hits, short life. The three mud weapons have only
  Japanese names there; Mire Straight Sword, Bog Spear and Mudclod Stone Hammer are our translations. Their look, their material (Stone
  from the veins, Mud Frog Skin) and what they share, mud that slows what they hit, are ours. So is the look of the Stone Staff,
  Stone Shield and Iron Spear. Ascending Marsh Daggers into Ducusram is Bilac's work.
- **Where weapons come from** follows the series where it says so. Bilac's smithy opens after the quest: Blue Predator, Dis Pater and the Lacedaemon
  pieces from sea monsters, Ducusram from Version 3 Marsh Daggers, the Giant-Killing Skewer only from monsters bigger than a player. Mercenaries begin
  with the Mercenary Twinblades (so those are Common) in place of an Iron Sword and Wood Shield. Ours: every recipe's numbers; that Bilac makes the Vorpal Sledge, the Super Cat-Teaser and
  Zanbaralia (the last from Lycagon's Fang); Rust Sabers from goblins. The Flamehair Fin (Arctus Regalecus) and the Mirror Bone (Atlanticus Lepnorca) are the series'
  own; Ctarnidd drops them, because it summons both monsters in its fight, until they exist themselves.
- **Still only by command** (13 weapons). In the series they need: Togetsu a Quad Beetle Shell and Vorpal Choppers, forged by Vysache; Whalelore Togetsu, a Golden
  Scorpion's stinger (the Gleaming Crystal Stinger, which now exists) and a scale of Atlanticus Lepnorca; the Empire Bee Twin an Empire Bee Queen; and Bilac reforges General Dullahan's
  Decapitator into the Flame General's; Gilta Brille Crystal Scorpions. The Crescent Blade waits for a shop in another town. Open: Wethermon's Blade, Antinomy and
  Caledfwlch.
- **The Slaughter Bringer becomes a sword**, the black one-handed magic sword of the series; what we have now is a polearm. Decided, not built: new work on
  weapons and gear waits for the owner's reference library.
- **The Diremarsh's look**: mud, pools and curved horns of rock as in the anime; mist, dead trees, reeds and purple algae from V9.
  Its sky is pale grey by day, in a biome of its own (`slf:diremarsh`). Sunset stays orange: the game has no setting for that in a biome.
  Whatever asks "is this the marsh?" asks for the tag `#slf:area/diremarsh`, never for a biome by name.
- **The Ground Sheep** is the ram of the marsh's high ground. The series never names it; the wiki's picture file calls it "Ground Sheep", so that is
  its name here. Known from the series: how it looks, common by day, very fast, shrill, and that Sunraku strikes the moment it stops to turn.
  Ours: the levels (14–20), the numbers, the wind-up that shows a charge is coming, and that its wool is armour it loses when it stops. The biome
  spawns them as hoglins, by day too, and `spawn_costs` keeps them about 5 to a player's surroundings. It drops wool,
  meat and money; whether its horns should become a material is open. Bandit Vultures, also listed for the marsh, have no picture yet.
- **The Quad Beetle** lives in the Prismatic Forest Grotto. Known from the series: over 5 metres long, navy with yellow eyes, four horns; it flies straight ahead
  spinning like a drill, through monsters and terrain; its shell takes many blows to crack, and then it is open; it drops horn, mandible, shell and elytron.
  Ours: the levels (26–32), the numbers, that a wall cracks the shell, that it never breaks blocks (players' buildings), and the soft back under the wing cases, which
  no picture shows. It is a hoglin inside. A biome that should have it, or Empire Bees, spawns hoglins (`mob/grotto`): `slf:grotto` needs them in its `spawners` (with `spawn_costs`, as `slf:diremarsh`
  has them). Togetsu needs its shell; that recipe waits for the reference library.
- **Empire Bees** live in the same Grotto. Known from the series: Workers collect, Hunters attack; weak alone, dangerous as a swarm; a Queen, much bigger, with orange
  stripes, red eyes and leafy feelers, makes them attack together, and when she dies they scatter; the stinger has no venom; the drops Pollen Hair, Stinger and Mandible.
  Ours: levels and numbers, the pollen balls on a Worker's legs (to tell it from a Hunter), that the Queen calls Hunters three times, and the Queen Stinger (the series only
  says that parts of a Queen went into the Empire Bee Twin; its recipe waits for the reference library). The web novel's other bees (General, Chancellor, Knights, Guards,
  Princess) are not made: no pictures. Inside each is a real bee, so it flies and stings by itself; `mob/empire_bee` keeps it angry, alive and out of beehives.
  `mob/grotto` decides what comes in a cave monster's place. One swarm at a time (none where four bees are within 48 blocks): measured in the built
  cavern, two swarms at once killed a beginner in iron armour in 4 to 5 seconds.
- **General Dullahan** is the rare monster of the Canyon of the Ancient Souls, between Fourfolkshire and Eighthold. Known from the series: headless knight, headless
  horse, both in armour; a canyon full of undead in violet mist, where holy water helps; it drops its great sword, the Decapitator, which does more to a neck. Ours: the
  level (42–48), the numbers, and that its charge cuts at neck height, so that ducking saves you. Until the map has the canyon it lives in the badlands
  (`tags/worldgen/biome/canyon_mobs`); a biome called `slf:canyon` gets it by itself. The canyon's monsters are now complete.
- **Crystal Scorpions** live on the Crystal Nest Cliff. Known from the series: giants of pure white crystal without eyes, well over level 100; hidden among the crystals, they
  attack from ambush, in swarms, with charges, claws and sting; they drop Carapace, Pincer, Leg and Claw, and more rarely the Stinger. Ours: the numbers, how they look hidden, and that
  the sting gets stuck in the ground. Until the map has the cliff they live on the ice spikes (`tags/worldgen/biome/crystal_mobs`); a biome called `slf:crystal_nest_cliff` gets them by
  itself. Gilta Brille, which is made from these pieces, waits for the owner's reference library.
- **Goblin camps** (`mob/camp`) and the **Goblin Chief** are ours; the series has goblins, but no chief. They give the Rampant Forest a fight to choose besides the snake.
  The map marks the places (`LAIRS` in `tools/world/wilds.py`).
- **Pace of levels.** EXP counts once: the owner turned down a multiplier and wants the early game itself balanced. So the curve was fitted to what the road pays (level 10 at the snake, 18 at the
  Mud Digger, 20 in Thirdrema), instead of the 12,850 EXP it once took to level 10. A level can be felt in monsters (Goblin: 10 + 4 health a level), and they are stronger the farther they are from
  a town (`mob/by_distance`). Measured with a test player who stands still and never dodges: he beats single monsters of about his level with some health left, and gets the snake (level 10) and the
  Mud Digger (level 18) below half before he falls. Whoever moves out of the rings should win. Bosses grow with the number of players near them. `tests/test_balance.py` keeps the numbers together.
- **Stamina instead of hunger** (the owner's idea): nobody gets hungry, stamina is for sprinting and dashing and comes back, food is a boost. Underneath, the food level is held at a value where the
  game neither heals nor starves. STR and VIT no longer use potion effects, so every point counts.
- **No antidotes before Secondil** (the owner's decision). Lysa has the first ones; until then the snake's poison has to be avoided, or slept off at an inn. So the farmer's Fresh Milk Bundle is a
  meal and doesn't take effects away, and nobody in Firstia offers a cure.
- **Inns** are for quick recovery in any town (the owner's wish).
- **Marks and compass:** gold main story, blue side quests, purple unique quests, grey not done yet. A mark is a particle that only one player gets, so everybody on a server sees their own. The compass is
  that player's own boss bar.
- **The white room:** newcomers choose origin and class in an all-white place before they see the world (the owner's wish).
- **One-edged blades** bend away from their sharp side: the tip lies towards the back. In a spec +x is sharp, so the tip belongs at a smaller x. The anime's own drawing wins where there is one.
- **Only our own monsters** (the owner's decision): zombies, skeletons, creepers and the rest of the game's monsters aren't from Shangri-La Frontier. In the alpha world they turn into ours or go
  (`slf:admin/own_monsters`, `mob/own/seen`). The number is per stretch of land and not per server, and dense on purpose: the forest is huge. A monster's attack is what its level says; what it
  holds is invisible and adds nothing.
- **The Almiraj** is a common monster of the Rampant Forest: web novel chapters 5 to 7 name it ("a rabbit that has grown a horn") and its meat, nothing else, and the series
  never drew it. Its look follows the legend it is named for (al-mi'raj, in a manuscript from 1565); the charge and the stuck horn are ours.
- **Wyvern Zombies** are the common undead of the same canyon. Known from the series: small undead dragons; that is all, no attacks and no drops are named. Ours: the
  numbers, the pounce with the curse, and that they fall to a heap of bones and stand up once more unless the heap is smashed or struck with holy power.
- **The Humming Lich** is the area boss of the same canyon and the source of its miasma. Known from the series: a sorceress with a grudge, now a singing skeleton; blows
  that are not holy don't hurt it; its miasma hurts and curses (a part of your health and stats is gone); it splits into seven bodies with swords, spears, bows and axes that
  share one health and can be picked off one by one; low strength for its place; it drops Grudge Bone Shards, for magic that works with curses. Ours: the numbers; a fifth of
  the damage instead of none, so that nobody is stuck; who counts as holy (`holy/blow`, and the same list in the enchantment `miasma_body`); that Lysa sells Holy Water
  until there is a church; its scythe and hammer; the staff of bones comes from the manga's Strategy Forum. Not made: the miasma over the whole canyon (the map's fog), and
  one head that breathes fire (web novel only). `holy/curse` and `holy/ward` are there for every other undead that should curse.
- **The Golden Scorpion** is the rare one among them. Known from the series: a night hunter of its own kind, bigger, faster and smarter, with a weaker shell; it sprays an erosive
  poison, focused or wide; it heals in the moonlight on a high place, standing still, until it is attacked; Sunraku cuts off its stinger; its five drops. Ours: the numbers, the 60
  damage for the stinger, that the poison wears down armour, and that it heals wherever it sees the sky. Not made: that Crystal Scorpions fight it, and that its claws break off too.
  It took over the old placeholder of the Gleaming Crystal Stinger. It lives where they do (`crystal_mobs`), at night.
- **The Solo Killer's Trophy** is won once per player. "Alone" means nobody else hit the Mud Digger and it hit nobody else;
  bystanders don't count. The title stands before the player's name.

- **Combat skills and a weapon in each hand:** skills from the series are moves with a cost and a recharge time of their own; four slots, used with click combos as in Wynncraft (R-L-R, R-R-R, R-L-L, R-R-L; with sneak held when the off hand is busy); the off hand strikes with a right click.
  They don't hurt other players. Two-handed great swords stay out of the off hand; Monks stay bare-handed. VIT is armour now, and the shield belongs to Phalanx and Guardian Heart.

## Still open

- **Map:** names and contents of the outer lands (fog until then); the exact shape of forest, marsh,
  rivers and mountains in the first region (now a proposal after the anime's maps).
- A minimap: the game can't draw a live one without mods. Possible are a drawn map page with an arrow for the player, or a real map in the hand.
- How clenching behaves; the five generic skill books; automatic skills for the newer jobs; whether the Splitblade mask
  can be worn.

## In V9, but not built yet

- The blacksmith's apprentice, sometimes at the outdoor stalls. Magic resistance on gear from Silver Ore.
- The towns: they are being built on the map branch.

## Being worked on

| Work | Branch |
|---|---|
| Shop windows, Garren's shop, the Solo Killer's Trophy, the ore veins, the pickaxes, the status window and the marsh's sky (built, in `Dev`) | `claude/dreamy-babbage-3s5lpa` |
| World map: plan of the continent, Firstia, the Rampant Forest, the bridge, Secondil, the Diremarsh Waste and Thirdrema (built) | `claude/map-building` |

## Working together

- Work on your own branch. Pull requests into `Dev` are opened and merged only when the owner says so.
- Edit the generators and their data, never the generated files. Run the tests before pushing.
- Check visible changes in the real game (`tests/live/client`).
- Reference pictures, large world files and anything personal stay out of this public repo.
