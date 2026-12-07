# PrimePlugin  -  plugin store for BombSquad (API 9)

Made by **ByDafuqBoom7**  -  Discord (CRX SQUAD): https://discord.gg/TQg2jf2H3

## Layout
```
PrimePlugin.py            the store (copy this one into the game's mods folder)
index.json                release info of the store (versions + md5)
CHANGELOG.md
plugins/
  utilities.json          list + versions + md5 of every mod in utilities/
  maps.json               same for maps/
  minigames.json          same for minigames/
  utilities/              tools, commands, chat, ranks ...
  maps/                   custom maps
  minigames/              custom game modes
tools/update_repo.py      fills the json files for you
```
Three sections only: **Utilities**, **Maps**, **Minigames**.

## Use it
1. Upload this whole folder to your own GitHub repository (public).
2. Put `PrimePlugin.py` in the game's `mods` folder and enable it.
3. Settings -> the dark square with the white heart -> **SOURCE** ->
   type `your-name/your-repo` -> **SAVE + LOAD**.

## Add a mod
1. Copy the `.py` file into `plugins/utilities/`, `plugins/maps/` or
   `plugins/minigames/`  (file name: letters, digits and `_` only).
2. Put a line  `VERSION = '1.0'`  near the top of the file.
3. Run `python tools/update_repo.py`  (needs only Python) - it adds the mod
   to the json file and writes its md5.  Then open `plugins/<section>.json`
   and edit the `description` / `authors` of the new entry.
   (No computer? Edit the json by hand: copy an existing block, change the
   key to the file name without `.py`, and set the version + md5.)
4. Upload / commit the changed files.

## Update a mod
Change the file, **raise `VERSION`**, run `tools/update_repo.py`, commit.
Players get an **UPDATE** badge + a message inside the game.
The same works for `PrimePlugin.py` itself (Settings -> UPDATE STORE).

## What the json looks like
```json
"MyMod": {
  "name": "My Mod",
  "description": "what it does",
  "authors": [{"name": "ByDafuqBoom7"}],
  "versions": {"1.0": {"api_version": 9, "released_on": "06-12-2026",
                       "md5sum": "..."}},
  "downloads": 0
}
```
`downloads` (optional) feeds the DOWNLOADS sort, `changelog` (optional,
inside a version) is shown in INFO.
