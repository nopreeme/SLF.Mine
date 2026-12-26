# Every 2 ticks (skills/tick), as each NPC at itself: it turns to a player who comes close, and back to where it faced when they leave.
execute if entity @p[distance=..6,gamemode=!spectator] run return run function slf:npc/look_at
execute if entity @s[tag=slf.looking] run function slf:npc/look_away
