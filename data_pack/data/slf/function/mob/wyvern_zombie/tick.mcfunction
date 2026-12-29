# Every tick as each Wyvern Zombie, at it (skills/tick). slf.wyv counts:
#   below 0    it bites like any mob; the next pounce is that many ticks away
#   0          ready: it pounces when its prey is 3.5 to 10 blocks away
#   1-24       crouches: the warning. At 14 a ring shows where it will land
#   25-36      in the air; at 36 it lands: damage, and the curse of the miasma
#   200-279    a heap of bones, once, at a third of its health; from 260 on it puts itself together
# (the zombie is silent: its voice is ours)
execute if score @s slf.hurt matches 9 run playsound minecraft:entity.skeleton.hurt hostile @a ~ ~ ~ 1 0.6
execute if score @s slf.wyv matches 200.. run return run function slf:mob/wyvern_zombie/heap
execute unless entity @s[tag=slf.wz_risen] run function slf:mob/wyvern_zombie/weak
execute if score @s slf.wyv matches 200.. run return 0
execute if score @s slf.wyv matches ..-1 run return run scoreboard players add @s slf.wyv 1
execute if score @s slf.wyv matches 0 run return run function slf:mob/wyvern_zombie/ready
scoreboard players add @s slf.wyv 1
execute if score @s slf.wyv matches 2..24 run return run function slf:mob/wyvern_zombie/crouch
execute if score @s slf.wyv matches 25..35 run return run function slf:mob/wyvern_zombie/leap
function slf:mob/wyvern_zombie/land
