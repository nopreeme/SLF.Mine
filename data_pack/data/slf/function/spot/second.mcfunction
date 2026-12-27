# Every second (mob/tick) as each marked place whose chunk is loaded, at it.
execute if entity @s[tag=slf.spot_miner] as @a[distance=..48,scores={slf.q.miner=1}] run return run function slf:spot/miner
execute if entity @s[tag=slf.spot_redcaps] if predicate slf:night as @a[distance=..48,scores={slf.q.reeds=3,slf.q.wave=1}] run function slf:spot/redcaps
execute if entity @s[tag=slf.spot_digger] run function slf:spot/digger
