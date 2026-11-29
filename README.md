# Glass Keyboard

Transparent on-screen keyboard for Android, built for playing **Cataclysm: DDA on a phone**. Fork of [Hacker's Keyboard](https://github.com/klausw/hackerskeyboard) 1.40.7 (Apache 2.0): full PC-style layout with Ctrl, Alt, Esc, Tab and arrow keys.

**Current build:** `1.40.7-glass3`, `versionCode 1040009`. All CI builds are signed with the checked-in `app/glass-debug.jks`, so new builds install **as updates** over each other. The first install over the old `latest` release still needs a one-time uninstall — that APK was signed with a different debug key.

## Why for CDDA
- The keyboard floats over the game, so the game does not shrink or leave a black strip under the keys.
- Adjustable transparency lets you see the map through the keyboard.
- All keys CDDA needs are on the keyboard: Esc, Tab, Ctrl, Alt, F-keys, arrows.

## Download
[GlassKeyboard.apk (latest)](https://github.com/tarasveresuk1-hue/glass-keyboard/releases/download/latest/GlassKeyboard.apk)

## Setup for CDDA
1. Install the APK and enable it: Settings > System > Keyboard > On-screen keyboard.
2. Open the keyboard settings and turn on "Overlay on top of app".
3. Set opacity to about 40-60%.
4. In CDDA: Options > Graphics, set Software rendering to No.

## New in this version
- **Key label opacity** — separate slider, makes only the letters transparent (background stays as-is).
- **Key label color / color presets** — including **Green monochrome**; instantly recolors fill, outline, labels and hints.
- **UA / CDDA keys** at the bottom row. `UA` toggles English ↔ Ukrainian (Ukrainian must be enabled once in *Input languages*). `CDDA` toggles the gamepad mode.
- **CDDA gesture mode** — drag anywhere on the keyboard in one of 8 directions to move (`y k u / h l / b j n`). A tap without dragging sends `.` (wait in CDDA).
- Gesture sensitivity slider (16–160 px).

## Notes
- Debug-signed build, installs alongside the original Hacker's Keyboard.
- Tested on OnePlus Nord, Android 16. Overlay behavior may differ on other devices.
- Build: clone upstream 1.40.7 into this folder, run `python3 patch.py`, then build the `app` module with Gradle.
