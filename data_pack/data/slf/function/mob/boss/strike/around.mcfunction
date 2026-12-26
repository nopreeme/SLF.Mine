# Macro: marks a random spot 3 to 9 blocks from here. Arguments: kind, by.
$data modify storage slf:mob strike set value {kind:"$(kind)",by:"$(by)"}
execute store result storage slf:mob strike.x int 1 run random value -9..9
execute store result storage slf:mob strike.z int 1 run random value -9..9
function slf:mob/boss/strike/place with storage slf:mob strike
