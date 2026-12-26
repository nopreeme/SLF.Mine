# Runs as Ctarnidd: only its body (mob/boss/ctarnidd/body) is seen and heard, not the elder guardian.
data merge entity @s {Silent:1b,CustomNameVisible:1b}
effect give @s minecraft:invisibility infinite 0 true
