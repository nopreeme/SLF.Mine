# Every second (mob/tick) as each camp whose chunk is loaded, at it.
execute if score @s slf.camp matches 0 if entity @a[distance=..36,gamemode=!creative,gamemode=!spectator] run return run function slf:mob/camp/rise
execute if score @s slf.camp matches 1 run return run function slf:mob/camp/watch
execute if score @s slf.camp matches 2 run function slf:mob/camp/rest
