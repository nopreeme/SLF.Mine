# Runs as Lycagon: only its body (mob/boss/lycagon/body) is seen and heard, not the wolf.
data merge entity @s {Silent:1b,NoAI:0b,Invulnerable:0b,CustomNameVisible:1b}
tag @s remove slf.sunk
effect give @s minecraft:invisibility infinite 0 true
# Seconds until its next special attack, and which one (0 shadow, 1 howl)
scoreboard players set @s slf.timer 4
scoreboard players set @s slf.frame 0
