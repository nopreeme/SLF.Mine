# Runs as the player at the site: a marker (for the coordinates) and the three finds, which never despawn.
summon minecraft:marker ~ ~ ~ {Tags:["slf.miner_site","slf.scene_new"]}
function slf:quest/miner/journal_item
execute positioned ~1.5 ~ ~ run loot spawn ~ ~0.2 ~ loot slf:quest/miners_bag
execute positioned ~1.5 ~ ~ run function slf:quest/miner/keep
execute positioned ~-1.5 ~ ~ run loot spawn ~ ~0.2 ~ loot slf:quest/broken_pickaxe
execute positioned ~-1.5 ~ ~ run function slf:quest/miner/keep
scoreboard players operation @e[tag=slf.scene_new] slf.pid = #me slf.pid
tag @e[tag=slf.scene_new] remove slf.scene_new
