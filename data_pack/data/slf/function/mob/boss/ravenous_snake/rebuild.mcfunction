# A snake summoned before the pack's new models: throw its old parts away and give it the new ones.
kill @e[tag=slf.snake_part]
execute as @e[tag=slf.snake,limit=1] at @s run function slf:mob/boss/ravenous_snake/body
