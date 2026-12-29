# As a Golden Scorpion whose stinger is stuck in the ground: whatever hurts it now, hurts the stinger. After 60 points (over all its stings) it breaks off.
execute store result score #now slf.gold run data get entity @s Health
scoreboard players operation @s slf.gold -= @s slf.gold_hp
scoreboard players operation @s slf.gold += #now slf.gold
scoreboard players operation @s slf.gold_hp = #now slf.gold
execute if score @s slf.gold matches ..0 run function slf:mob/golden_scorpion/snap
