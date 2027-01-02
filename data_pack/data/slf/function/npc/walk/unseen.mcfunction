# Returns 1 if somebody may appear here
execute if score #near slf.walk matches 1 run return 1
execute unless entity @a[distance=..24,limit=1] run return 1
return 0
