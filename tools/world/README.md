# The world map

`python tools/gen_world.py` makes the land of SLF.Mine from [`world_map.json`](../world_map.json) (the owner's map of the
continent) and [`plan.json`](plan.json) (the land of the first region). It needs Python with numpy and Pillow.

| Command | What you get |
|---|---|
| `continent [out.png]` | The whole continent after the owner's map, with walking times |
| `whole [folder] [WorldPainter]` | The whole continent as land at the size the owner chose, about 6000 x 4000 blocks (`whole.py`; 2.62 blocks to a unit of the map): the real first region, a proposal for the rest, the outer lands blank. With the folder of WorldPainter 2.27 (Java 21) it also makes `SLF_continent.png` (the land from above, without lines or names) and `SLF_continent.world`, with chunk lines and names as annotations |
| `plan [out.png] [scale]` | The first region, Firstia to Thirdrema, drawn from the land itself |
| `map [out.png] [area]` | A piece as it is built, seen from above, in seconds |
| `world [out.zip] [area]` | A piece as a world for a server or singleplayer, with both packs inside. Needs the server of [tests/live](../../tests/live/README.md) (`SLF_JAVA`, `SLF_MC_SERVER_DIR`) |
| `repack old.zip new.zip` | A finished world with the packs as they are now, in a minute. Only when the land and what stands on it have not changed |
| `heightmap [folder]` | Heights (16 bit) and biomes as pictures, to import into WorldPainter |

**Keep the WorldPainter file current:** whenever the land changes (`plan.json`, `land.py`, `whole.py`), run `whole` with WorldPainter again and give the owner
the new `SLF_continent.world` and `SLF_continent.png` together with the world. Both are too large for the repo. First put `traced.png` (the north-west, traced by hand; the owner has it) into the folder:
without it that corner is only the plain proposal, and `whole` says so.

An area is `x0,z0,x1,z1` in blocks, on whole chunks (default: `-3024,-512,704,1040`, from the
coast by Firstia through the Rampant Forest over Secondil and the Diremarsh to Thirdrema). World files, pictures and reference art do not go into the repo.

**Towns, roads and coast follow the owner's map** (a test holds the towns to it), with one exception: east of Firstia the coast lies about 200 blocks further out. The anime's own map (north up, with a compass) has
open ground there, a river with a lake and a wooded island, a long pale hill and more woods, so there is room for them; where the sea begins is our guess. That map is turned by 21 degrees to the left, like the forest
west of the town, half again as large as the forest's and pushed out for the town's size. Laid over ours, 98 % of it is the same kind of land within 8 blocks. The shapes of forest, marsh, rivers and mountains are a proposal
after the maps shown in the anime: change a number in `plan.json` and run it again.

## On a server

1. Unzip the world and put the folder `SLF.Mine World` where the server's world is (or name it in `level-name` in `server.properties`). Both data packs are inside.
2. Players get the look from the resource packs: the world's `resourcepacks/resources.zip` holds both in one. A server does not send that file by itself: put it
   somewhere players can download it and name the address in `resource-pack=` in `server.properties`.
3. Keep `view-distance` and `simulation-distance` at 8 or more (10 is the default): the pack knows a town by a mark in its middle, which has to be loaded at the edge too.
4. Newcomers start at the inn's side of Firstia's square, in the server's `gamemode` (keep `survival`).
   In singleplayer the world opens in survival too, with commands allowed: in creative the Ravenous Snake, the goblin camps and the Mud Digger stay away.

Set in the world: natural mobs, day and weather on (the pack's monsters come from natural mobs), items kept on death, creepers break nothing. Change them with `/gamerule`.
Inside the walls of Firstia, Secondil and Thirdrema no monsters appear: `build.py` (`safe`) puts a faint, invisible light wherever one could stand. They can still walk in through an open gate.

## Changing it

- **Bigger or smaller land:** `scale` in `plan.json` (blocks to a map unit; 2.62 is decided, see DESIGN.md; the land between the towns is laid out for it). Towns keep their size.
- **Moving things:** `places`, `roads`, `forests`, `mountains`, `hills` (wooded, never on a road), `marsh`, `lakes`, `rivers` are lists of corners in map units: x east, z south, Firstia at 0,0.
- **Firstia:** `firstia.py` lists every house, stall, field, street and person by position. `python -m unittest tests/test_world.py` says when two of them
  stand in each other, or when the wall has a hole.
- **The anime's street:** Boards Lane, west of the chapel. Stand on the flat stone at 2 72 -44, look west (`/tp @s 2.5 72.5 -43.5 90 -1`), field of view 40.
  `lane` in `firstia.py` places what stands along it, by distance from the stone. Its houses and all the others in town are dressed by `weathered.py`; the smooth roofs are one
  model a house, made by `../gen_town.py` from the list of houses: **run it after changing a house's size.**
- **Firstia's yards:** `yards` fills the room between the houses with gardens, fields, wood yards and trees (`weathered.yard`, `flank`) and `paths` treads a way to each door, so a new house in `HOUSES` needs nothing more. Boards Lane and the training yard are left out.
- **Windows:** `glass.window(f, x, y, z, out)` sets a tinted pane two blocks high into a wall; use it where a room lies behind, and the painted ones (`weathered.pair`) in dormers and gables.
- **The slanting rocks** of the Rampant Forest: `ROCKS` in `rocks.py` (low end, bow, height, half width). The cave in `rock_3` looks out at `rock_1`, as in the anime's first episode. Marked with `slf:spot/set` for whatever is to wait there: `rock_1` to `rock_4` (level ground near the point), `rock_cave`, and the goblins' `lair_1` to `lair_3`.
- **Firstia's wall:** `WALLS` in `firstia.py`: `simple` (a tall wooden palisade, gates of huge logs with the EXIT board, as in the anime) or `castle` (high, with towers and gatehouses; `walls.py`).
- **The Diremarsh:** `marsh.py`, and in `land.py` the mud, pools and banks (`F["bank"]` above 0 is rock). `horns()` lists every horn of rock, `veins()` every ore vein
  (its kind and block); the veins themselves are the pack's (`slf:ore/place/<kind>`), and a pack without them gets a map without. `ARENA` (its outline: `canyon`), `DIG`, `CAMP` and `POOLS` are
  the places; the first three are marked for the quests with `slf:spot/set`.
- **Secondil:** `secondil.py`. Everything is counted from the town's middle and turned for its four sides: `EDGES` (terraces), `RINGS` (streets), `KNOWN` (the inn, bar,
  shops), `ROWS` (the other houses fill up by themselves), `STALLS`, `FOLK`. Its castle is closed for now.
  The main street runs straight up to the white inn (`INN`; the stairs go round it), with the market square (`SQUARE`, `TOWER`) beside it and a back alley that ends at a blank wall with the magic door to Rabituza
  (`main_street`). What stands in the shops and in the inn: `shops.py` (`ROOMS`, `inn`, `tower`).
  Its fronts are the `t_s_` looks of `townhouse.py` (`GROUND`: ground floors that differ, `SHOPS`: the boards and signs of light); the models come from `tools/gen_town.py`.
- **Thirdrema:** `thirdrema.py`, after the street map in the anime: `thirdrema.json` has its walls, towers, blocks of houses and lawns, in blocks from the great gate (the map's up is north: the novel calls the gate to
  the Grotto the north-west one, and the castle then lies where the wide view shows it). The map breaks off 86 blocks south of the gate and 340 west of it; what lies beyond is ours. Positions are (`u`, `v`), blocks west and south
  of the gate. `tables` turns the plan into one value per block (`deep`: how far inside the wall, `tier`, `y`: the ground), `Packer` fills the blocks with houses wall to wall along the streets, with back alleys where a block is deep;
  `Plot` lets a house be drawn without touching its neighbours. `MAIN_STREET` (the first houses, in the anime's order), `KNOWN` (inn, shops: about where), `GATES` (the exits to the Iron Ruin, the Grotto and the Crater Lake; only the
  Grotto's is open), `CLEAR` (where no house may stand), `PASS` (the level for the Upper Tier; the same number stands in `slf:town/upper/watch`, which also knows how far that tier reaches). A test compares the side of each exit with the
  owner's map (`../world_map.json`). The round columns and the arch of the gate are models (`columns`, `gate_ring`). The castle (`castle.py`) stands on its hill in the south-west (`HILL`) and is closed for now.
  `python -m unittest tests.test_world.Thirdrema` walks to every door and looks for ways over the walls.
- **Prismatic Forest Grotto:** `grotto.py`, the whole way from Thirdrema's north-west gate (`GATE`; the tunnel begins at `MOUTH` and turns east at `TURN`) to a shut gate before Fourfolkshire. It follows the road of the owner's map at its true length (`grotto.at` turns
  the map's points into blocks). `HALLS` and `AISLES` are the plan: change a line there and trunks, mushrooms, clefts and flowers follow. `shape` lays a highland over it, `carve` cuts
  and dresses it square by square, `small` hangs mushrooms and flowers (item displays). Two biomes lie under the ground only (`slf:grotto`, `slf:hidden_garden`; `under` in `build.py`). The land there is `NORTH` in `build.py`.
  The Hidden Garden: `GARDEN`, `FIELD` (its ground), `crags`, `night` (tree, sky, moon). Its sky is painted (`night_sky` in `../gen_town.py`), its flower is the look of the torchflower, which never grows by itself.
  `passage` leads there from `DOOR`, the glowing wall in hall "f" that `slf:town/moon_door` opens. `python -m unittest tests.test_world.Grotto` walks all of it.
- **Rabituza:** `rabituza.py`, a round town in a piece of its own (`AREA`), far out in the southern sea: it is not on the owner's map, and only the magic doors lead there. Everything is counted from the town's middle:
  `LANES` (the streets; the houses along them fill up by themselves, `plan`), `TOWERS` (the rabbit towers), `TREE` and `WALL` (the giant tree on its rise, the ring wall), `ARENA` (the Vorpal Colosseum: built, no fights
  yet), `INN`, `DOOR_IN` (where one arrives), `FIXED` (who stands where). The palace is read from `../gen_palace.py`, block by block. Barrel roofs, round windows, towers and the magic door are models: `../rabituza_models.py`.
  `python -m unittest tests.test_world.Rabituza` walks to every house, up the palace and into the stands.
- **Between the towns:** `wilds.py`: the rope bridge, the snake's ground, signposts, camps, goblin huts, the spring.
- **How a house looks:** `houses.py`, for Thirdrema's fronts `townhouse.py` (`STYLES`: wall, posts, beams, windows); doors, lamps, signs, awnings and flower crates: `../gen_town.py`; trees and rocks: `trees.py`; ground, water, heights: `land.py`.

## How it works

`land.py` turns the plan into heights and biomes, for any piece, always the same. `build.py` lays the ground, then the town, then woods and grass, in
memory. `anvil.py` writes that as region files. `pack.py` lets the real server load every chunk once (light, fences joining up), places the townsfolk
and the marks (`slf:area/set/firstia`, `slf:area/set/secondil`, `slf:area/set/thirdrema`, `slf:area/set/rabituza`, `slf:area/set/vorpal_colosseum`, `slf:town/upper/set`, `slf:town/moon_door/set`, `slf:town/magic_door/set`, `slf:wanderer/set_firstia_inn`, `slf:wanderer/set_forest`), and zips the world.

- Heights: water at y 62, Firstia's ground at 71. Around a piece built alone lies flat grass at y 70.
- Biomes are vanilla ones (`forest`, `dark_forest`...), because the pack's monsters and bosses look for those; the marsh has the pack's own `slf:diremarsh`.
- To look at it in the real client: `SLF_KEEP_WORLD=<folder>` with `world` keeps the world as a folder; then `SLF_WORLD=<folder> python tests/live/client/game.py start`.
- A big piece is built in tiles, several at once (`World` in `build.py`). Tiles overlap by 48 blocks and are cut to size, so there is no seam. A town has to lie
  wholly in one tile (`CUTS`), and in at most 256 chunks (`BOX`), which is what the game loads at once.
- A piece holds y 48 to 271 (`Canvas` in `canvas.py`).
- Forest, mountains, lake, river and islets (`plan.json`) are traced from the maps shown in the anime, turned to fit the owner's towns and pushed aside where these stand at full size. Round Thirdrema they follow its map of the Deathcrater Lake,
  laid on the owner's map by one turn (85 degrees) and one scale: with Thirdrema on Thirdrema, the Grotto and the Iron Ruin then lie on their roads and the volcano south of the road to Fivelle. All its maps show one and the same land,
  so whatever a new shot shows is laid over ours first and measured before anything is drawn.
- The gorge runs from the lake to the sea, a bare crest (`spine`) along the great range from the lake's gorge to the north coast, and rocks (`bars`) lie across the gorge below the lake: the bridge is the only way over land to Secondil. A ladder south of the bridge leads whoever falls back up on
  the forest's side. The Ravenous Snake waits on a round of bare dirt before the bridge, as in the series
  (`SNAKE` in `wilds.py` is how wide it is) and lets nobody across who has not beaten it: `slf:mob/boss/ravenous_snake/lair/set` and `set_gate` mark both.
- `places.py` is what the pack is told about a finished world, in a build and in `repack` alike: the inns where one rests (`slf:town/inn/set`), and the white room for newcomers,
  21 x 21 and 9 high, deep under Firstia's well. The room's spot is `spot.start` in the storage `slf:world`, one stands at 0.5 -40 0.5.
- Secondil's town wall follows the anime's pictures of its gate: 16 blocks high against gate towers of 23, with a buttress between two towers, slits, two thin mouldings and a plastered foot
  (`outline` in `secondil.py` says where everything stands). Its blocks are dead coral blocks and one kind of cut copper with looks of their own (`TOWN_WALL` in `tools/gen_town.py`).
  One climbs it by the stairs in a gate tower.
- Lanterns stand along the forest road (`LAMPS` in `wilds.py`: how far apart).
- Not done yet: everything beyond Thirdrema.
