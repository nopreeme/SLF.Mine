# Runs as a player confirming the Wanderer origin: traits, the Dream Penalty (tag slf.wandering), Firstia's inn as their
# respawn point (where the dream ends), and a drop into the Rampant Forest.
tag @s add slf.origin_chosen
tag @s add slf.wanderer
tag @s add slf.wandering
function slf:wanderer/traits
execute if data storage slf:world firstia run function slf:wanderer/firstia_spawnpoint with storage slf:world firstia
# in the white room the class comes first, then start/leave lets them go
execute if entity @s[tag=slf.choosing] run return run function slf:start/page
function slf:wanderer/arrive
