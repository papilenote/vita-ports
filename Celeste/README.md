# Celeste for PS Vita

Unofficial PS Vita port of the PC version of **Celeste** (Maddy Makes Games / Extremely OK Games).


| | |
|---|---|
| Title ID | `CLST00001` |
| Version | 1.0 |
| Status | Tested on a real PS Vita and on Vita3K |
| Download | [`celeste.vpk`](celeste.vpk) and [`celeste-data.zip`](celeste-data.zip) (the data package) |

VPK SHA-256: `87c7d8241723a5583dcf58f90967f42ebfb2d85c2f95df60c07d2c37025dbc50`

celeste-data.zip SHA-256: `b38be0bc2b40244aaeecb1d2d624a54af42ed0bf29c34352248b77b5b9d3c952`

## Requirements

- A PS Vita with HENkaku (Ensō or h-encore). A PS TV was not tested.
- **Enable unsafe homebrew** turned on in Settings > HENkaku Settings. The port is unsafe homebrew because it uses kubridge. VitaShell warns that it "requests extended permissions" when you install it.
- **kubridge** v0.3.1 or later by bythos14 ([releases](https://github.com/bythos14/kubridge/releases)):
  1. Copy `kubridge.skprx` to `ur0:tai/`.
  2. Under `*KERNEL` in `ur0:tai/config.txt`, add the line `ur0:tai/kubridge.skprx`. If you have `ux0:tai/config.txt`, taiHEN uses that file instead, so add the line there.
  3. Reboot.
- **libshacccg.suprx** (Sony's shader compiler) in `ur0:data/` or `ur0:data/external/`. Extract it with [ShaRKBR33D](https://github.com/Rinnegatamante/ShaRKBR33D) or ShaRKF00D.
- **Celeste for PC, version 1.4.0.0** (the current Steam version). Only its `Content` folder is used (1.1 GB).
- **FMOD Studio API 1.10.14 for Android** (see [FMOD](#fmod)). It must be exactly 1.10.14.
- **`celeste-data.zip`**, the port's data package (see [The data package](#the-data-package)).
- About 1.3 GB free on `ux0:`.
- Optional, for trophies: **NoTrpDrm** (see [Trophies](#trophies)).

## The data package

`celeste-data.zip` holds the folder `celeste/`, which goes to `ux0:data/celeste/`:

| Path | What it is |
|---|---|
| `lib/` | Mono's runtime for Android (`libmonosgen-2.0.so`, `libSystem.Native.so`, `libmono-component-marshal-ilgen.so`) |
| `mono/` | .NET's class libraries |
| `app/` | `Celeste.exe` and `FNA.dll` changed to run on the Vita, `CelesteVita.dll` (the port's own code), their ahead-of-time compiled ARM images (`.so`) and the other assemblies the game loads |
| `cache.pak` | The game's textures, converted ahead of time for the Vita's GPU |
| `conf.ini` | The port's options (see [Options](#options)) |

It does not hold the game's `Content` folder (graphics, sounds, maps, text) nor FMOD's libraries: you copy those yourself.

## FMOD

Celeste's sound banks need FMOD Studio 1.10. The port uses the Android ARM libraries of **FMOD Studio API 1.10.14**:

1. Create a free account on [fmod.com](https://www.fmod.com/), then go to Download > FMOD Engine, open the older versions and download **1.10.14** for **Android** (`fmodstudioapi11014android.tar.gz`).
2. From that archive, take these two files:

| File in the archive | Size | SHA-256 |
|---|---|---|
| `api/lowlevel/lib/armeabi-v7a/libfmod.so` | 947,996 bytes | `d76833a203e7cfa0aa8d89c36b216bbb961ca10a79fd29928096169c39dbf20e` |
| `api/studio/lib/armeabi-v7a/libfmodstudio.so` | 681,508 bytes | `84140510bed03dff8d6b1685d5ca073990d549937c12078ed5df9b7d7301ab87` |

Use `libfmod.so` and `libfmodstudio.so`, not the `L` versions (`libfmodL.so`, `libfmodstudioL.so`), and only from `armeabi-v7a`.

## Installation

1. In Settings > HENkaku Settings, turn on **Enable unsafe homebrew**.
2. Install kubridge and libshacccg.suprx (see Requirements) and reboot.
3. Install `celeste.vpk` with VitaShell.
4. Extract `celeste-data.zip` to `ux0:data/`, so that you get `ux0:data/celeste/lib`, `mono`, `app`, `cache.pak` and `conf.ini`.
5. Copy the `Content` folder of your PC copy into `ux0:data/celeste/app/`. On Steam, right-click Celeste > Manage > Browse local files to find it.
6. Copy `libfmod.so` and `libfmodstudio.so` (see [FMOD](#fmod)) into `ux0:data/celeste/lib/`.
7. Start **Celeste** from the LiveArea.

The result:

```
ux0:data/celeste/
  cache.pak
  conf.ini
  app/Celeste.exe, FNA.dll, CelesteVita.dll, ... (from celeste-data.zip)
  app/Content/Dialog, Effects, FMOD, Graphics, Maps, ... (from your PC copy)
  lib/libmonosgen-2.0.so, ... (from celeste-data.zip)
  lib/libfmod.so, libfmodstudio.so (from FMOD)
  mono/System.Private.CoreLib.dll, ... (from celeste-data.zip)
```

Loading takes about 20 seconds at each start. The first time a shader is used it is compiled, which can cause a short pause; the compiled shaders are kept in `ux0:data/celeste/shader_cache/`, so later starts do not pause there. Saves go to `ux0:data/celeste/save/`.


## Trophies

The port has 33 trophies: Steam's 32 achievements (their names, descriptions and icons, in 12 languages) and a platinum. They show in the Vita's Trophies app and pop up in game.

A homebrew trophy pack needs Rinnegatamante's **[NoTrpDrm](https://github.com/Rinnegatamante/NoTrpDrm)** plugin (firmware 3.60 and 3.65 to 3.68):

1. Copy `NoTrpDrm.suprx` to `ur0:tai/`.
2. Under `*main` in `ur0:tai/config.txt` (or `ux0:tai/config.txt` if you have it), add the line `ur0:tai/NoTrpDrm.suprx`.
3. Reboot.

Without NoTrpDrm the game runs as usual, without trophies. Do not sync these trophies with PSN.

## Options

`ux0:data/celeste/conf.ini` holds the port's options, one `name=value` per line. If the file is missing, the port creates it.

| Option | Default | What it does |
|---|---|---|
| `roomname` | `0` | `1` shows the chapter, side and room (for example `10A j-16`) in the top right corner. Useful to report a problem in a room. |
| `farewellcut` | `1` | `0` turns off Farewell's reduced effects (see [Performance](#performance)): Farewell looks as on PC but runs slower. |
| `trophies` | `1` | `0` turns trophies off. |

## Performance

Most of the game runs at or near 60 fps. The heaviest rooms drop to about 45-55 fps: Reflection's lake, and the rooms with hundreds of crystal spinners near the end of Farewell. The game never runs in slow motion: when a frame takes longer, the game catches up.

Chapter 9 (Farewell) is the heaviest part of the game, so some of its visual effects are reduced there (only there; `farewellcut=0` restores them):

- The background is held still during play (it moves again in cutscenes and room transitions).
- No lighting halo and no bloom.
- Decorations and floating rocks do not animate.
- The crystal spinners keep a still rainbow, without their dark outline and without the crystals between them. A destroyed spinner bursts into fewer shards.
- The electric barriers show their outer electricity only, without the big bolts inside.
- The rain and the stardust are hidden, except in rooms with wind, where the stardust shows the wind's direction.

None of this changes the gameplay: every hazard, collider, platform and the wind work as on PC.

## Known issues and limitations

- The audio is mixed at 32 kHz, with up to 10 sounds at once.
- Mods (Everest) are not supported.

## Troubleshooting

For any problem, open an issue and attach `ux0:data/celeste/log.txt`. It is written at every start and covers the current run (the run before is kept in `log_prev.txt`), so copy it right after the problem happens. With `roomname=1` in `conf.ini` you can tell which room it was.

## Credits

- **Maddy Makes Games / Extremely OK Games**: Celeste.
- **Ethan Lee and the FNA contributors**: FNA, FNA3D and MojoShader.
- **Microsoft and the .NET Foundation**: the Mono runtime and the .NET class libraries.
- **Firelight Technologies**: FMOD Studio (not included).
- **The SDL team**: SDL2.
- **Rinnegatamante**: vitaGL, vitaShaRK, ShaRKBR33D and NoTrpDrm.
- **bythos14**: kubridge.
- **BelmanteGu**: CelesteAndroid, which showed Celeste running on Mono for Android.
- **The VitaSDK team.**

## Legal

This project is not affiliated with or endorsed by Maddy Makes Games, Extremely OK Games or Firelight Technologies. The VPK holds no game code or data. `celeste-data.zip` holds the port's runtime, the port's own code, and copies of the game's `Celeste.exe` and `FNA.dll` changed to run on the Vita, with a texture cache made from the game's graphics; the game's content (graphics, sounds, maps and text) is not included. Use a copy of the game that you own.