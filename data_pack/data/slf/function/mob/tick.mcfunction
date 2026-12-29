# Every 20 ticks (skills/tick). Wild rabbits near players get their one chance to become Vorpal Bunnies.
execute as @a at @s as @e[type=minecraft:rabbit,tag=!slf.seen,distance=..64] at @s run function slf:mob/rabbit_seen
# Wild swamp frogs near players are Mud Frogs (mob/frog_seen).
execute as @a at @s as @e[type=minecraft:frog,tag=!slf.seen,distance=..64] at @s run function slf:mob/frog_seen
# (hoglins of the biome slf:grotto are Quad Beetles and Empire Bees)
# Ground Sheep: what the marsh's own biome spawns as hoglins, and some of the wild sheep of the swamps (mob/hoglin_seen, sheep_seen)
execute as @a at @s as @e[type=minecraft:hoglin,tag=!slf.seen,distance=..64] at @s run function slf:mob/hoglin_seen
execute as @a at @s as @e[type=minecraft:sheep,tag=!slf.seen,distance=..64] at @s run function slf:mob/sheep_seen
# Wild surface zombies near players: goblins and Vorpal Bunnies in forests, Redcaps in swamps at night (mob/zombie_seen).
execute as @a at @s as @e[type=minecraft:zombie,tag=!slf.seen,distance=..64] at @s run function slf:mob/zombie_seen
# Mobs from before their 3D bodies existed get one (mob/body)
# (goblins, Redcaps and orcs with the one-piece body get the one with moving parts)
execute as @e[tag=slf.mob_body,tag=slf.walker] on vehicle run tag @s remove slf.bodied
kill @e[tag=slf.mob_body,tag=slf.walker]
execute as @e[tag=slf.goblin,tag=!slf.bodied] at @s run function slf:mob/body/goblin
execute as @e[tag=slf.red_hat_goblin,tag=!slf.bodied] at @s run function slf:mob/body/redcap
execute as @e[tag=slf.orc,tag=!slf.bodied] at @s run function slf:mob/body/orc
execute as @e[tag=slf.vorpal_bunny,tag=!slf.bodied] at @s run function slf:mob/body/bunny
execute as @e[tag=slf.mud_frog,tag=!slf.bodied] at @s run function slf:mob/body/frog
# Bodies from before they carried the mob's name
execute as @e[tag=slf.mob_body,tag=!slf.named] on vehicle run function slf:mob/body/name
# Mobs drawn with their own 3D model flash red when hurt (mob/flash).
tag @e[tag=slf.goblin,tag=!slf.flash_mob] add slf.flash_mob
tag @e[tag=slf.red_hat_goblin,tag=!slf.flash_mob] add slf.flash_mob
tag @e[tag=slf.orc,tag=!slf.flash_mob] add slf.flash_mob
tag @e[tag=slf.vorpal_bunny,tag=slf.bodied,tag=!slf.flash_mob] add slf.flash_mob
tag @e[tag=slf.mud_frog,tag=slf.bodied,tag=!slf.flash_mob] add slf.flash_mob
tag @e[tag=slf.ground_sheep,tag=!slf.flash_mob] add slf.flash_mob
tag @e[tag=slf.quad_beetle,tag=!slf.flash_mob] add slf.flash_mob
execute as @e[type=minecraft:bee,tag=slf.empire_bee] at @s run function slf:mob/empire_bee/leave
tag @e[tag=slf.snake,tag=!slf.flash_mob] add slf.flash_mob
tag @e[tag=slf.mud_digger,tag=!slf.flash_mob] add slf.flash_mob
tag @e[tag=slf.boss_lycagon,tag=!slf.flash_mob] add slf.flash_mob
tag @e[tag=slf.boss_wethermon,tag=!slf.flash_mob] add slf.flash_mob
tag @e[tag=slf.boss_ctarnidd,tag=!slf.flash_mob] add slf.flash_mob
tag @e[tag=slf.boss_siegwurm,tag=!slf.flash_mob] add slf.flash_mob
# Serpent Venom on the undead (mob/venom)
execute as @e[scores={slf.venom=1..}] at @s run function slf:mob/venom/second
# Bosses: upkeep every second, encounter rolls once a minute (mob/boss/roll)
function slf:mob/boss/tick
execute as @e[tag=slf.snake] at @s run function slf:mob/boss/ravenous_snake/second
execute as @e[type=minecraft:marker,tag=slf.snake_lair,limit=1] at @s run function slf:mob/boss/ravenous_snake/lair/second
execute as @e[tag=slf.mud_digger] at @s run function slf:mob/boss/mud_digger/second
execute as @e[type=minecraft:husk,tag=slf.humming_lich] at @s run function slf:mob/boss/humming_lich/second
function slf:holy/second
# Thirdrema: the guards of the Upper Tier
execute as @e[type=minecraft:marker,tag=slf.upper_gate] at @s run function slf:town/upper/watch
# The Prismatic Forest Grotto: the way into the Hidden Garden
execute as @e[type=minecraft:marker,tag=slf.moon_door] at @s run function slf:town/moon_door/second
# The goblin camps of the Rampant Forest
execute as @e[type=minecraft:marker,tag=slf.camp] at @s run function slf:mob/camp/second
# The magic doors between Secondil and Rabituza
execute as @e[type=minecraft:marker,tag=slf.magic_door] at @s run function slf:town/magic_door/second
# The Diremarsh's marked places (slf:spot/*)
execute as @e[type=minecraft:marker,tag=slf.spot] at @s run function slf:spot/second
# (a Lycagon or Wethermon from before their 3D bodies gets one)
execute if entity @e[tag=slf.boss_lycagon,tag=!slf.has_body,limit=1] run function slf:mob/boss/lycagon/rebuild
execute if entity @e[tag=slf.boss_wethermon,tag=!slf.has_body,limit=1] run function slf:mob/boss/wethermon/rebuild
execute if entity @e[tag=slf.boss_ctarnidd,tag=!slf.has_body,limit=1] run function slf:mob/boss/ctarnidd/rebuild
execute if entity @e[tag=slf.boss_siegwurm,tag=!slf.has_body,limit=1] run function slf:mob/boss/siegwurm/rebuild
execute as @e[tag=slf.boss_lycagon] at @s run function slf:mob/boss/lycagon/second
execute as @e[tag=slf.boss_wethermon] at @s run function slf:mob/boss/wethermon/second
scoreboard players add #boss_timer slf.timer 1
execute if score #boss_timer slf.timer matches 60.. as @a[gamemode=!creative,gamemode=!spectator] at @s run function slf:mob/boss/roll
execute if score #boss_timer slf.timer matches 60.. run scoreboard players set #boss_timer slf.timer 0
# Night-only mobs (Redcap Goblins) leave at dawn, once they have seen a night.
execute if predicate slf:night run tag @e[tag=slf.night_mob] add slf.saw_night
execute unless predicate slf:night as @e[tag=slf.night_mob,tag=slf.saw_night] at @s run function slf:mob/vanish
# NPCs: click areas, and new bodies for the old villager ones
function slf:npc/upkeep
# Quest scenes: The Missing Herd's cows
execute as @a[scores={slf.q.herd=1}] run function slf:quest/herd/check
execute as @a[scores={slf.q.watch=1}] at @s run function slf:quest/watch/tick
execute as @a[scores={slf.q.reeds=3}] run function slf:quest/reeds/tick
# Wanderers keep their traits
execute as @a[tag=slf.wanderer] run function slf:wanderer/traits
