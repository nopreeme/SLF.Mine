# As a Wyvern Zombie that has put itself together: it fights on with 60% of its health. It does this only once.
tag @s remove slf.wz_wake
execute store result storage slf:mob rise float 0.6 run attribute @s minecraft:max_health get
data modify entity @s Health set from storage slf:mob rise
data merge entity @s {NoAI:0b,Motion:[0d,0d,0d]}
scoreboard players set @s slf.wyv -60
