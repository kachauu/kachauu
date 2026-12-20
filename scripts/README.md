# How this profile is built

| To change | Edit | Then |
|---|---|---|
| Any text, in any language | `data/textos.json` | `python scripts/readme.py` |
| Tools and icons | `data/ferramentas.json` and `assets/icons/` | `python scripts/readme.py` |
| Layout | `scripts/readme.py` | `python scripts/readme.py` |

`README.md`, `readme_i18n/`, the buttons, the team picture and the numbers card are generated: do not edit them by hand.

- `scripts/abelha.py USER` draws the bee from the public contribution calendar.
- `scripts/vivos.py` fetches releases, public videos and totals into `data/vivo.json`. If a source fails, its last good data stays.
- `scripts/readme.py --test` checks translations, images and structure. `--links` opens every link.

`Profile update` runs these four times a day and commits only when something changed. `Profile check` runs on every change and checks the links on Mondays.
The videos section appears by itself when the channel has public videos.
Only the Python standard library is used. `linguagens.svg` comes from a separate monthly job.
