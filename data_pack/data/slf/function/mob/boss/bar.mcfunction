# Macro, runs as a boss at the boss. Argument: id (the bar is slf:<id>, created in setup).
# First the intro card (slf:ui/boss_intro/<id>, generated from tools/ui_config.json "bosses"); the bar waits while it shows.
$execute unless entity @s[tag=slf.intro_shown] run function slf:ui/boss_intro/$(id)
execute if score @s slf.intro matches 1.. run return run scoreboard players remove @s slf.intro 1
$bossbar set slf:$(id) players @a[distance=..64]
$execute store result bossbar slf:$(id) max run attribute @s minecraft:max_health get
$execute store result bossbar slf:$(id) value run data get entity @s Health
$bossbar set slf:$(id) visible true
# Unique Monster Encounter (UME): 20 stat points the first time a player meets this Colossus
$execute as @a[distance=..64,tag=!slf.ume_$(id)] run function slf:stats/ume
$tag @a[distance=..64] add slf.ume_$(id)
