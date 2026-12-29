# Admin: makes this world the alpha world (run once, when the world is made: tools/world/pack.py). EXP counts 15 times, so that the quests and a
# normal amount of fighting reach the levels the road asks for: about 10 at the Ravenous Snake, about 20 at the Mud Digger. Arriving in Thirdrema ends the alpha.
scoreboard players set #alpha slf.exp_seen 1
function slf:admin/exp_rate {n:15}
# Only our own monsters: no creepers, skeletons or plain zombies
function slf:admin/own_monsters {on:1}
