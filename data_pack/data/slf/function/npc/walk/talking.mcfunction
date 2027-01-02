# Looks at the player; while their talk (slf:talk) with this one is open, the wait doesn't run out.
execute if entity @p[distance=..6,gamemode=!spectator] run function slf:npc/look_at
scoreboard players operation #who slf.walk = @s slf.talk_who
execute as @a[distance=..8,scores={slf.talk=1..}] if score @s slf.talk_who = #who slf.walk run scoreboard players set #who slf.walk -1
execute if score #who slf.walk matches -1 unless score @s slf.walk_wait matches 20.. run scoreboard players set @s slf.walk_wait 20
