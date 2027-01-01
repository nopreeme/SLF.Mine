# As Siegwurm's main bone, at it, when the dead dragon hits the ground.
playsound minecraft:entity.generic.explode hostile @a[distance=..96] ~ ~ ~ 2 0.6
particle minecraft:campfire_cosy_smoke ~ ~0.5 ~ 2.5 0.3 2.5 0.03 40
particle minecraft:poof ~ ~0.5 ~ 3 0.3 3 0.15 60
execute at @s rotated ~ 0 run function slf:vfx/siegwurm_crash
