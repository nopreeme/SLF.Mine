# Admin: 1 = only Shangri-La Frontier's monsters roam this world: the game's own wild monsters turn into them or go (mob/own/seen). 0 = both, as in any world.
#   /function slf:admin/own_monsters {on:1}
$scoreboard players set #own slf.mob_level $(on)
execute if score #own slf.mob_level matches 1 run tellraw @s {"text":"Only Shangri-La Frontier's own monsters roam this world now.","color":"gold"}
execute unless score #own slf.mob_level matches 1 run tellraw @s {"text":"The game's own monsters roam this world too.","color":"gold"}
