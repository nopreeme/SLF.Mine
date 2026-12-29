# Macro (damage), as a player the miasma has touched: the damage, and the curse (slf:holy/curse) unless something holy keeps it off.
$damage @s $(damage) minecraft:indirect_magic by @e[tag=slf.humming_lich,limit=1]
execute if entity @s[gamemode=!creative,gamemode=!spectator] run function slf:holy/curse
