# As the body's main bone, at it: the Grudge. A ring under every player, and three around it. The miasma bursts out 18 ticks later (grudge).
playsound minecraft:entity.evoker.prepare_attack hostile @a[distance=..48] ~ ~ ~ 1.6 0.6
execute at @a[gamemode=!creative,gamemode=!spectator,distance=..32] run function slf:mob/boss/strike/place {kind:"grudge",by:"lich",x:0,z:0}
function slf:mob/boss/strike/around {kind:"grudge",by:"lich"}
function slf:mob/boss/strike/around {kind:"grudge",by:"lich"}
function slf:mob/boss/strike/around {kind:"grudge",by:"lich"}
