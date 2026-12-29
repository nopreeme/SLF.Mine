# As a player who may not enter yet, at the gate: back to the head of the stairs, looking at the gate.
tp @s ~3.5 ~ ~ 90 0
playsound minecraft:block.chain.hit player @s ~ ~ ~ 1 0.6
tellraw @s {"text":"Guard: Halt! The Upper Tier is for adventurers of level 30 and above.","color":"red"}
