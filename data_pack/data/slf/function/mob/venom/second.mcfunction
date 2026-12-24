# Every second (mob/tick), as an undead with Serpent Venom left (mob/venom/bite), at it: 1 damage, and like poison it
# stops at 1 health.
scoreboard players remove @s slf.venom 1
execute store result score #hp slf.tmp run data get entity @s Health
execute if score #hp slf.tmp matches 2.. run damage @s 1 minecraft:magic
particle minecraft:entity_effect{color:[0.59,0.24,0.71,1.0]} ~ ~1 ~ 0.3 0.4 0.3 1 4
