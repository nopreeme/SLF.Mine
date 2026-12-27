# After talking to Garren: what he sells, and what mending the worn armour would cost. Only for his customers.
execute unless entity @s[tag=slf.garren_customer] run return 0
scoreboard players enable @s slf.shop
execute if entity @s[tag=slf.trusted_of_garren] run function slf:dialog/note/wares_garren_trusted
execute unless entity @s[tag=slf.trusted_of_garren] run function slf:dialog/note/wares_garren
function slf:shop/garren/repair_price
execute if score #price slf.tmp matches 0 run return 0
function slf:shop/garren/discount
scoreboard players operation @s slf.note3 = #price slf.tmp
function slf:dialog/note/repair_garren
