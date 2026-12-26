# As the body's main bone, at it: rings where each player stands now, and in three places around him. The bolts follow 16 ticks later.
particle minecraft:electric_spark ~ ~5.5 ~ 0.3 0.8 0.3 0.3 30
playsound minecraft:block.beacon.power_select hostile @a[distance=..48] ~ ~ ~ 1.4 1.7
execute at @a[gamemode=!creative,gamemode=!spectator,distance=..32] run function slf:mob/boss/strike/place {kind:"bolt",by:"wethermon",x:0,z:0}
function slf:mob/boss/strike/around {kind:"bolt",by:"wethermon"}
function slf:mob/boss/strike/around {kind:"bolt",by:"wethermon"}
function slf:mob/boss/strike/around {kind:"bolt",by:"wethermon"}
