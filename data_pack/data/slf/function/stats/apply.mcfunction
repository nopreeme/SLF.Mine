# Runs every 20t — translates stat scores into Minecraft effect equivalents
# Effects use short duration (3) so they expire if stats are removed; refreshed each cycle

# Back from death: the game has dropped what the points of HP and STR gave, so it is set again
execute as @e[type=minecraft:player,tag=slf.stats_lost] run function slf:stats/restore

# AGI -> Speed: 5 AGI = Speed I, 10 = Speed II, 20 = Speed III
execute as @a if score @s slf.stat.agi matches 5..9 run effect give @s minecraft:speed 3 0 true
execute as @a if score @s slf.stat.agi matches 10..19 run effect give @s minecraft:speed 3 1 true
execute as @a if score @s slf.stat.agi matches 20.. run effect give @s minecraft:speed 3 2 true

# STM -> 5 more stamina a point (stamina/second). 10+ also gives Haste I
execute as @a if score @s slf.stat.stm matches 10.. run effect give @s minecraft:haste 3 0 true

# VIT -> a shield (absorption) of 4 / 8 / 12 / 16 health at 5 / 10 / 20 / 30, back 6 seconds after the last hit
execute as @a run function slf:stats/shield
execute as @a[gamemode=!creative,gamemode=!spectator] run function slf:stamina/second

# STR -> +0.3 attack damage a point, up to +6 at 20
execute as @a unless score @s slf.str_was = @s slf.stat.str run function slf:stats/apply_str

# DEX -> attack speed: remove stale modifier then re-add at correct tier
execute as @a run attribute @s minecraft:attack_speed modifier remove slf:dex_speed
execute as @a if score @s slf.stat.dex matches 5..9 run attribute @s minecraft:attack_speed modifier add slf:dex_speed 0.4 add_value
execute as @a if score @s slf.stat.dex matches 10..19 run attribute @s minecraft:attack_speed modifier add slf:dex_speed 0.8 add_value
execute as @a if score @s slf.stat.dex matches 20.. run attribute @s minecraft:attack_speed modifier add slf:dex_speed 1.2 add_value

# LUC -> Minecraft luck attribute (affects loot table rolls)
execute as @a run attribute @s minecraft:luck base set 0
execute as @a if score @s slf.stat.lck matches 10..19 run attribute @s minecraft:luck base set 1
execute as @a if score @s slf.stat.lck matches 20..39 run attribute @s minecraft:luck base set 2
execute as @a if score @s slf.stat.lck matches 40..59 run attribute @s minecraft:luck base set 3
execute as @a if score @s slf.stat.lck matches 60.. run attribute @s minecraft:luck base set 4
