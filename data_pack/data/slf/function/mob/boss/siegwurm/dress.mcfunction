# Runs as Siegwurm: only its body (mob/boss/siegwurm/body) is seen and heard, not the ghast.
data merge entity @s {Silent:1b,CustomNameVisible:1b}
effect give @s minecraft:invisibility infinite 0 true
