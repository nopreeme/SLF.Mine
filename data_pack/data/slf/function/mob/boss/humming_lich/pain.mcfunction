# As the Humming Lich, at it: it feels what its other bodies have lost since last time.
execute store result storage slf:mob pain double 0.1 run scoreboard players get #pain slf.hp_was
scoreboard players set #pain slf.hp_was 0
execute if entity @a[tag=slf.lich_foe] run return run function slf:mob/boss/humming_lich/pain_by with storage slf:mob
function slf:mob/boss/humming_lich/pain_of with storage slf:mob
