# As an Almiraj with its horn stuck, at it: it pulls.
scoreboard players set #d slf.alm 10
scoreboard players operation #beat slf.alm = @s slf.alm
scoreboard players operation #beat slf.alm %= #d slf.alm
execute if score #beat slf.alm matches 4 run playsound minecraft:block.wood.step hostile @a ~ ~ ~ 1.5 1.4
execute if score #beat slf.alm matches 4 run particle minecraft:block{block_state:"minecraft:oak_log"} ^ ^0.8 ^1.2 0.1 0.1 0.1 0.05 4
execute if score #beat slf.alm matches 4 run particle minecraft:splash ~ ~1.3 ~ 0.3 0.1 0.3 0.1 3
