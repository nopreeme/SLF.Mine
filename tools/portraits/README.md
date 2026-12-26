The quest givers' portraits, `<npc id>.png` (ids are the keys of `npcs` in `../dialogs.json`, e.g. `garren.png`).
`python tools/gen_portraits.py` makes them from the characters' own 3D looks in `../npc_looks.py` (add `--sheet out.png`
for an enlarged review sheet). Then run `python tools/gen_dialogs.py`, which scales them for the dialog windows.

To finish one by hand, edit its PNG (96x96 fits exactly) and remove its entry from `BUSTS` in `tools/gen_portraits.py`,
so re-running the script doesn't overwrite it.
