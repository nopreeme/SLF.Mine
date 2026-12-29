# As the player in the way of its horn: the Almiraj's attack + 3. That ends the charge.
execute store result score #ram slf.alm run attribute @n[tag=slf.al_dash] minecraft:attack_damage base get
scoreboard players add #ram slf.alm 3
execute store result storage slf:mob ram.damage int 1 run scoreboard players get #ram slf.alm
scoreboard players set @n[tag=slf.al_dash] slf.alm 29
function slf:mob/almiraj/struck_by with storage slf:mob ram
playsound minecraft:entity.goat.ram_impact hostile @a ~ ~ ~ 1.5 1.3
particle minecraft:crit ~ ~1 ~ 0.3 0.4 0.3 0.3 12
