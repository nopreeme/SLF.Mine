Put NPC portraits here as `<npc id>.png` (ids are the keys of `npcs` in `../dialogs.json`, e.g. `garren.png`).
Any size; they're scaled to 48x48 for the dialog windows. Then run `python tools/gen_dialogs.py`.

The current ones are drawn by `python tools/gen_portraits.py` (anime-style pixel busts in the Holo frame; add
`--sheet out.png` for an enlarged review sheet). To finish one by hand, edit its PNG and remove its entry from
`PORTRAITS` in `tools/gen_portraits.py`, so re-running the script doesn't overwrite it.
