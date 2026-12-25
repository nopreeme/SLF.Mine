# Runs as the Mud Digger's model when it bursts out: back up onto its feet (the height in body.mcfunction) in 0.15 seconds.
tag @s remove slf.low
data merge entity @s {start_interpolation:0,interpolation_duration:3,transformation:{translation:[0f,1.05f,-1.3f]}}
