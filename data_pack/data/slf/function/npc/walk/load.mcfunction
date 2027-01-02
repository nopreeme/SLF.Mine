# Townsfolk who walk about (routes: tools/town_walks.json; more in tools/gen_walks.py).
# slf.walk: the leg a walker is on (and #flags); walk_left: steps to its end; walk_wait: beats (2 ticks) to stand still; walk_held: beats somebody was in the way.
# Tags: slf.walker; slf.walk_on a player is near; slf.walk_spot waiting at a spot; slf.walk_talk being talked to; slf.walk_off off the line (turned round half-way, or stepped aside).
scoreboard objectives add slf.walk dummy
scoreboard objectives add slf.walk_left dummy
scoreboard objectives add slf.walk_wait dummy
scoreboard objectives add slf.walk_held dummy
scoreboard objectives add slf.walk_gen dummy
function slf:npc/walk/data
