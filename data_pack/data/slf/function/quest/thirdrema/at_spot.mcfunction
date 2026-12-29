# The Mud Digger has its canyon in this world (slf:spot/set): the quest names it, and nothing is summoned.
function slf:spot/note {id:"digger"}
function slf:dialog/say/thirdrema_start
function slf:dialog/note/thirdrema_place
playsound minecraft:ui.toast.challenge_complete player @s ~ ~ ~ 0.4 1.6
