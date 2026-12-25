# At the ring: the pool itself, for 6 seconds. (605 ticks of poison, not 600: that would hurt at once, before tick can clear it from the snake.)
summon minecraft:area_effect_cloud ~ ~0.2 ~ {Tags:["slf.snake_poison"],Radius:3.5f,RadiusPerTick:0f,Duration:120,WaitTime:0,ReapplicationDelay:20,potion_contents:{custom_color:9846962,custom_effects:[{id:"minecraft:poison",duration:605,amplifier:1}]}}
execute rotated ~ 0 run function slf:fx/snake_burst
particle minecraft:dust{color:[0.6,0.24,0.7],scale:2.0} ~ ~1 ~ 1 0.5 1 0 40
playsound minecraft:entity.puffer_fish.blow_out hostile @a[distance=..24] ~ ~ ~ 1 0.6
playsound minecraft:block.slime_block.break hostile @a[distance=..24] ~ ~ ~ 1.5 0.5
