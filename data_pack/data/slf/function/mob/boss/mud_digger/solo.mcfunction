# This player beat the Mud Digger with nobody else in the fight (joined). Design doc V9: the Solo Killer's Trophy, a title and an
# item of its own, once per player.
execute if entity @s[tag=slf.solo_killer] run return 0
tag @s add slf.solo_killer
# the title before the name: a team of its own, unless the server already has them in another one
execute if entity @s[team=] run team join slf.solo_killer @s
function slf:give/solo_killers_trophy
tellraw @a ["",{"selector":"@s","color":"gold"},{"text":" beat the Mud Digger alone.","color":"yellow"}]
tellraw @s ["",{"text":" Title earned: ","color":"gray"},{"text":"Solo Killer","color":"gold","bold":true},{"text":". It stands before your name from now on. Hang the trophy in an item frame.","color":"gray"}]
playsound minecraft:ui.toast.challenge_complete player @s ~ ~ ~ 0.8 1
