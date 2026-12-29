# As a Golden Scorpion hit while it was healing: it stops at once.
playsound minecraft:block.beacon.deactivate hostile @a ~ ~ ~ 3 1.6
particle minecraft:block{block_state:"minecraft:gold_block"} ~ ~2 ~ 1.2 1 1.2 0.1 40
function slf:mob/golden_scorpion/recover
