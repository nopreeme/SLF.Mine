# Reward of advancement slf:stamina/meal (item tag slf:meal): 40 stamina at once, 8 health over 10 seconds, and for 3 minutes stamina comes back twice as fast (the bar turns green).
advancement revoke @s only slf:stamina/meal
effect give @s minecraft:regeneration 10 1 true
scoreboard players set @s slf.fed 180
function slf:stamina/gain
function slf:ui/notice/fed
