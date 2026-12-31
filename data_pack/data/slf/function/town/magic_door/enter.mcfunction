# As a player before the door to Rabituza. Shut (slf:town/magic_door/lock) it lets in only those with the tag slf.rabituza_guest.
execute if data storage slf:world {magic_door_locked:1b} unless entity @s[tag=slf.rabituza_guest] run return run function slf:town/magic_door/shut
function slf:town/magic_door/go with storage slf:world magic_door.rabituza
