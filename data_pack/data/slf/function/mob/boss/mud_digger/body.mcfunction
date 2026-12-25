# Summons the Mud Digger's visible body at the ravager. Turned 180 degrees (left_rotation) because an item display shows a
# model's back as its front; its feet stand on the ground (translation = half the scale),
# and it sits 1.3 blocks back, so that its head is where it can be hit and not in the player's face.
summon minecraft:item_display ~ ~ ~ {Tags:["slf.digger_part","slf.part2"],teleport_duration:2,item_display:"none",item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"slf:mud_digger"}},transformation:{left_rotation:[0f,1f,0f,0f],right_rotation:[0f,0f,0f,1f],translation:[0f,1.05f,-1.3f],scale:[2.1f,2.1f,2.1f]}}
