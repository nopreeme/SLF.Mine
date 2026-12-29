# Once a second, at each inn mark: everybody near who misses health or food rests.
execute as @a[distance=..8,gamemode=!creative,gamemode=!spectator] run function slf:town/inn/check
