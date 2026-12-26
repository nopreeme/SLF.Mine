# Ctarnidd from before this look: throw the old body away, if there is one, and give it the new one.
execute as @e[tag=slf.boss_ctarnidd,limit=1] at @s run function slf:mob/boss/ctarnidd/dress
execute as @e[tag=slf.boss_ctarnidd,limit=1] at @s run function slf:mob/boss/ctarnidd/body
