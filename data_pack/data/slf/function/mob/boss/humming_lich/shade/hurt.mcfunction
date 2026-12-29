# As one of the bodies that has just lost health: the Lich will lose as much (pain), by the hand of whoever did it.
scoreboard players operation #pain slf.hp_was += @s slf.hp_was
scoreboard players operation #pain slf.hp_was -= #now slf.hp_was
tag @a remove slf.lich_foe
execute on attacker run tag @s[type=minecraft:player] add slf.lich_foe
