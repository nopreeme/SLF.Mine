# Admin: the quests of the Diremarsh have no places any more (their markers go with the chunks that are loaded).
kill @e[type=minecraft:marker,tag=slf.spot]
data remove storage slf:world spot
scoreboard players set #digger_rest slf.timer 0
