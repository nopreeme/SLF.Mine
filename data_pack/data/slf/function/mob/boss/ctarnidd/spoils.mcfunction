# Reward of advancement slf:mob/colossus/ctarnidd: this player killed Ctarnidd of the Abyss.
# The drops from the series: everyone in the fight (within 64 blocks) gets the Tome of Truth: Abyss Edition and the
# Abyssal Warning Bell. Ctarnidd's grails are still to come. Once per player.
advancement revoke @s only slf:mob/colossus/ctarnidd
tag @a[distance=..64,tag=!slf.spoils_ctarnidd] add slf.spoils
execute as @a[tag=slf.spoils] run function slf:give/tome_of_truth_abyss
execute as @a[tag=slf.spoils] run function slf:give/abyssal_warning_bell
tellraw @a[tag=slf.spoils] ["",{"text":"Ctarnidd's spoils: ","color":"gold","bold":true},{"text":"Tome of Truth: Abyss Edition, Abyssal Warning Bell","color":"yellow"}]
tag @a[tag=slf.spoils] add slf.spoils_ctarnidd
function slf:mob/boss/spoils/done
