# Macro: marks a spot that will be struck. Arguments: kind (bolt, claws, grudge), by (the boss), x and z (how far from here).
# The ring goes on the ground: up to 3 blocks down or 2 up from here.
$execute positioned ~$(x) ~ ~$(z) run function slf:mob/boss/strike/ground {kind:"$(kind)",by:"$(by)"}
