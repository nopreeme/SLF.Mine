# Tomic's dig has its place in this world (slf:spot/set): the quest names it. What he left appears when the player gets there (spot/miner).
function slf:spot/note {id:"miner"}
function slf:dialog/say/miner_start
function slf:dialog/note/miner_site
playsound minecraft:ui.toast.challenge_complete player @s ~ ~ ~ 0.4 1.6
