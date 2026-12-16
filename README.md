# SoniPro English translation

A full English translation of SoniPro for the 3DS.

## Install the translation

Close SoniPro and back up any existing mods. Use `code.ips` and the `romfs`
folder from [the build output](#build-the-translation).

### Azahar

1. Right-click SoniPro in the game list and select **Open Mods Location**.
2. Copy the `romfs` folder directly into the folder that opens.
3. Create an `exefs` folder alongside `romfs` if needed. Copy `code.ips` into `exefs`.
4. Launch SoniPro.

### Nintendo 3DS with Luma3DS

1. On the SD card, create `/luma/titles/00040000000FA600/` if it doesn't exist.
2. Copy `code.ips` and the `romfs` folder directly into `00040000000FA600`.
3. Insert the SD card and hold SELECT while turning on the console.
4. Turn on **Enable game patching**, then press START to save and reboot.
5. Launch SoniPro.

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
