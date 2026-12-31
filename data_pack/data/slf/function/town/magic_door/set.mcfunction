# Admin: stand close in front of a wall with your back to it, where a magic door is to be, and run
# /function slf:town/magic_door/set {id:"secondil"} (the end of Secondil's back alley) or {id:"rabituza"} (the inn). Whoever steps up to the one
# comes out of the other. The door itself is a picture: the world map brings it (tools/world/rabituza.py: magic_door).
$kill @e[type=minecraft:marker,tag=slf.magic_door.$(id)]
$execute summon minecraft:marker run function slf:town/magic_door/set_at {id:"$(id)"}
$tellraw @s {"text":"The magic door \"$(id)\" is here now.","color":"gold"}
