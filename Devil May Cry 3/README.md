# Devil May Cry 3 Special Edition for PS Vita

Unofficial PS Vita port of **Devil May Cry 3: Dante's Awakening — Special Edition** (PC 2006, Steam v1.3.0) 

**No game data is included.**

| | |
|---|---|
| Title ID | `DMCS00003` |
| Version | 1.10 (`01.10`) |
| Status | Hardware-tested on a real PS Vita (PCH-1010, FW 3.65) |
| Download | [`dmc3.vpk`](dmc3.vpk) |

VPK SHA-256: `f219f44e5fd759362b5df723c7ed72252fc01a53a6abd11b45d24dfe4f62db41`

## Requirements

- A PS Vita with HENkaku (Ensō or h-encore). A PS TV was not tested.
- **Enable unsafe homebrew** turned on in Settings > HENkaku Settings. VitaShell warns that it "requests extended permissions" when installing.
- **libshacccg.suprx** (Sony's shader compiler) in `ur0:data/` or `ur0:data/external/`. Extract it with [ShaRKBR33D](https://github.com/Rinnegatamante/ShaRKBR33D) or ShaRKF00D.
- Your own PC copy of **Devil May Cry 3 Special Edition** (Steam v1.3.0).
- About **2 GB** free on `ux0:` (converted movies take ~0.4 GB instead of 2.9 GB).

`kubridge` is **not** required. The eboot requests extended main memory (365 MB, `ATTRIBUTE2=12`).

## Required game data

The port patches and hooks fixed addresses of the Steam v1.3.0 build:

| File | Size | SHA-256 |
|---|---|---|
| `dmc3se.exe` (Steam, packed) | 1,199,616 bytes | `25af2236dd5c187579fc3767d32f89195121026495823bdd50754bbbcfd4c070` |
| `dmc3se.exe` (unpacked, required on Vita) | 34,841,088 bytes | `27a90d4cb98785f4c4669b1a35e283a8e768cd3d00730d74c9d95d96f55c35bf` |

## Installation

1. In Settings > HENkaku Settings, turn on **Enable unsafe homebrew**.
2. Install `libshacccg.suprx` (see Requirements).
3. Install `dmc3.vpk` with VitaShell.
4. Prepare your game files on PC using the included scripts in `tools/` (requires Python 3):
   - **Unpack `dmc3se.exe`** with [`tools/emu_unpack.py`](tools/emu_unpack.py) (`pip install pefile unicorn`) — produces the 34,841,088-byte unpacked executable:
     ```sh
     python tools/emu_unpack.py "path/to/Devil May Cry 3/dmc3se.exe" dmc3se.exe
     ```
   - **Convert the 26 `.mpg` movies to H.264/AAC `.mp4`** with [`tools/prepare_data.py`](tools/prepare_data.py) (requires `ffmpeg`, e.g. `winget install Gyan.FFmpeg` on Windows):
     ```sh
     python tools/prepare_data.py movies "path/to/Devil May Cry 3" vita_out
     ```
   - *(Optional)* **Compress `GData.pak` / `data2/*.pac` (VLZ4)** with [`tools/prepare_data.py`](tools/prepare_data.py) (`pip install lz4`) to save ~45–50% SD space and speed up cold loads:
     ```sh
     python tools/prepare_data.py compress "path/to/vita_data_folder"
     ```
5. Copy the files into `ux0:data/dmc3/` with this exact layout:

   ```text
   ux0:data/dmc3/
   ├── dmc3se.exe        (unpacked, 34,841,088 bytes)
   ├── DMC3SE.ini
   ├── data/
   ├── data2/
   ├── sound/
   ├── mov/              (*.mp4 converted from mov/*.mpg)
   └── mods/             (optional: id100.pac custom HUD, lang/<name>/ translations)
   ```

6. Launch **Devil May Cry 3** from the LiveArea.

Saves (`save0.sav`), optional settings (`vita.ini`), and logs (`log.txt`) are stored in `ux0:data/dmc3/`.

## Optional Mods

### Switch-style HUD (Style Names & Weapon Wheel)

The port already includes a built-in native Style HUD badge for Dante out of the box. If you prefer the Nintendo Switch-style HUD (stylized style names under the health bar and circular weapon frames):

1. Download [**Switch HUD UI Style Names Weapon wheel**](https://www.nexusmods.com/devilmaycry3/mods/29) by `vainiuss1` from Nexus Mods (use the **DMC3SE PC 2006** `id100.pac` file).
2. Copy `id100.pac` to:
   ```text
   ux0:data/dmc3/mods/id100.pac
   ```
3. Launch the game. The Switch-style HUD will be automatically loaded.

### Custom Languages (Fan Translations)

You can add community translations for DMC3SE PC 2006 (such as Brazilian Portuguese, Russian, etc.) without overwriting the 6 built-in languages:

1. Download a DMC3SE PC 2006 translation mod — for example, [**Brazilian Portuguese Fan Translation by GameVício**](https://community.pcgamingwiki.com/files/file/2913-dmc3se-pc-2006-brazilian-portuguese-fan-translation-by-gamevicio/) on PCGamingWiki.
2. Create a folder under `ux0:data/dmc3/mods/lang/<language>/` (for example `ux0:data/dmc3/mods/lang/portugues/`) and copy the translation's loose `.pac` / `.txt` files into it.
3. Launch the game and select the new language in **Options → Language** (it is also auto-selected on boot if your PS Vita OS language matches).


## Controls & Control Types (Options → Control)

The game uses the PS2-style layout (`[JC-U1012F]` in `DMC3SE.ini`) with built-in PlayStation Vita button icons:

| PS Vita | Action |
|---|---|
| Left Stick / Right Stick | Move / Camera |
| `×` / `○` / `□` / `△` | Jump-Confirm / Style-Cancel / Shoot / Melee-Back |
| `L` / `R` | Devil Trigger (`L1`) / Lock-on (`R1`) |
| `START` / `SELECT` | Pause / Taunt |
| **Rear Touchpad (center)** | **Change Target (`L3`)** — tap the center of the rear panel while holding Lock-On (`R`) |
| **`L + R + SELECT`** | Open **DMC3 - Trainer** (cheats menu) |

You can switch between **two control schemes** at any time in **Options → Control** (saved automatically to `ux0:data/dmc3/vita.ini`):

### Type 1 — Nintendo Switch Freestyle *(Default)*
- **`D-Pad` (4-way):** Switches Dante's Styles directly in real time (`↑` Trickster, `↓` Royalguard, `←` Gunslinger / double-tap `←` Doppelganger, `→` Swordmaster / double-tap `→` Quicksilver).
- **Front Touch — Bottom-Left / Bottom-Right:** DMC3's native weapon icons stay semi-transparent on screen — tap **bottom-left** to switch Guns (`L2`) and **bottom-right** to switch Devil Arms (`R2`). *(For Vergil, `D-Pad ← / →` and touching the bottom-right icon both cycle Devil Arms.)*
- **Front Touch — Top-Left / Top-Right:** Tap the **top-left** HUD area (health bar) to open **Items**, and **top-right** to open the **Map**.

### Type 2 — Classic
- **`D-Pad ← / →`:** Switch Gun (`L2`) / Switch Devil Arm (`R2`).
- **`D-Pad ↑ / ↓`:** Open Items / Equip menu.
- **Front Touchscreen:** Tap to switch Dante's Styles in real time.

## DMC3 - Trainer (`L + R + SELECT`)

Press **L + R + SELECT** at any time to open the in-game **DMC3 - Trainer** menu (`D-Pad` to navigate, `×` or `←`/`→` to toggle, `○` or `L + R + SELECT` to close):

- **God Mode** (`OFF` / `ON`) — keeps player HP locked and negates incoming hits.
- **Damage Multiplier** (`1x` / `2x` / `4x`) — scales damage dealt to enemies.
- **Red Orbs Multiplier** (`1x` / `2x` / `4x`) — multiplies Red Orbs gained.
- **Infinite Devil Trigger** (`OFF` / `ON`) — locks Devil Trigger gauge at max.
- **Unlock Vergil** (`OFF` / `ON`) — unlocks playable Vergil in New Game.
- **Unlock Difficulties** (`OFF` / `ON`) — unlocks Easy, Hard, Very Hard, Dante Must Die, Heaven or Hell, Bloody Palace, and Gold mode.
- **Unlock All Skins** (`OFF` / `ON`) — unlocks all Dante & Vergil costumes.
- **Unlock All Styles** (`OFF` / `ON`) — unlocks Quicksilver and Doppelganger.
- **Unlock Gallery** (`OFF` / `ON`) — unlocks all Gallery movies and artwork.

All cheats default to `OFF` / `1x` on boot and can be toggled live without modifying your save file unless you choose to save.

## Troubleshooting

- If you run into a crash or bug, add `logs=1` to `ux0:data/dmc3/vita.ini`, reproduce the issue, and attach `ux0:data/dmc3/log.txt` (includes FPS, VRAM/RAM, and guest memory stats).
- Missing `.mp4` movies are skipped automatically without crashing.

## Credits

- **Capcom**: Devil May Cry 3 Special Edition.
- **Rinnegatamante**: [vitaGL](https://github.com/Rinnegatamante/vitaGL) (LGPL-3.0), [vitaShaRK](https://github.com/Rinnegatamante/vitaShaRK), and ShaRKBR33D.
- **The VitaSDK team.**
- Special thanks to **hblbj** for testing and feedback.

## Legal

This project is not affiliated with or endorsed by Capcom. No commercial game data is included or distributed. Use a legal copy of the game that you own.