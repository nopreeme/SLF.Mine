# As the marker of a camp whose goblins are out, at it.
# With everyone gone they go back into their huts, and are whole again the next time.
execute unless entity @a[distance=..64,gamemode=!creative,gamemode=!spectator] run function slf:mob/camp/leave
execute unless entity @a[distance=..64,gamemode=!creative,gamemode=!spectator] run return run scoreboard players set @s slf.camp 0
# one that ran too far after somebody comes back
execute as @e[type=minecraft:zombie,tag=slf.camp_mob,distance=36..80] run tp @s ~ ~ ~2
# beaten: judged only while a player is near enough for all of them to be loaded
execute unless entity @a[distance=..40,gamemode=!creative,gamemode=!spectator] run return 0
execute if entity @e[type=minecraft:zombie,tag=slf.camp_mob,distance=..80,limit=1] run return 0
function slf:mob/camp/beaten
