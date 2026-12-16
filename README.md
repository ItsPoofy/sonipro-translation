# SoniPro English translation

A full English translation of the Japanese Nintendo 3DS game SoniPro
(title ID `00040000000FA600`).

## Build the translation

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

## Edit the translation

Open the matching dialogue file in [translations](translations/). Keep the
block number at the start of each row and edit the English text after the
tab. Use a literal `\n` to force a line break.

See the [translation guide](docs/STYLE.md) for character voices and terminology.
