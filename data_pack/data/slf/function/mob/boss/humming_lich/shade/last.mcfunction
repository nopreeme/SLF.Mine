# As one of the bodies that has just died: the health it had left goes too. Counted once.
execute on passengers run tag @s add slf.counted
scoreboard players set #now slf.hp_was 0
function slf:mob/boss/humming_lich/shade/hurt
