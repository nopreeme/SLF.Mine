# Admin: makes this world the alpha world (run once, when the world is made: tools/world/pack.py). EXP counts once, the pace the pack is
# meant to have, so that a playtest shows how it really feels (admin/exp_rate changes it). Arriving in Thirdrema ends the alpha.
scoreboard players set #alpha slf.exp_seen 1
function slf:admin/exp_rate {n:1}
# Only our own monsters: no creepers, skeletons or plain zombies
function slf:admin/own_monsters {on:1}
