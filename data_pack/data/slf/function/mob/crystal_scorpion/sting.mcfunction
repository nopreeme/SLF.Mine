# As a Crystal Scorpion, where its sting comes down: attack + 12 to whoever is still in the ring.
function slf:fx/scorpion_sting
playsound minecraft:item.trident.hit_ground hostile @a ~ ~ ~ 3 0.5
playsound minecraft:block.amethyst_cluster.break hostile @a ~ ~ ~ 3 0.6
particle minecraft:block{block_state:"minecraft:ice"} ~ ~0.3 ~ 0.6 0.3 0.6 0.2 40
execute store result score #hit slf.scorp run attribute @s minecraft:attack_damage base get
scoreboard players add #hit slf.scorp 12
execute store result storage slf:mob crystal.damage int 1 run scoreboard players get #hit slf.scorp
data modify storage slf:mob crystal.by set value "slf.cs_stab"
execute as @a[distance=..1.8,gamemode=!creative,gamemode=!spectator] run function slf:mob/crystal_scorpion/hurt with storage slf:mob crystal
