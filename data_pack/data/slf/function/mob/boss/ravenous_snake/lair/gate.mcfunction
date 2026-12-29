# Every tick (skills/tick) as the marker where the bridge begins, looking across: the first blocks of the bridge are closed to anyone
# who has not beaten the snake. Coming from the other side, it leads them off the bridge.
execute positioned ^ ^ ^5 as @a[gamemode=!creative,gamemode=!spectator,tag=!slf.bridge_open,distance=..4.5] at @e[type=minecraft:marker,tag=slf.snake_gate,sort=nearest,limit=1] run function slf:mob/boss/ravenous_snake/lair/turn_back
