# PvZ Gacha Edition v0.60.0 — All-in-One Multi-Language (`CN + EN + VI`) · Build `B.1.14`

## Highlights / Điểm nổi bật

- **One APK for All 3 Languages (`Tiếng Việt` · `English` · `简体中文`):** Merges all three verified `B.1.13` editions (including the `4096x4096` `FZKTK SDF` atlas fix, `U+2212` fix, Shop/Credits/Mini-Games layout polish, and 64 localized UI textures) into a single **`194.10 MB`** APK (+43.23 MB over CN-Raw, saving ~267 MB compared to 3 separate APKs).
- **Pure-Java UnityFS v8 Delta Engine + Official Unity OBB Mounting:**
  - **简体中文 (CN):** Instant launch using a 0-byte POSIX symlink to the base APK — zero extra storage.
  - **Tiếng Việt (VI) & English (EN):** Patches `data.unity3d` and `global-metadata.dat` in ~5 seconds on first launch (bit-exact SHA-256 verified), caches locally, and opens instantly on subsequent launches.
  - Built-in dark-themed Language Picker + draggable translucent corner pill (`VI` / `EN` / `中文`) to switch languages anytime with clean process restart.
- **100% Save-Safe In-Place Update:** Same package ID (`com.MiaoDouzi.PVZ`), `versionCode=1`, and unified Release Keystore — install directly over `B.1.13` (`EN`, `VI`, or `CN-Raw`) without losing `save.json`.
- **Real-Device Verified (TECNO LG8n · Android 12):** Full `VI ↔ EN ↔ CN` round-trip, Snow stage & UI verification, `zipalign -p 4` & v2/v3 signature verified, 0 crashes.

## Checksum & File Info

| File | Size | SHA-256 |
| :--- | ---: | :--- |
| `PvZ-Gacha-0.60.0-CN-EN-VI-B.1.14.apk` | `203,525,772` B (`194.10 MB`) | `bbda1d728c220c3cf2acf93604cca9f5ba9a2a1c9529c19e8da0abde0a5c5dda` |

- **Unified Signing Certificate SHA-256:** `0240760843400889e49e0030ea741eace8e6e97d64b47c560d609438943339f2`

## Credits & Copyright Notice / Ghi công & Bản quyền

- **Full Credits & Official Sources:** [`CREDITS.md`](https://github.com/Heagon/plants-vs-zombies-gacha-android/blob/main/CREDITS.md)
- **Original Fan-Game Creators:** **喵喵喵豆子 (MiaoDouzi)** ([Official Bilibili](https://space.bilibili.com/167141989) · [v0.60 Announcement](https://www.bilibili.com/video/BV1KRoGBWECh/)) & **时空go蛙 (Shikong Go Wa)** ([Joint Credit](https://www.bilibili.com/video/BV1FxfUY4EUb/))
- **Android Localization & Multi-Language Packaging:** **Heagon** ([GitHub](https://github.com/Heagon))
- **Open-Source Tools:** [UnityPy](https://github.com/K0lb3/UnityPy) · [fontTools](https://github.com/fonttools/fonttools) · [Pillow](https://python-pillow.org/) · [uber-apk-signer](https://github.com/patrickfav/uber-apk-signer)
- **Trademark & Non-Commercial Notice:** *Plants vs. Zombies* is a registered trademark of **PopCap Games, Inc. / Electronic Arts Inc.** (<https://www.ea.com/games/plants-vs-zombies>). This is a **100% free, ad-free, non-commercial** fan localization; all original rights remain with their respective owners.
