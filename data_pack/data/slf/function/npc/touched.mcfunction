# As the click area that was clicked: the person inside it is the one who talks.
data remove entity @s interaction
tag @e[tag=slf.npc_person,distance=..0.5,sort=nearest,limit=1] add slf.talking
