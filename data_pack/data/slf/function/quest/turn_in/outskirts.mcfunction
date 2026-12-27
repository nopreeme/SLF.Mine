scoreboard players set @s slf.q.outskirts 2
scoreboard players add @s slf.exp 100
scoreboard players add @s slf.mahni 20
give @s minecraft:iron_sword[minecraft:item_model="slf:iron_dagger",minecraft:item_name={text:"Starter Iron Dagger",color:"white",italic:false},minecraft:attribute_modifiers=[{type:"minecraft:attack_damage",id:"minecraft:base_attack_damage",amount:3,operation:"add_value",slot:"mainhand"},{type:"minecraft:attack_speed",id:"minecraft:base_attack_speed",amount:-1.6,operation:"add_value",slot:"mainhand"}],minecraft:custom_data={slf:{weapon:"iron_dagger"}}] 1
function slf:dialog/say/outskirts_end
function slf:dialog/done/outskirts
playsound minecraft:entity.player.levelup player @s ~ ~ ~ 0.6 1.4
