# Runs as a mob with a 3D body (mob/body): the game hides the name of an invisible mob, so its body carries the name instead,
# shown or hidden like the mob's own. Called when the body is made, and when the mob's health card comes or goes (ui/panel).
data modify storage slf:mob shown set value {on:0b}
data modify storage slf:mob shown.name set from entity @s CustomName
data modify storage slf:mob shown.on set from entity @s CustomNameVisible
execute on passengers if entity @s[tag=slf.mob_body] run data modify entity @s CustomName set from storage slf:mob shown.name
execute on passengers if entity @s[tag=slf.mob_body] run data modify entity @s CustomNameVisible set from storage slf:mob shown.on
execute on passengers if entity @s[tag=slf.mob_body] run tag @s add slf.named
