# BINGIE MOD Custom

Personal fork of [BINGIE MOD](https://github.com/AchillesPunks/skin.titan.bingie.mod) (AchillesPunks, Matke) for Kodi 21,
with a Netflix-web-style layout: top menu bar, hero card, landscape rows with badges, Top 10 rows,
an enlarged card with Play / Trailer / + / watched / More, and Kodi profiles. See `CHANGELOG-new-layout.md`.

## Own add-on id

The add-on id is `skin.titan.bingie.mod.custom`, so the Bingie repository can never update over it.
The first time it loads, it takes over the skin settings, menus and widgets of the original
`skin.titan.bingie.mod` in each profile (the original is left untouched) and rebuilds the menus.

## Install from the repository (recommended)

1. Kodi → Settings → File manager → Add source → `https://stephane11.github.io/kodi-mod/` (name it e.g. `kodimod`).
2. Settings → Add-ons → Install from zip file → `kodimod` → `repository.kodimod-x.y.z.zip`
   (allow "Unknown sources" if Kodi asks).
3. Add-ons → Install from repository → Kodi Mod Repository → Look and feel → Skin → BINGIE MOD Custom.
4. Settings → Interface → Skin → BINGIE MOD Custom.

Updates then arrive like any other add-on. An update only replaces the skin's own folder: your skin
settings, menus and widgets live in Kodi's `userdata/addon_data` and are kept; the skin rebuilds its
menu include after each update. The skin needs the Bingie helper add-ons (script.bingie.helper etc.)
from the Bingie repository, which a device already running BINGIE MOD has.

## Publishing a new version

1. Bump `version` in `addon.xml` (and `repo/repository.kodimod/addon.xml` if that changed).
2. `python dev/build_repo.py --publish` (zips to GitHub Releases, refreshes `docs/`).
3. Commit and push. Kodi picks it up at its next repository check (or Add-ons → … → Check for updates).

Zips are stored in GitHub Releases (tag = add-on id) because the skin zip is over GitHub's 100 MB file limit.

## Upstream

`git remote upstream` points at the original skin. Its updates are never applied automatically; to look at them:
`git fetch upstream` and compare / cherry-pick by hand.

## dev/

Scripts used to build parts of the layout (run from anywhere; paths are relative to this folder):

- `gen_topmenu_cards.py` regenerates the cards / Top 10 rows / enlarged card blocks of `xml/IncludesTopMenu.xml`.
- `gen_topmenu_nav.py`, `gen_topmenu_vars.py`: earlier generators for the top bar and variables.
- `make_topmenu_media*.py` draw the PNGs in `media/topmenu/` (numbered in the order they were made;
  a later one may redraw images of an earlier one, so run only the one you need).
- `build_repo.py` builds the add-on zips and the repository files (see above).
- `kodi_es.py` / `shotk.sh` drive a running Kodi through its EventServer (actions, builtins, screenshots).

## Privacy

No keys, accounts or Kodi settings are stored here: Trakt, debrid and API keys live in Kodi's
`userdata/addon_data`, which is outside this folder and ignored by `.gitignore`.
