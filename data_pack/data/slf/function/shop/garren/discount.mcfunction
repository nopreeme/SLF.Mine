# "Trusted of Garren" (A Brother's Letter, design doc V9): 10% off everything he sells or mends, rounded up. Changes #price slf.tmp.
execute unless entity @s[tag=slf.trusted_of_garren] run return 0
scoreboard players set #nine slf.tmp 9
scoreboard players set #ten slf.tmp 10
scoreboard players operation #price slf.tmp *= #nine slf.tmp
scoreboard players add #price slf.tmp 9
scoreboard players operation #price slf.tmp /= #ten slf.tmp
