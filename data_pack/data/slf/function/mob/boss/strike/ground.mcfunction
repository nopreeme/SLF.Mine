# Macro: looks for the ground here (strike/place) and marks it.
$execute if block ~ ~ ~ #minecraft:replaceable unless block ~ ~-1 ~ #minecraft:replaceable align y run return run function slf:mob/boss/strike/mark {kind:"$(kind)",by:"$(by)"}
$execute positioned ~ ~-1 ~ if block ~ ~ ~ #minecraft:replaceable unless block ~ ~-1 ~ #minecraft:replaceable align y run return run function slf:mob/boss/strike/mark {kind:"$(kind)",by:"$(by)"}
$execute positioned ~ ~1 ~ if block ~ ~ ~ #minecraft:replaceable unless block ~ ~-1 ~ #minecraft:replaceable align y run return run function slf:mob/boss/strike/mark {kind:"$(kind)",by:"$(by)"}
$execute positioned ~ ~-2 ~ if block ~ ~ ~ #minecraft:replaceable unless block ~ ~-1 ~ #minecraft:replaceable align y run return run function slf:mob/boss/strike/mark {kind:"$(kind)",by:"$(by)"}
$execute positioned ~ ~2 ~ if block ~ ~ ~ #minecraft:replaceable unless block ~ ~-1 ~ #minecraft:replaceable align y run return run function slf:mob/boss/strike/mark {kind:"$(kind)",by:"$(by)"}
