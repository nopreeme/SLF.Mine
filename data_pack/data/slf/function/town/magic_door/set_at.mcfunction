# As the new mark. Its place is kept in storage as well: the mark at the other end is not loaded when somebody comes through.
$tag @s add slf.magic_door.$(id)
tag @s add slf.magic_door
tp @s ~ ~ ~ ~ 0
$data modify storage slf:world magic_door.$(id).x set from entity @s Pos[0]
$data modify storage slf:world magic_door.$(id).y set from entity @s Pos[1]
$data modify storage slf:world magic_door.$(id).z set from entity @s Pos[2]
$data modify storage slf:world magic_door.$(id).yaw set from entity @s Rotation[0]
