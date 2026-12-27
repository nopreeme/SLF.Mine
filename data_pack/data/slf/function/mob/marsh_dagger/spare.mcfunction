# Macro: sets the wear of the dagger in the hand to $(wear).
$item modify entity @s weapon.mainhand {function:"minecraft:set_components",components:{"minecraft:damage":$(wear)}}
