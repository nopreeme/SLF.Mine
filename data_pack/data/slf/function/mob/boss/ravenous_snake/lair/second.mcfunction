# Every second (mob/tick) as the lair's marker, while its chunk is loaded.
scoreboard players add #snake_rest slf.timer 0
execute if score #snake_rest slf.timer matches 1.. run scoreboard players remove #snake_rest slf.timer 1
execute as @e[tag=slf.snake,tag=slf.lair_snake,limit=1] run return run function slf:mob/boss/ravenous_snake/lair/keep
# It is dead, or was never here. Whoever still has to beat it (for the bridge or for the Guard Captain's quest) meets it 15 seconds after
# its last death; for everyone else it stays away for 15 minutes. The old body has to be gone first.
execute if entity @e[tag=slf.snake,limit=1] run return fail
execute if entity @e[tag=slf.snake_part,limit=1] run return fail
execute if score #snake_rest slf.timer matches ..885 if entity @a[gamemode=!creative,gamemode=!spectator,distance=..22,tag=!slf.bridge_open] run return run function slf:mob/boss/ravenous_snake/lair/rise
execute if score #snake_rest slf.timer matches ..885 if entity @a[gamemode=!creative,gamemode=!spectator,distance=..22,scores={slf.q.guardian=1,slf.q.snake=0}] run return run function slf:mob/boss/ravenous_snake/lair/rise
execute if score #snake_rest slf.timer matches 0 if entity @a[gamemode=!creative,gamemode=!spectator,distance=..22] run function slf:mob/boss/ravenous_snake/lair/rise
