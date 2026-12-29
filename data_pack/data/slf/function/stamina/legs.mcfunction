# As a player whose hunger isn't where it should be (8, or 6 for the winded). Too much is burnt off by a hidden Hunger effect within half a second
# (tag slf.legs while it runs), too little comes back by a bite.
scoreboard players set #want slf.tmp 8
execute if entity @s[tag=slf.winded] run scoreboard players set #want slf.tmp 6
execute if score @s slf.ui.food > #want slf.tmp run tag @s add slf.legs
execute if score @s slf.ui.food > #want slf.tmp run return run effect give @s minecraft:hunger 1 255 true
execute if entity @s[tag=slf.legs] run effect clear @s minecraft:hunger
tag @s remove slf.legs
execute if score @s slf.ui.food < #want slf.tmp run effect give @s minecraft:saturation 1 0 true
