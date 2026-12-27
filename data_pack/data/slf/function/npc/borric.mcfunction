# Old Borric, half-drunk and full of stories: Bar Talk. Three stories, then the bartender wants the truth of it.
execute if score @s slf.q.bar matches 0 run return run function slf:npc/borric_offer
execute if score @s slf.q.bar matches 4.. run return run function slf:dialog/say/borric_after
scoreboard players add @s slf.q.bar 1
execute if score @s slf.q.bar matches 2 run function slf:dialog/say/borric_story_1
execute if score @s slf.q.bar matches 3 run function slf:dialog/say/borric_story_2
execute if score @s slf.q.bar matches 4 run function slf:dialog/say/borric_story_3
execute if score @s slf.q.bar matches 4 run function slf:dialog/note/bar_told
