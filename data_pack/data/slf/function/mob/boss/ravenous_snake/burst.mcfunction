# As the tail's main bone when it opens: a pool of poison where the ring is. The poison lasts 30 seconds, so it is still on you after the fight.
execute at @e[tag=slf.fx_snake_warn,limit=1] run function slf:mob/boss/ravenous_snake/pool
kill @e[tag=slf.fx_snake_warn]
