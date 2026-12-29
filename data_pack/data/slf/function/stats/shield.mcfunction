# VIT, as each player once a second: the shield. It comes back 6 seconds after the last hit, not in the middle of a fight.
#   slf.shield: the tier it has (0 none); slf.calm: seconds since the last hit; slf.dmg_in / slf.dmg_abs: damage taken and damage the shield took (statistics)
scoreboard players set #v slf.tmp 0
execute if score @s slf.stat.vit matches 5.. run scoreboard players set #v slf.tmp 1
execute if score @s slf.stat.vit matches 10.. run scoreboard players set #v slf.tmp 2
execute if score @s slf.stat.vit matches 20.. run scoreboard players set #v slf.tmp 3
execute if score @s slf.stat.vit matches 30.. run scoreboard players set #v slf.tmp 4
scoreboard players add @s slf.calm 1
execute if score @s slf.dmg_in matches 1.. run scoreboard players set @s slf.calm 0
execute if score @s slf.dmg_abs matches 1.. run scoreboard players set @s slf.calm 0
scoreboard players set @s slf.dmg_in 0
scoreboard players set @s slf.dmg_abs 0
execute if score #v slf.tmp matches 0 unless score @s slf.shield matches 1.. run return 0
# another tier (points spent, or a reset), or it was lost with the player's life
execute if score @s slf.shield matches 1.. unless score @s slf.shield = #v slf.tmp run effect clear @s minecraft:absorption
execute unless score @s slf.shield = #v slf.tmp run scoreboard players set @s slf.calm 6
execute if score @s slf.calm matches 6.. if score #v slf.tmp matches 1 run effect give @s minecraft:absorption infinite 0 true
execute if score @s slf.calm matches 6.. if score #v slf.tmp matches 2 run effect give @s minecraft:absorption infinite 1 true
execute if score @s slf.calm matches 6.. if score #v slf.tmp matches 3 run effect give @s minecraft:absorption infinite 2 true
execute if score @s slf.calm matches 6.. if score #v slf.tmp matches 4 run effect give @s minecraft:absorption infinite 3 true
scoreboard players operation @s slf.shield = #v slf.tmp
