# The farmer, while The Missing Herd is on.
execute if score @s slf.q.daughter matches 1 if score @s slf.q.cows matches 3.. run return run function slf:quest/turn_in/herd
execute if score @s slf.q.daughter matches 1 run return run function slf:dialog/say/herd_wait_safe
function slf:dialog/say/herd_wait
