# Runs as whatever one of the mud weapons hits (enchantment slf:mire, after the attack), at it.
# The mud clings: Slowness II for 3 seconds. Bosses are too big to notice.
execute if entity @s[tag=slf.boss] run return 0
effect give @s minecraft:slowness 3 1
particle minecraft:block{block_state:"minecraft:mud"} ~ ~0.4 ~ 0.3 0.3 0.3 0 12
