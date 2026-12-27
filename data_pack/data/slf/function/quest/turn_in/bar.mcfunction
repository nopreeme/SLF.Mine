scoreboard players set @s slf.q.bar 5
scoreboard players add @s slf.exp 60
scoreboard players add @s slf.mahni 20
give @s minecraft:potion[minecraft:potion_contents={custom_color:13145344,custom_effects:[{id:"minecraft:strength",duration:1200,amplifier:0},{id:"minecraft:nausea",duration:160,amplifier:0}]},minecraft:item_name={text:"Strong Ale",color:"gold",italic:false}] 1
function slf:dialog/say/bar_end
function slf:dialog/done/bar
playsound minecraft:entity.player.levelup player @s ~ ~ ~ 0.6 1.4
