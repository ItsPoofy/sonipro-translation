# SoniPro English translation

English dialogue, mail, item descriptions, UI labels, and runtime patches for
the Japanese Nintendo 3DS release of SoniPro, title `00040000000FA600`.

## Source layout

| Folder | Contents |
| --- | --- |
| `translations/` | English script blocks, mail bodies, subjects, and scenario titles |
| `scripts/` | Builders, text wrapping, UI translations, image rendering, and ARM patches |
| `docs/STYLE.md` | Character voices, terminology, and translation rules |

Game extracts, fonts, official DLC, models, previews, research, caches, and build
output stay outside this repository. Git ignores everything except the source
file types listed in `.gitignore`.

## Build

Use Python 3.12 or later and install the dependencies:

```powershell
python -m pip install -r requirements.txt
python -B -I -X utf8 scripts/build.py
```

Set SONIPRO_LOCAL_ROOT to your input folder.
The builders require these private inputs:

| Private path | Input |
| --- | --- |
| `game/exefs/code.bin` | Decompressed retail executable |
| `game/exheader.bin` | Retail extended header |
| `game/romfs/` | Extracted retail RomFS |
| `work/fonts/FOT-NewRodin_Pro_{L,M,DB,EB,UB}.otf` | UI label fonts |
| `work/fonts/KARNIVOR.ttf` | UI texture font |

`SONIPRO_FONT_DIR` can override the NewRodin font directory.
Output goes to the private `work/out/` directory. Reports and the extracted
executable-string cache go to private `work/`. Rebuilds include the 64-item DLC
capacity patch. Installation into the emulator is a separate step.

## Edit translations

Dialogue tables use block numbers and English text. A literal `\n` forces a
line break. Original scripts are read from the private game extract.

```powershell
python -B -I -X utf8 scripts/scripttm.py status
python -B -I -X utf8 scripts/scripttm.py show main/01mainN020
python -B -I -X utf8 scripts/scripttm.py build main/01mainN020
```

UI translation dictionaries are `scripts/ui_tl_*.py`. Official DLC translations
are in `scripts/dlc_translations.py`.
