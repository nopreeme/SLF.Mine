# Picks the participant (tag slf.spoils) who gets the next named drop: tag slf.spoils_pick. Each drop goes to someone who
# hasn't had one yet; once everyone has, the round starts again (a player alone gets them all).
tag @a remove slf.spoils_pick
execute unless entity @a[tag=slf.spoils,tag=!slf.spoils_got] run tag @a remove slf.spoils_got
tag @r[tag=slf.spoils,tag=!slf.spoils_got] add slf.spoils_pick
tag @a[tag=slf.spoils_pick] add slf.spoils_got
