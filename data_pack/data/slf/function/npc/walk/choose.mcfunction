# {last}: the number of the last choice
data modify storage slf:walk at.n set value 0
$execute unless data storage slf:walk {at:{last:0}} store result storage slf:walk at.n int 1 run random value 0..$(last)
function slf:npc/walk/chosen with storage slf:walk at
