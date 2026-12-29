# As a Wyvern Zombie that has not fallen apart yet: at a third of its health it does.
execute store result score #max slf.wyv run attribute @s minecraft:max_health get
execute store result score #now slf.wyv run data get entity @s Health 3
execute if score #now slf.wyv matches 1.. if score #now slf.wyv <= #max slf.wyv run function slf:mob/wyvern_zombie/crumble
