# As a player six seconds after their last hit (slf.calm, kept by stats/shield): health comes back slowly, from nothing to whole in just under a minute at any level.
# Not while something heals them faster already. An inn does it in ten seconds (town/inn), food and potions at once.
execute if predicate slf:regenerating run return 0
execute store result score #hp slf.tmp run data get entity @s Health
execute store result score #max slf.tmp run attribute @s minecraft:max_health get
execute if score #hp slf.tmp >= #max slf.tmp run return 0
execute if score #max slf.tmp matches ..30 run return run effect give @s minecraft:regeneration 5 0 true
execute if score #max slf.tmp matches 31..60 run return run effect give @s minecraft:regeneration 5 1 true
effect give @s minecraft:regeneration 5 2 true
