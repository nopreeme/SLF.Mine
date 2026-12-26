# Reward of advancement slf:npc/talk: this player right-clicked an SLF NPC (or the click area around one). That one answers.
advancement revoke @s only slf:npc/talk
execute as @e[type=minecraft:interaction,tag=slf.npc_touch,distance=..8] if data entity @s interaction at @s run function slf:npc/touched
function slf:npc/talk_nearest
