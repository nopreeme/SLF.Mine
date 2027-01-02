# The way is shut (or held for too long): back to where it came from, after a moment. Off its line, it looks for the end at each step (npc/walk/off).
scoreboard players set @s slf.walk_held 0
function slf:npc/walk/here
execute store result score @s slf.walk run data get storage slf:walk here.back
function slf:npc/walk/here
function slf:npc/walk/towards with storage slf:walk here
tag @s add slf.walk_off
scoreboard players set @s slf.walk_wait 10
