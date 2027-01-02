# Alpha 1: Firstia to Thirdrema

Minecraft Java **26.2**. You start in Firstia, and the alpha ends when you walk through the gate of Thirdrema.

## Starting it

**On a server**

1. Unzip the world and put the folder `SLF.Mine World` next to `server.jar`. The data packs are inside.
2. In `server.properties`:

   | Setting | Value | Why |
   |---|---|---|
   | `level-name` | `SLF.Mine World` | |
   | `gamemode` | `survival` | in creative the snake, the camps and the Mud Digger stay away |
   | `difficulty` | `normal` | |
   | `spawn-protection` | `0` | otherwise players can't use anything near Firstia's square |
   | `allow-flight` | `true` | or skills that throw you into the air can get you kicked |
   | `view-distance` | `10` or more | |

3. **The resource pack:** a server doesn't hand out the one inside the world. Take `resourcepacks/resources.zip` out of the world folder, then either give it to
   everybody for their own `resourcepacks` folder, or put it somewhere it can be downloaded and set `resource-pack=` to that address and `require-resource-pack=true`.

**Alone:** put the folder `SLF.Mine World` in your `saves` folder and open it. The resource pack loads by itself.

## The first minutes

- You begin in a white room and pick an **origin** (sneak opens the window again if you closed it). *Average Joe* starts in Firstia: take this one for the alpha. *Wanderer* is the hard mode, and the towns turn you away at first.
- Pick a **class**, then right-click the **Status Crystal** (slot 9) for your status, stat points, quests and map.
- Every level gives 5 stat points. **Spend them**: STR to hit harder, HP to survive.
- **Marks:** ! has a quest, ? is waiting for you. Gold is the main story, blue a side quest, purple a unique one, grey not done yet. The **compass** at the top leads to the quest you are on.
- **Nobody gets hungry.** The gold bar is stamina, for sprinting. **Press sneak while sprinting to dash**: that is how you get out of rings. Food is a boost.
- **Combat skills:** learn one in the Skills window, then click **right, left, right** with a weapon in your hand to use it. Slots 2 to 4 are R-R-R, R-L-L and R-R-L; **Combat** in the status window shows them.
- **Two weapons:** put the second in your off hand (F). Left click and right click in turn. For a skill, hold sneak while you click its combo.
- **Rest in an inn** to heal in a few seconds. Outside a fight health comes back slowly by itself.
- In Firstia some townsfolk walk about the streets; they stop when you right-click them.
- Right-click people to talk. **Sneak** goes on and accepts a quest; **jump** or walk away to leave.

## The road

| | Where | What |
|---|---|---|
| 1 | Firstia | **Town Elder**, at the square: *A Pioneer's Awakening*. Wild Herbs come from cutting grass and ferns. Pays 3 health potions |
| 2 | Firstia's farm, south-west of town (left at the first fork outside the west gate) | **Distressed Farmer**: *The Missing Herd*. Beat three goblins, talk to the daughter, lead the 3 cows back with wheat or a lead |
| 3 | Firstia's west gate | **Guard Captain**: *Clearing the Outskirts*, then *The Brute Threat*. Good for levels before the snake |
| 4 | Rampant Forest | Three **goblin camps** off the road (x -212 z 104, x -150 z 235, and one in the small round wood north of it at x -68 z -322). Beat all five goblins and the chest opens |
| 5 | The bridge | The **Ravenous Snake**. The bridge stays shut until you've beaten it. Get out of the purple ring |
| 6 | Secondil | Bring the farmer's beef to **Garren**, sleep in Marrow's inn (after dark), help Lysa and Halvor |
| 7 | Diremarsh | Garren's quests: gray ore, frog skins, the missing miner, the Redcaps at night |
| 8 | The canyon in the marsh | The **Mud Digger**. Stay out of the mud and leave the red ring before it is full |
| 9 | Thirdrema | Walk through the gate: end of the alpha. Look around as long as you like |

**Your level on the way:** about 5 after the farmer, 8 after the Guard Captain, 10 at the snake, 14 when you leave Secondil, 18 at the Mud Digger, 20 in Thirdrema. That counts the quests, two goblin
camps and a few dozen monsters on the way. If a fight is too hard, do the side quests (blue marks) or a camp first. Monsters are stronger the farther they are from a town.

When you die you keep your levels and your items. Bosses come back 15 seconds later for anyone who still has to beat them.

## What is different in the alpha

- **EXP is at its normal pace** (it counts once). The levels are balanced for that. An admin can still speed a world up with `/function slf:admin/exp_rate {n:2}` or more.
- **Only our monsters.** No zombies, skeletons or creepers. The forest at night is full of goblins. Undo it with `/function slf:admin/own_monsters {on:0}`.

## Known gaps

- Thirdrema's other gates are shut, and the lands behind them don't exist yet.
- The Vorpal Colosseum in Rabituza has no fights yet.
- Skeletons and spiders are gone, so bones, arrows and string don't drop.
- The quests and fights were played through by one automatic player, at the normal pace of EXP, alone, as a swordsman who never dodges (he died to the snake four times); it jumped from place to place, and the way between them was checked separately, block by block. Other classes and groups weren't tested on the whole road, and nobody has judged yet whether it is fun: tell us.
