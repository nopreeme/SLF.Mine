# Fellow Survivor (design doc V9, 6.5): Garren recognises a Wanderer who made it through the bridge, and opens his questline
# without the beef delivery.
function slf:dialog/say/fellow_survivor_1
function slf:dialog/say/fellow_survivor_2
function slf:dialog/say/fellow_survivor_3
function slf:dialog/say/fellow_survivor_4
scoreboard players set @s slf.q.delivery 2
tag @s add slf.fellow_survivor
tag @s add slf.garren_customer
scoreboard players add @s slf.exp 150
scoreboard players add @s slf.mahni 75
function slf:give/garrens_full_meal
function slf:dialog/done/fellow_survivor
playsound minecraft:entity.player.levelup player @s ~ ~ ~ 0.6 1.4
