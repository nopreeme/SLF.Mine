# Secondil's blacksmith, the forgemaster: sells weapons, and makes and raises them from the Diremarsh Waste's ore (tools/shops.json).
execute if entity @s[tag=slf.greeted_forgemaster] run function slf:dialog/say/forgemaster_idle
execute unless entity @s[tag=slf.greeted_forgemaster] run function slf:dialog/say/forgemaster_first
tag @s add slf.greeted_forgemaster
function slf:dialog/note/shop_forgemaster
