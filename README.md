# SoniPro English translation

A full translation of SoniPro for the 3DS.

## Build

Use Python 3.12 or later and install the dependencies:

```powershell
python -m pip install -r requirements.txt
python -B -I -X utf8 scripts/build.py
```

location.
The builders require:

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
