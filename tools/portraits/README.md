The quest givers' portraits for the talk box, `<npc id>.png` (ids are the keys of `npcs` in `../dialogs.json`, e.g. `garren.png`).
`python tools/gen_portraits.py` makes them from the characters' own 3D looks in `../npc_looks.py` and, for the rabbits,
`../ref_models` (add `--sheet out.png` for an enlarged review sheet). Then run `python tools/gen_dialogs.py`; the frame around
them is drawn there.

To finish one by hand, edit its PNG (40x52, one pixel each) and remove its entry from `BUSTS` in `tools/gen_portraits.py`,
so re-running the script doesn't overwrite it.
