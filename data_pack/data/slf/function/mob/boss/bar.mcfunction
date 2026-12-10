# Macro, runs as a boss at the boss. Argument: id (the bar is slf:<id>, created in setup).
# Unique Monster Encounter (UME): 20 stat points the first time a player meets a Colossus. Colossi only (slf.boss: the
# area bosses use this bar too), and before the intro card, so a player who wins inside the card still gets them.
$execute if entity @s[tag=slf.boss] as @a[distance=..64,tag=!slf.ume_$(id)] run function slf:stats/ume
$execute if entity @s[tag=slf.boss] run tag @a[distance=..64] add slf.ume_$(id)
# Then the intro card (slf:ui/boss_intro/<id>, generated from tools/ui_config.json "bosses"); the bar waits while it shows.
$execute unless entity @s[tag=slf.intro_shown] run function slf:ui/boss_intro/$(id)
execute if score @s slf.intro matches 1.. run return run scoreboard players remove @s slf.intro 1
$bossbar set slf:$(id) players @a[distance=..64]
$execute store result bossbar slf:$(id) max run attribute @s minecraft:max_health get
$execute store result bossbar slf:$(id) value run data get entity @s Health
$bossbar set slf:$(id) visible true
