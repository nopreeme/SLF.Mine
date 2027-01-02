# {leg, spot}: the legs there and back
$execute if entity @e[type=minecraft:mannequin,tag=slf.walker,scores={slf.walk=$(leg)},limit=1] run return 1
$execute if entity @e[type=minecraft:mannequin,tag=slf.walker,scores={slf.walk=$(spot)},limit=1] run return 1
return 0
