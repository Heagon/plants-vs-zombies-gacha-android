# PvZ Gacha Edition Android v0.60.0 [B.1.13]

This release publishes updated `EN`, `VI`, and `CN-Raw` APKs for MiaoDouzi's **Plants vs. Zombies: Gacha Edition v0.60.0** (`com.MiaoDouzi.PVZ`, `arm64-v8a`), all sharing Heagon's release signing certificate so players can switch editions in place while preserving `save.json`.

## What's Fixed (vs `B.1.11`)

- **Chinese Raw (`CN-Raw`) — `FZKTK SDF` Atlas Expansion (`SNOW-1` Tofu Box Fix):** Expanded `sharedassets1.assets#18832` (`FZKTK SDF`) dynamic atlas from `1024x1024` to `4096x4096` while keeping all original Chinese text, textures, and `global-metadata.dat` (`7,236,184 B`) completely untouched. Resolves missing glyph boxes (`快□□□□□□□吧~`) when giftboxes drop in `SNOW-1` and preserves `文件验证通过，内容未被篡改`.
- **English & Vietnamese — Shop Description Panel (`level11#169`):** Enabled `autoSizing` (`7.0–30.0`) on the Shop description box (`介绍文本`) and tightened the four Shop Special descriptions, eliminating overflow of `Charges owned: 0` into the `$ 1000` price badge on `Zombie Pokéball` and aligning Vietnamese item names (`Cầu Bắt Zombie`, `Cầu Mặt Trời`).
- **English — Survival / Endless Cards (`level2`):** Changed `Lawn:\n` and `Night:\n` to single-line `Lawn: ` / `Night: ` (matching Vietnamese `Sân Cỏ: ` / `Ban Đêm: `), preventing the `g` descender from touching `0`.
- **English & Vietnamese — UI Layout & Typography Polish:**
  - Replaced `U+2212` (`−`) with ASCII `-` in `overrides_en.json` and `overrides_vi.json` and expanded `FZKTK SDF` to `4096x4096`.
  - Fixed Credits (`level4`) parchment margins (`m_margin.z = -225.0`) so long tester lines (`Sunflower_SW`) wrap cleanly inside the scroll.
  - Re-aligned Limited Gacha (`level2`) rules and labels so nothing overlaps `Show HP` / `Hiện Máu`, `Difficulty` / `Độ khó`, or `EASY` / `DỄ`.
  - Scaled Mini-Games (`level2`) caption boxes (`factor=0.68`, `pad_scale=0.91`, `autoSizing 14.0..max`) so all 10 card titles stay inside card borders.
  - Shortened EN Pause (`level1`) difficulty label (`Difficulty:`) so it never collides with `Easy` / `Normal` / `Hard`.
- **Real-Device Verification (Tecno LG8n, Android 12 via Wi-Fi ADB):** Verified Menu, Options, Shop, Almanac (Plants & Zombies), Survival, Mini-Games, Limited Gacha, Credits, Adventure 1-1 combat, `SNOW-1`, and in-place save-preserving overwrite installs across `CN-Raw` → `EN` → `VI` → `CN-Raw` with `0` Unity runtime exceptions.

## Downloads & SHA-256 Checksums

| Edition | APK File | Exact Byte Size | SHA-256 |
| :--- | :--- | ---: | :--- |
| **English (`EN`)** | `PvZ-Gacha-0.60.0-EN-B.1.13.apk` | `162,335,368` | `f668dbd130b3fdc0f12df0773e6e07d1f80d8b823881c11095641e2a9aa99754` |
| **Vietnamese (`VI`)** | `PvZ-Gacha-0.60.0-VI-B.1.13.apk` | `163,154,565` | `7f84fc2a2f44591fe6f174e0a64d863cb3c8238c418969b2fa910294c83c94a1` |
| **Chinese Raw (`CN-Raw`)** | `PvZ-Gacha-0.60.0-CN-Raw-B.1.13.apk` | `158,198,331` | `08fccfc72eed35b46bedb4e768b6887689296ce328af8361ead2dc597046c3e0` |

## Credits & Disclaimer

- **Original Creators:** **MiaoDouzi (喵喵喵豆子)** ([Bilibili](https://space.bilibili.com/167141989)), co-creator **时空go蛙**, artists (`mega阳光菇`, `无忆清为`), Almanac writers (`TAICHILEAF-闪耀繁星`, `平生意`, `小林见过夕`), and all beta testers — full list in [CREDITS.md](https://github.com/Heagon/plants-vs-zombies-gacha-android/blob/main/CREDITS.md).
- **Android Localization & Build Tooling:** **Heagon** (<https://github.com/Heagon>), built with open-source tools (`UnityPy`, `fontTools`, `Pillow`, `NumPy`, `SciPy`, `uber-apk-signer`).
- **Trademark & Non-Commercial Notice:** *Plants vs. Zombies* is a trademark of **PopCap Games, Inc. / Electronic Arts Inc.** This is a 100% free, non-commercial community fan localization and Android repack.
