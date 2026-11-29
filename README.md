# PvZ Gacha Edition Android APK – English & Việt hóa

Unofficial Plants vs. Zombies: Gacha Edition Android APK downloads in English and Vietnamese (Việt hóa).

<div align="center">

<img src="assets/hero-en.svg" alt="Plants vs. Zombies: Gacha Edition — Android Edition" width="100%"/>

<br/>

<p>
  <a href="README.md"><img src="assets/lang-en-active.svg" alt="English" height="36"/></a>&nbsp;
  <a href="README.vi.md"><img src="assets/lang-vi.svg" alt="Bản Việt Hóa" height="36"/></a>&nbsp;
  <a href="README.cn.md"><img src="assets/lang-cn.svg" alt="简体中文" height="36"/></a>
</p>

<p>
  <a href="https://github.com/Heagon/plants-vs-zombies-gacha-android/releases/tag/v0.60.0-B.0.1"><img src="https://img.shields.io/badge/Game%20Version-v0.60.0-2ea44f?style=flat-square" alt="v0.60.0"/></a>
  <a href="https://github.com/Heagon/plants-vs-zombies-gacha-android/releases/tag/v0.60.0-B.0.1"><img src="https://img.shields.io/badge/Release-B.0.1-8957e5?style=flat-square" alt="Release B.0.1"/></a>
  <img src="https://img.shields.io/badge/Strings-996%20Localized-d29922?style=flat-square" alt="996 Strings"/>
  <img src="https://img.shields.io/badge/Textures-47%20Rebuilt-1f6feb?style=flat-square" alt="47 Textures"/>
  <img src="https://img.shields.io/badge/Arch-ARM64%20(Unity%202022.3)-6e7681?style=flat-square" alt="ARM64"/>
</p>

</div>

---

## Downloads (`v0.60.0-B.0.1`)

All builds preserve package ID `com.MiaoDouzi.PVZ` and share Heagon's unified release certificate, so you can **update in place (`VI` ⇄ `EN` ⇄ `CN-Raw`) without losing save data**.

| Edition | App Name | Package File | Size | Download |
| :--- | :--- | :--- | :---: | :---: |
| **English** | `PvZ Gacha` | `PvZ-Gacha-0.60.0-EN-B.0.1.apk` | `153.09 MiB` | [<img src="assets/btn-dl-en-stable.svg" height="30" alt="Download EN"/>](https://github.com/Heagon/plants-vs-zombies-gacha-android/releases/download/v0.60.0-B.0.1/PvZ-Gacha-0.60.0-EN-B.0.1.apk) |
| **Vietnamese** | `PvZ Rút Thẻ` | `PvZ-Gacha-0.60.0-VI-B.1.10.apk` | `155.52 MiB` | [<img src="assets/btn-dl-vi-stable.svg" height="30" alt="Download VI"/>](https://github.com/Heagon/plants-vs-zombies-gacha-android/releases/download/v0.60.0-B.1.10/PvZ-Gacha-0.60.0-VI-B.1.10.apk) |
| **Chinese Raw** | `抽卡版PVZ` | `PvZ-Gacha-0.60.0-CN-Raw-B.0.1.apk` | `162.96 MiB` | [<img src="assets/btn-dl-cn-stable.svg" height="30" alt="Download CN-Raw"/>](https://github.com/Heagon/plants-vs-zombies-gacha-android/releases/download/v0.60.0-B.0.1/PvZ-Gacha-0.60.0-CN-Raw-B.0.1.apk) |

### Verify Checksums (`SHA-256`)

| File | Exact Byte Size | SHA-256 Checksum |
| :--- | :---: | :--- |
| `PvZ-Gacha-0.60.0-EN-B.0.1.apk` | `160,528,953` | `0f19ac8f6f3313785f9c34da02ae640efe6e18c1c3aa2189d0d46a7b5b8ddfc1` |
| `PvZ-Gacha-0.60.0-VI-B.1.10.apk` | `163,076,744` | `0d4e538800ab5a278b092878d698d2fa2a9c8fb304712f319fa3a79fa38fa378` |
| `PvZ-Gacha-0.60.0-CN-Raw-B.0.1.apk` | `170,875,451` | `51d83263df2f16c5f688d4b2737ea4403d407c7d5ce4aea12cabe0a5c6c2954b` |

---

## Highlights & Engineering Coverage

- **100% Text Localization (`996 / 996` Strings):** Translated every Plant & Zombie Almanac name, stat line, lore flavor quote, shop item, Limited Gacha rule, mini-game mode, difficulty selector, warning modal, and HUD tooltip across both `global-metadata.dat` (`501` unique literals + `119` protected engine/resource/scene keys) and `data.unity3d` (`418` MonoBehaviours / `653` text slots).
- **Complete Typography Overhaul (`5` Fonts, `17` Dynamic `TMP_FontAsset`s):** Injected `304–305` crisp cartoon glyphs (`PvZ2_VH_Bold.ttf`) into all five embedded CJK TrueType fonts (`Unifont`, `scjskft`, `FZKTK`, `FZHTK`, `cezkzdbs`) so every English symbol and all **68 Vietnamese precomposed diacritics** render sharply without missing glyph boxes (`□`).
- **47 Reconstructed UI & Comic SFX Textures:** Cleanly removed baked Chinese lettering using harmonic diffusion and Coons metallic gradient patching, redrawing native-style title logos, gravestone menu buttons, difficulty bars (`EASY` / `NORMAL` / `HARD`), woodsign atlases, drop-rate charts, shop signage, Ready-Set-Plant banners, and comic SFX bursts (`BOOM!!`, `THOOM!`, `POW!!`, `SPUDOW!!`, `SPROING!!`).
- **Real-Device Tested:** Verified on physical `arm64-v8a` Android hardware across splash notice, drop-rate guide, shop, almanac, adventure/IF-A/snow/limited gacha maps, live combat HUD, pause menu, and **in-place save-preserving `VI` → `EN` switch** (`Save verified, integrity intact`).

---

## Screenshots (Real Device Verification)

| Main Menu (`EN`) | Shop (`EN`) | Almanac (`EN`) |
| :---: | :---: | :---: |
| <img src="screenshots/en_01_menu.png" alt="EN Menu" width="280"/> | <img src="screenshots/en_03_shop.png" alt="EN Shop" width="280"/> | <img src="screenshots/en_04_almanac.png" alt="EN Almanac" width="280"/> |
| **Live Battle (`EN`)** | **Pause Menu (`EN`)** | **Vietnamese Menu (`VI`)** |
| <img src="screenshots/en_05_battle.png" alt="EN Battle" width="280"/> | <img src="screenshots/en_06_pause.png" alt="EN Pause" width="280"/> | <img src="screenshots/vi_01_menu.png" alt="VI Menu" width="280"/> |

---

## Documentation

- [Installation, Language Switching & Save Preservation Guide](docs/INSTALL.md)
- [Technical Coverage Audit (`v0.60.0`)](docs/COVERAGE.md)
- [Build Scripts & Localization Source (`tools/`)](tools/README.md)
- [Full Credits & Copyright Disclaimer](CREDITS.md)

---

## Credits & Copyright Notice

- **Original Creators:** **喵喵喵豆子 (MiaoDouzi)** (<https://space.bilibili.com/167141989>) and co-creator **时空go蛙** (<https://search.bilibili.com/all?keyword=%E6%97%B6%E7%A9%BAgo%E8%9B%99>), along with in-game artists (`mega阳光菇`, `无忆清为`), Almanac authors (`TAICHILEAF-闪耀繁星`, `平生意`, `小林见过夕`), and the beta testing team listed in [`CREDITS.md`](CREDITS.md).
- **EN / VI Localization & Packaging:** **Heagon** (<https://github.com/Heagon>), built with open-source tooling (`UnityPy`, `fontTools`, `Pillow`, `NumPy`, `SciPy`, `uber-apk-signer`).
- **Trademark Disclaimer:** *Plants vs. Zombies* is a trademark of **PopCap Games / Electronic Arts**. This project is strictly a **free, non-commercial fan translation** — never pay for APKs anywhere. See [`CREDITS.md`](CREDITS.md) for complete acknowledgments.
