# Every tick as each Goblin Chief, at it (skills/tick). slf.cry counts:
#   below 0   it fights like any goblin; the next war cry is that many ticks away
#   0         it cries as soon as somebody it fights is within 12 blocks
#   1-16      it draws breath, bent over: a hit now chokes the cry
#   17-28     the cry
execute if score @s slf.cry matches ..-1 run return run scoreboard players add @s slf.cry 1
execute if score @s slf.cry matches 0 run return run function slf:mob/goblin_chief/ready
scoreboard players add @s slf.cry 1
scoreboard players set #hit slf.cry 0
execute if score @s slf.cry matches 3..16 store result score #hit slf.cry run data get entity @s HurtTime
execute if score #hit slf.cry matches 7.. run return run function slf:mob/goblin_chief/choke
execute if score @s slf.cry matches 17 run function slf:mob/goblin_chief/cry
execute if score @s slf.cry matches 28.. run function slf:mob/goblin_chief/done
