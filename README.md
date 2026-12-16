# SoniPro English translation

A full English translation of SoniPro for the 3DS.

## Installation

1. Download [SoniPro-English.zip](https://github.com/ItsPoofy/sonipro-translation/releases/latest/download/SoniPro-English.zip).
2. Extract the ZIP to the root of your SD card. Merge the `luma` folders if prompted.
   You should see `code.ips` and `romfs` in `/luma/titles/00040000000FA600/`.
3. Insert the SD card and hold SELECT while turning on the console.
4. Turn on **Enable game patching**, then press START to save and reboot.
5. Launch SoniPro.

## How to build

Install Python 3.12 or later. Choose a folder outside the repository for
your extracted game files and fonts. Arrange the files relative to that folder.

| Path | Contents |
| --- | --- |
| `game/exefs/code.bin` | Decompressed game executable |
| `game/exheader.bin` | Extended header |
| `game/romfs/` | Extracted RomFS |
| `work/fonts/` | `KARNIVOR.ttf` and the five FOT-NewRodin Pro fonts listed below |

Use the filenames `FOT-NewRodin_Pro_L.otf`, `FOT-NewRodin_Pro_M.otf`,
`FOT-NewRodin_Pro_DB.otf`, `FOT-NewRodin_Pro_EB.otf` and
`FOT-NewRodin_Pro_UB.otf`.

Run these commands in PowerShell from the repository root. When prompted,
enter the full path to the folder that contains `game` and `work`.

```powershell
$env:SONIPRO_LOCAL_ROOT = Read-Host "Game and font folder"
python -m pip install -r requirements.txt
python -B -I -X utf8 scripts/build.py
```

The build writes `code.ips` and the `romfs` folder to `work/out/` under
the folder you chose.
