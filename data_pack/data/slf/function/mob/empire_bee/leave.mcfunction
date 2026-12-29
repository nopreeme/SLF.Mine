# As an Empire Bee, at it, once a second (mob/tick): real bees never leave, so these go when no player is within 80 blocks.
execute if entity @a[distance=..80] run return 0
function slf:mob/vanish
