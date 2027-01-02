# (npc/talk_nearest) A player talks to this walker: it stops for them, and for 2 seconds after the talk. Then it goes on where it was.
tag @s add slf.walk_talk
execute unless score @s slf.walk_wait matches 40.. run scoreboard players set @s slf.walk_wait 40
function slf:npc/walk/talking
