# As a Goblin Chief hit while it draws breath, at it: no cry, and the next one is further off.
playsound minecraft:entity.ravager.stunned hostile @a ~ ~ ~ 1 1.6
particle minecraft:crit ~ ~1.8 ~ 0.3 0.2 0.3 0.2 14
function slf:vfx/just_parry
function slf:mob/goblin_chief/done
scoreboard players set @s slf.cry -300
