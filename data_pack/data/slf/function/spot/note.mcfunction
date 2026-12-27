# Macro, as the player. Argument: id. Puts the place's coordinates where the chat notes read them.
$execute store result score @s slf.note1 run data get storage slf:world spot.$(id).x
$execute store result score @s slf.note2 run data get storage slf:world spot.$(id).z
