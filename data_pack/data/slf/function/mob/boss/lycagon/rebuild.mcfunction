# Lycagon from before this look: throw the old body away, if there is one, and give it the new one.
execute as @e[tag=slf.boss_lycagon,limit=1] at @s run function slf:mob/boss/lycagon/dress
execute as @e[tag=slf.boss_lycagon,limit=1] at @s run function slf:mob/boss/lycagon/body
