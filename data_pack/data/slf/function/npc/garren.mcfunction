# Garren, Secondil's armorer: the Secondil Supply Delivery ends here (Brother's Beef), then his questline (design doc V9):
# The Iron Pickaxe -> Splitblade Set -> The Missing Miner -> Red Hoods in the Reeds (with Halvor) -> Path to Thirdrema.
# He also makes the Ravenous Serpent Spear from the Ravenous Snake's materials.
execute if score @s slf.q.delivery matches 1 if items entity @s container.* minecraft:paper[minecraft:item_model="slf:beef_package"] run return run function slf:quest/turn_in/delivery
execute if score @s slf.q.delivery matches 1 run return run function slf:dialog/say/garren_delivery_1
execute if score @s slf.q.letter matches 1 if items entity @s container.* minecraft:paper[minecraft:item_model="slf:sealed_letter"] run return run function slf:wanderer/letter_turn_in
# Carrying a Ravenous Fang: he makes the Ravenous Serpent Spear, or says once what it takes (quest/garren/spear)
execute if items entity @s container.* minecraft:paper[minecraft:item_model="slf:ravenous_fang"] if function slf:quest/garren/spear run return 1
execute if entity @s[tag=slf.first_survivor,tag=!slf.fellow_survivor] if score @s slf.q.delivery matches 0 run return run function slf:wanderer/fellow_survivor
execute if score @s slf.q.pickaxe matches 1 run return run function slf:quest/garren/pickaxe_check
execute if score @s slf.q.splitblade matches 1 run return run function slf:quest/garren/splitblade_check
execute if score @s slf.q.miner matches 2 run return run function slf:quest/turn_in/miner
execute if score @s slf.q.miner matches 1 run return run function slf:dialog/say/garren_miner_1
execute if score @s slf.q.reeds matches 1..3 run return run function slf:dialog/say/garren_reeds_1
execute if score @s slf.q.thirdrema matches 2 run return run function slf:quest/turn_in/thirdrema
execute if score @s slf.q.thirdrema matches 1 run return run function slf:dialog/say/garren_thirdrema_1
execute if score @s slf.q.thirdrema matches 3 run return run function slf:dialog/say/garren_thirdrema_3
execute if score @s slf.q.reeds matches 4 run return run function slf:quest/garren/offer_thirdrema
execute if score @s slf.q.miner matches 3 run return run function slf:dialog/say/garren_miner_3
execute if score @s slf.q.splitblade matches 2 run return run function slf:quest/garren/offer_miner
execute if score @s slf.q.pickaxe matches 2 run return run function slf:quest/garren/offer_splitblade
execute if score @s slf.q.delivery matches 2 run return run function slf:quest/garren/offer_pickaxe
execute if entity @s[tag=slf.garren_quest_unlocked] run return run function slf:quest/garren/offer_pickaxe
function slf:dialog/say/garren_idle
