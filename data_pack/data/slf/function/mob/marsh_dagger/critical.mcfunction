# A critical hit with a Marsh Dagger: its ten seconds start (over).
scoreboard players operation @s slf.marsh_t = #now slf.tmp
scoreboard players add @s slf.marsh_t 200
particle minecraft:glow ~ ~1 ~ 0.4 0.4 0.4 0 6
