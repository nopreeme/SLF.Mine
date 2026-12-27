# The snake has a lair (slf:world snake): the quest names it, and nothing is summoned.
execute store result score @s slf.note1 run data get storage slf:world snake.x
execute store result score @s slf.note2 run data get storage slf:world snake.z
function slf:dialog/say/guardian_start
function slf:dialog/note/guardian_place
playsound minecraft:ui.toast.challenge_complete player @s ~ ~ ~ 0.4 1.6
