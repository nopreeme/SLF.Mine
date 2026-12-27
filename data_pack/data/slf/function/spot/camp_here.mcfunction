# As a player on patrol: succeeds when their camp has appeared and is loaded (quest/reeds/tick counts its waves only then).
scoreboard players operation #me slf.pid = @s slf.pid
scoreboard players set #here slf.tmp 0
execute as @e[type=minecraft:marker,tag=slf.reeds_camp] if score @s slf.pid = #me slf.pid run scoreboard players set #here slf.tmp 1
execute if score #here slf.tmp matches 0 run return fail
return 1
