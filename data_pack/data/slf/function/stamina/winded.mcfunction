# As a player whose stamina has run out.
tag @s add slf.winded
playsound minecraft:entity.player.breath player @s ~ ~ ~ 1 0.8
function slf:ui/notice/winded
