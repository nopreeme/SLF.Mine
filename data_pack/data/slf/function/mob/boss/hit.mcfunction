# Macro, runs as a boss in a fight that is out of step with its bite: if its blow has just landed (it is the one that hurt its target,
# less than 3 ticks ago), its jaws snap now. Its next blow is a second later, as long as a bite: from then on they match.
scoreboard players set #hurt slf.pose 0
execute on target store result score #hurt slf.pose run data get entity @s HurtTime
execute unless score #hurt slf.pose matches 8.. run return 0
tag @s add slf.hitter
scoreboard players set #mine slf.pose 0
execute on target on attacker if entity @s[tag=slf.hitter] run scoreboard players set #mine slf.pose 1
tag @s remove slf.hitter
$execute if score #mine slf.pose matches 1 run scoreboard players set @e[tag=$(part)] slf.frame 12
