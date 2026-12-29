# Every tick while something is about to strike (skills/tick): a marker under a warning ring. slf.frame counts the ticks.
scoreboard players add @e[tag=slf.strike] slf.frame 1
execute as @e[tag=slf.strike,tag=slf.bolt] if score @s slf.frame matches 16.. at @s run function slf:mob/boss/wethermon/bolt
execute as @e[tag=slf.strike,tag=slf.grudge] if score @s slf.frame matches 18.. at @s run function slf:mob/boss/humming_lich/grudge
execute as @e[tag=slf.strike,tag=slf.claws] if score @s slf.frame matches 20.. at @s run function slf:mob/boss/lycagon/claws
