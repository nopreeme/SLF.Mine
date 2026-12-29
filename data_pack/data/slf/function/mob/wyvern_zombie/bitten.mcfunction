# Macro (damage), as whoever it landed on. Holy Water and holy classes keep the curse off (holy/curse).
$damage @s $(damage) minecraft:mob_attack by @n[tag=slf.wz_biter]
execute if entity @s[gamemode=!creative,gamemode=!spectator] run function slf:holy/curse
