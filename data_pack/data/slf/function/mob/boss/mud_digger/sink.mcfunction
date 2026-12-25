# Runs as the Mud Digger's model when it dives: slides down 3 blocks in 0.4 seconds, until little more than the dorsal fin shows.
# Only the drawing moves: a display that is itself inside the ground is lit as if in the dark, and the fin would be black.
tag @s add slf.low
data merge entity @s {start_interpolation:0,interpolation_duration:8,transformation:{translation:[0f,-1.95f,-1.3f]}}
