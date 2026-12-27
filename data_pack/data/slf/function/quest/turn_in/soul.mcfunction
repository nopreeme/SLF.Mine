scoreboard players set @s slf.q.soul 3
scoreboard players add @s slf.exp 300
scoreboard players add @s slf.mahni 100
scoreboard players add @s slf.sp_points 10
# (the same Vorpal Choppers the Vorpal Bunnies drop)
give @s minecraft:iron_sword[minecraft:item_model="slf:vorpal_chopper",minecraft:item_name="Vorpal Choppers",minecraft:attribute_modifiers=[{type:"minecraft:attack_damage",id:"minecraft:base_attack_damage",amount:6,operation:"add_value",slot:"mainhand"},{type:"minecraft:attack_speed",id:"minecraft:base_attack_speed",amount:-1.6,operation:"add_value",slot:"mainhand"}],minecraft:custom_data={slf:{weapon:"vorpal_chopper",pair:"vorpal_chopper"}}] 1
function slf:dialog/say/soul_end
function slf:dialog/done/soul
playsound minecraft:entity.player.levelup player @s ~ ~ ~ 0.6 1.4
