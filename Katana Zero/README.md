# Katana ZERO for PS Vita

Unofficial PS Vita port of the Android (Netflix) version of **Katana ZERO** (Askiisoft / Devolver Digital).

The port is a dedicated fork of [YoYo Loader](https://github.com/Rinnegatamante/yoyoloader_vita) that runs the game's Android ARM GameMaker YYC binary (`libyoyo.so`) natively on the PS Vita, with local Netflix SDK / cloud-save emulation, PlayStation button prompts, native PS Vita trophies, and extensive native C / vitaGL optimizations. **No game files are included.** You need your own copy of the Android `.apk`.

| | |
|---|---|
| Title ID | `KTNZ00001` |
| Version | 1.0 |
| Status | Tested on a real PS Vita |
| Download | [`katanazero.vpk`](katanazero.vpk) |

VPK SHA-256: `33ede34c6c37f9731b851e75bcb7f40df2dd87a57cbd18151e3dbf6e92992911`

## Requirements

- A PS Vita with HENkaku (Ensō or h-encore). A PS TV was not tested.
- **Enable unsafe homebrew** turned on in Settings > HENkaku Settings. The port is unsafe homebrew because it uses kubridge. VitaShell warns that it "requests extended permissions" when you install it.
- **kubridge** v0.3.1 or later by bythos14 ([releases](https://github.com/bythos14/kubridge/releases)):
  1. Copy `kubridge.skprx` to `ur0:tai/`.
  2. Under `*KERNEL` in `ur0:tai/config.txt`, add the line `ur0:tai/kubridge.skprx`. If you have `ux0:tai/config.txt`, taiHEN uses that file instead, so add the line there.
  3. Reboot.
- **fd_fix** (`fd_fix.skprx`) under `*KERNEL` in your taiHEN `config.txt`. **Do not install `fd_fix.skprx` if you already use `rePatch`.**
- **libshacccg.suprx** (Sony's shader compiler) in `ur0:data/` or `ur0:data/external/`. Extract it with [ShaRKBR33D](https://github.com/Rinnegatamante/ShaRKBR33D) or ShaRKF00D.
- Your own **Android `.apk`** of Katana ZERO, version **1.0.53** (`com.netflix.NGP.KatanaZero`).
- About **460 MB** free on `ux0:` for the APK, unpacked assets, texture cache, and compiled shaders.
- Optional, for trophies: **NoTrpDrm** (see [Trophies](#trophies)).

## The .apk

| | |
|---|---|
| Package ID | `com.netflix.NGP.KatanaZero` |
| Version | 1.0.53 |
| Architecture | `armeabi-v7a` |

The port installs native C fast paths verified against the 1.0.53 `armeabi-v7a` binary:

| File inside the .apk | Size | SHA-256 |
|---|---|---|
| `lib/armeabi-v7a/libyoyo.so` | 79,262,284 bytes | `c0b6b0f4337ee6f63c32cc9e55b98dadff3ad3a167e3b2cea371c048c24ef307` |

## Installation

1. In Settings > HENkaku Settings, turn on **Enable unsafe homebrew**.
2. Install `kubridge.skprx`, `fd_fix.skprx` (skip if using `rePatch`), and `libshacccg.suprx` (see [Requirements](#requirements)) and reboot.
3. Install `katanazero.vpk` with VitaShell.
4. Create the folder `ux0:data/katanazero/`.
5. Copy your Katana ZERO 1.0.53 `.apk` into that folder and rename it to `game.apk`:

   ```
   ux0:data/katanazero/game.apk
   ```

6. Start **Katana ZERO** from the LiveArea.
   - The first start extracts the game files into `ux0:data/katanazero/assets/` (pink progress bar, ~172 MB) and builds the decompressed texture cache in `ux0:data/katanazero/texcache/` (cyan progress bar, ~38 MB), then compiles the shaders into `ux0:data/katanazero/gxp/`.
   - Subsequent starts skip extraction and texture caching and boot straight into the title screen in ~30 seconds. After the first successful start you can delete `game.apk` to free space.

The resulting layout:

```
ux0:data/katanazero/
  libyoyo.so, boot.png       (extracted on first start)
  assets/                    (game.droid, audio groups, Katana*.zero saves)
  texcache/                  (decompressed texture pages)
  gxp/                       (compiled vitaGL shaders)
  cloud_savegame_vita.sav    (local emulation of Netflix cloud saves)
  yyl.cfg                    (optional settings)
```

## Trophies

The port includes **22 native PS Vita trophies**: all 21 achievements present in the Android build of Katana ZERO (using the official Steam `460950` icons) plus a **Platinum**, localized in all **20 PS Vita system languages**. They appear in the Vita's Trophies app and unlock in-game.

A homebrew trophy pack requires Rinnegatamante's **[NoTrpDrm](https://github.com/Rinnegatamante/NoTrpDrm)** plugin (firmware 3.60 and 3.65–3.68):

1. Copy `NoTrpDrm.suprx` to `ur0:tai/`.
2. Under `*main` in `ur0:tai/config.txt` (or `ux0:tai/config.txt` if you have it), add the line `ur0:tai/NoTrpDrm.suprx`.
3. Reboot.

Without NoTrpDrm the game runs normally without trophies. Do not sync homebrew trophies with PSN.


## Performance

- **77 of 139 rooms** run at a smooth **60 fps**.
- The **62 heaviest story rooms** (heavy rain, dense lighting, large combat/particle arenas) automatically lock to a stable **30 fps** with full-speed 60 Hz simulation (`2×` step per frame) so gameplay never slows down.


## Troubleshooting

For any problem, add `debugMode=1` to `ux0:data/katanazero/yyl.cfg`, reproduce the issue, and attach `ux0:data/katanazero/log.txt` to your report.

## Credits

- **Askiisoft / Devolver Digital**: Katana ZERO.
- **Rinnegatamante**: YoYo Loader, vitaGL, vitaShaRK, ShaRKBR33D, and NoTrpDrm.
- **bythos14**: kubridge.
- **TheFloW**: fd_fix.
- **Sean Barrett**: stb_image.
- **The VitaSDK team.**

## Legal

This project is not affiliated with or endorsed by Askiisoft, Devolver Digital, or Netflix. The VPK contains no game code or data. Use a copy of the game that you own.
