# Runs every tick as each SLF mob drawn with its own 3D model (tag slf.flash_mob, from mob/tick). Vanilla's red hurt flash
# only reaches the mob's own body, not a model on its head or riding it, so the model copies it: red while the mob's
# HurtTime is above 0, like vanilla. The red look is a second model picked by custom_model_data flag 0 (tools/gen_mob_models.py).
execute store result score @s slf.hurt run data get entity @s HurtTime
execute if score @s slf.hurt matches 1.. unless entity @s[tag=slf.flashing] run return run function slf:mob/flash/set {modifier:"hurt_on"}
execute if score @s slf.hurt matches 0 if entity @s[tag=slf.flashing] run function slf:mob/flash/set {modifier:"hurt_off"}
