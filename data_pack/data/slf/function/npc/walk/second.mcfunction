# Every second: each town looks whether somebody is there.
scoreboard players set #second slf.walk 0
scoreboard players set #on slf.walk 0
function slf:npc/walk/towns
