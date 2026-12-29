# As an Empire Bee that has just stung: it lives on, and attacks again in 2 seconds. In the series its sting has no venom, so the
# poison that a bee's sting gives goes (only that one: predicate bee_poison knows it by the time it has left).
data modify entity @s HasStung set value 0b
effect clear @a[distance=..6,predicate=slf:bee_poison] minecraft:poison
scoreboard players set @s slf.bee 40
