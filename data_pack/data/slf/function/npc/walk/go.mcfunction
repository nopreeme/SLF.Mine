# On from the end of slf:walk here: one of the legs after it, at random (back only where there is no other). Spots are for one at a time: with
# somebody there it picks again, and when that fails too it turns round.
execute store result storage slf:walk at.last int 1 run data get storage slf:walk here.last
function slf:npc/walk/choose with storage slf:walk at
execute if data storage slf:walk next.spot if function slf:npc/walk/is_taken run function slf:npc/walk/choose with storage slf:walk at
execute if data storage slf:walk next.spot if function slf:npc/walk/is_taken run function slf:npc/walk/choose with storage slf:walk at
execute if data storage slf:walk next.spot if function slf:npc/walk/is_taken run return run function slf:npc/walk/turn
execute store result score @s slf.walk run data get storage slf:walk next.leg
execute store result score @s slf.walk_left run data get storage slf:walk next.steps
function slf:npc/walk/here
function slf:npc/walk/towards with storage slf:walk here
