# Reward of advancement slf:mob/colossus/wethermon: this player killed Wethermon the Tombguard.
# The drops from the series. Everyone in the fight (within 64 blocks) gets the Tome of Truth: The Tombguard and the
# Inventoria Key; the Seiten Skillbook, the Ether Reactor and the Brooch go one each to different participants.
# Once per player: someone who has already beaten Wethermon gets nothing more from a second win.
advancement revoke @s only slf:mob/colossus/wethermon
tag @a[distance=..64,tag=!slf.spoils_wethermon] add slf.spoils
execute as @a[tag=slf.spoils] run function slf:give/tome_of_truth_tombguard
execute as @a[tag=slf.spoils] run function slf:give/inventoria_key
tellraw @a[tag=slf.spoils] ["",{"text":"Wethermon's spoils: ","color":"gold","bold":true},{"text":"Tome of Truth: The Tombguard, Inventoria Key","color":"yellow"}]
function slf:mob/boss/spoils/pick
execute as @a[tag=slf.spoils_pick] run function slf:give/seiten_skillbook
tellraw @a[tag=slf.spoils_pick] ["",{"text":"You receive ","color":"gold"},{"text":"the Seiten Skillbook","color":"blue"}]
function slf:mob/boss/spoils/pick
execute as @a[tag=slf.spoils_pick] run function slf:give/ether_reactor
tellraw @a[tag=slf.spoils_pick] ["",{"text":"You receive ","color":"gold"},{"text":"the Non-Standard Ether Reactor (Damaged)","color":"aqua"}]
function slf:mob/boss/spoils/pick
execute as @a[tag=slf.spoils_pick] run function slf:give/brooch_of_faraway_prayer
tellraw @a[tag=slf.spoils_pick] ["",{"text":"You receive ","color":"gold"},{"text":"the Brooch of Faraway Prayer","color":"aqua"}]
tag @a[tag=slf.spoils] add slf.spoils_wethermon
function slf:mob/boss/spoils/done
