# Runs as whatever the Ravenous Serpent Spear hits (enchantment slf:serpent_venom, after the attack), at it.
# Poison for 6 seconds. The undead shrug off vanilla poison, and SLF's goblins, orcs and Redcaps are zombies, so they
# get the pack's own venom instead: 1 damage a second for 6 seconds (mob/venom/second). Neither one kills.
execute unless entity @s[type=#minecraft:undead] run return run effect give @s minecraft:poison 6 0
scoreboard players set @s slf.venom 6
particle minecraft:entity_effect{color:[0.59,0.24,0.71,1.0]} ~ ~1 ~ 0.3 0.4 0.3 1 8
