# At the middle of the Mud Digger's canyon. It bursts out when someone comes in: 15 seconds after its last death for whoever still has it to beat for
# Path to Thirdrema, 15 minutes for everyone else. With nobody left it goes back into the mud, and is whole again the next time.
scoreboard players add #digger_rest slf.timer 0
execute if entity @e[tag=slf.spot_beast,limit=1] run return run function slf:spot/digger_keep
execute if score #digger_rest slf.timer matches 1.. run scoreboard players remove #digger_rest slf.timer 1
execute if entity @e[tag=slf.mud_digger,limit=1] run return fail
execute if entity @e[tag=slf.digger_part,limit=1] run return fail
execute if score #digger_rest slf.timer matches ..885 if entity @a[gamemode=!creative,gamemode=!spectator,distance=..30,scores={slf.q.thirdrema=1}] run return run function slf:spot/digger_rise
execute if score #digger_rest slf.timer matches 0 if entity @a[gamemode=!creative,gamemode=!spectator,distance=..30] run function slf:spot/digger_rise
