# PvZ Gacha Edition `v0.60.0` — All-in-One Multi-Language (`CN + EN + VI`) · Build `B.1.18`

## Highlights / Điểm nổi bật

- **One Unified APK for All 3 Languages (`Tiếng Việt` · `English` · `简体中文`):** Single **`194.76 MiB` (`204.2 MB`)** APK packing all 3 verified editions (`4096x4096` `FZKTK SDF` atlas fix, `996/996` localized strings, `64` UI textures) with Pure-Java UnityFS v8 delta patching + 0-byte CN symlink.
- **In-Game Options (`选项` / `Setup` / `Tùy Chọn`) 2-Step Language Picker + Confirm/Cancel (`UnityPlayerActivity`):**
  - Removed the draggable floating corner pill — clean unobstructed gameplay HUD.
  - Inside Options, the injected button displays the active language (`语言：简体中文` / `Language: English` / `Ngôn ngữ: Tiếng Việt`) and opens **Popup 1** (3 languages with `✓` on active + Cancel) followed by **Popup 2 (Confirm / Cancel)**.
  - Cancelling returns safely to Options; confirming cleanly triggers `:relaunch` with **zero Android BAL aborts**.
- **100% Save-Safe In-Place Update (`adb install -r`):** Same `com.MiaoDouzi.PVZ`, `versionCode=1`, and unified Release Keystore — keeps `save.json` intact over all prior builds.
- **Hardware QA Verified (`TECNO LG8n`, Android 12):** Verified zero floating pill, Options active-language button, Popup 1, Popup 2 Cancel, and Confirm `CN -> VI` clean `:relaunch` into `BẢN RÚT THẺ` / `Ngôn ngữ: Tiếng Việt`.

## Checksum & File Info

| File | Exact Byte Size | Size | SHA-256 |
| :--- | :---: | :---: | :--- |
| `PvZ-Gacha-0.60.0-CN-EN-VI-B.1.18.apk` | `204,219,765` B | `194.76 MiB` (`204.2 MB`) | `81414bc8c08112bb72a9c8c377e0a7b99c251628965a490e41863ac908a13e22` |

- **Unified Signing Certificate SHA-256:** `0240760843400889e49e0030ea741eace8e6e97d64b47c560d609438943339f2`

## Credits & Copyright Notice / Ghi công & Bản quyền

- **Full Credits & Official Sources:** [`CREDITS.md`](https://github.com/Heagon/plants-vs-zombies-gacha-android/blob/main/CREDITS.md)
- **Original Fan-Game Creators:** **喵喵喵豆子 (MiaoDouzi)** ([Official Bilibili](https://space.bilibili.com/167141989) · [v0.60 Announcement](https://www.bilibili.com/video/BV1KRoGBWECh/)) & **时空go蛙 (Shikong Go Wa)** ([Joint Credit](https://www.bilibili.com/video/BV1FxfUY4EUb/))
- **Android Localization & Multi-Language Packaging:** **Heagon** (<https://github.com/Heagon>)
- **Open-Source Tools:** [UnityPy](https://github.com/K0lb3/UnityPy) · [fontTools](https://github.com/fonttools/fonttools) · [Pillow](https://python-pillow.org/) · [uber-apk-signer](https://github.com/patrickfav/uber-apk-signer)
- **Trademark & Non-Commercial Notice:** *Plants vs. Zombies* is a registered trademark of **PopCap Games, Inc. / Electronic Arts Inc.** (<https://www.ea.com/games/plants-vs-zombies>). This is a **100% free, ad-free, non-commercial** fan localization; all original rights remain with their respective owners.
