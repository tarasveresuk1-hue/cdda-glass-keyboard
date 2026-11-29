# CDDA Glass Keyboard

A transparent full-layout Android keyboard for **Cataclysm: Dark Days Ahead (CDDA) mobile**: on-screen Ctrl / Alt / Esc / Tab / arrows, 8-direction gesture movement and wait-on-tap, with adjustable label opacity, colors and presets. Based on Hacker's Keyboard 1.40.7.

CDDA is a keyboard-heavy roguelike. Stock phone keyboards do not have Ctrl, Esc, Tab or arrow keys, and they cover half of the game screen. CDDA Glass Keyboard gives you the keys the game needs in a compact, transparent layout so you can keep watching the map while you play.

**Based on:** [Hacker's Keyboard](https://github.com/klausw/hackerskeyboard) **1.40.7** (Apache License 2.0). This is a patched community build, not an official Hacker's Keyboard release.

## What this build adds

- **Glass look:** adjustable fill and outline colors, fill/outline opacity, corner radius, border width and popup opacity.
- **Key labels:** separate opacity, color, and letter outline (width, color, opacity) so the text stays readable over the game instead of turning into a dark blur.
- **Label color and color presets:** Default, Green monochrome, Amber, Blue and White. Presets recolor fill, outline, labels and hints together.
- **UA key** — one tap switches between English and Ukrainian. Enable Ukrainian once in the keyboard's *Input languages* settings.
- **CDDA key** — toggles gamepad mode. While it is on, drag anywhere on the keyboard in one of eight directions to move your character (`y k u` / `h l` / `b j n`). A tap without dragging sends `.` (wait in CDDA). A sensitivity slider controls the gesture threshold, **Repeat while holding** continuously repeats the movement at a configurable interval, and the **How 8-direction movement works** button opens a built-in guide.
- **Apply CDDA preset** — one tap sets labels to 0% opacity, all glass layers to 5% and popups to 20% for maximum visibility over the game.
- **Overlay mode** — a floating keyboard window with adjustable size, position and transparency, plus system buttons.
- Upstream features are kept: Ctrl, Alt, Esc, Tab, arrow keys, number row, multiple layouts and physical-keyboard support.

## Download

Get **`cdda-glass-keyboard.apk`** from the [latest release](../../releases/latest). The filename is always the same; it is always the newest build.

- Package: `org.pocketworkstation.pckeyboard.alpha`
- Signing certificate SHA-256: `35:99:B6:CB:1F:40:BE:93:96:C1:6C:C1:5A:DD:CA:43:BF:FE:8F:45:3D:96:1C:86:81:44:5B:91:4B:1F:B3:3F`
- The signing key (`app/glass-debug.jks`) is committed to this public repository for reproducible hobby builds. Do not reuse that key for anything else.
- Language: English is the default UI language. Ukrainian is available in the keyboard settings → **Language**. The **More** button in the setup screen opens this project on GitHub.

## Install and update

1. Download `cdda-glass-keyboard.apk` and allow installation from this source.
2. Enable **CDDA Glass Keyboard** in Settings → System → Languages & input → On-screen keyboard.
3. To update, install the new APK over the old one.

If Android reports a package conflict on the first update, uninstall the old CDDA Glass Keyboard once: the very first public build used a different debug key. All current and future builds use the key above, so later updates install normally.

## How it is built

This repository keeps the upstream sources unmodified and stores the changes in `patch.py`. To build:

1. Clone Hacker's Keyboard **1.40.7** into this folder.
2. Run `python3 patch.py`.
3. Build the `app` module with Gradle 7.6.4 and Android SDK 34 (GitHub Actions does this automatically).

The CI workflow signs every build with the same keystore and verifies the certificate before publishing.

## License

Upstream code: Apache License 2.0. See [README-hackerskeyboard.txt](README-hackerskeyboard.txt) for the original documentation.
