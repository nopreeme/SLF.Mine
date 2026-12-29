# As a player on the closed bridge, at its gate. Those who beat the snake before it had a lair may pass.
execute if score @s slf.q.guardian matches 2.. run return run tag @s add slf.bridge_open
execute if score @s slf.q.snake matches 1.. run return run tag @s add slf.bridge_open
execute if entity @s[tag=slf.slew_snake] run return run tag @s add slf.bridge_open
execute if entity @s[tag=slf.first_survivor] run return run tag @s add slf.bridge_open
tp @s ^ ^ ^-3
playsound minecraft:block.chain.hit player @s ~ ~ ~ 1 0.6
tellraw @s {"text":"The Ravenous Snake holds the bridge. Beat it, and the way to Secondil is open.","color":"red"}
