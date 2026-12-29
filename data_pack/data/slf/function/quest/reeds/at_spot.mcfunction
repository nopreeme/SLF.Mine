# The Redcaps' camp has its place in this world (slf:spot/set): the patrol meets there, and the first wave comes when the player does (spot/redcaps).
scoreboard players set @s slf.q.reeds 3
scoreboard players set @s slf.q.wave 1
function slf:spot/note {id:"redcaps"}
function slf:dialog/say/patrol_start
function slf:dialog/note/reeds_camp
playsound minecraft:ui.toast.challenge_complete player @s ~ ~ ~ 0.4 1.6
