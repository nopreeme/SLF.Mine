# Runs as the Mud Digger: it rears up and plunges into the ground (mob/rig/mud_digger/dive), where it can't be hurt. The ground
# breaks 12 ticks later (slam).
tag @s add slf.dug
data merge entity @s {Invulnerable:1b,NoAI:1b,CustomNameVisible:0b}
scoreboard players set @e[tag=slf.main_mud_digger] slf.pose 3
scoreboard players set @e[tag=slf.main_mud_digger] slf.frame 0
playsound minecraft:entity.ravager.stunned hostile @a[distance=..32] ~ ~ ~ 2 0.5
