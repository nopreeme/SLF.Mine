# As a player who ducked under the blade.
function slf:ui/notice/ducked
execute at @s run playsound minecraft:entity.player.attack.nodamage player @a ~ ~ ~ 2 0.6
execute at @s run particle minecraft:sweep_attack ~ ~1.9 ~ 0.3 0 0.3 0 2
