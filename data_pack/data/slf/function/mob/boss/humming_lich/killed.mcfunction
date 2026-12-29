# Reward of advancement slf:mob/humming_lich_kill: this player ended the Humming Lich. On top of the level-based EXP: +1500 EXP.
advancement revoke @s only slf:mob/humming_lich_kill
scoreboard players add @s slf.exp 1500
tellraw @a[distance=..64] ["",{"selector":"@s","color":"gold"},{"text":" has silenced the Humming Lich! The road to Eighthold is open.","color":"yellow"}]
