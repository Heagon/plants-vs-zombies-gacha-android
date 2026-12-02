# PvZ Gacha Edition Android APK – English & Việt hóa

Unofficial Plants vs. Zombies: Gacha Edition Android APK downloads in English and Vietnamese (Việt hóa).

[Download APK](#downloads) · [Install guide](docs/INSTALL.md) · [Tiếng Việt](README.vi.md) · [Credits & original sources](CREDITS.md#original-sources) · [Build history](CHANGELOG.md) · [All five PvZ games](https://heagon.github.io/plants-vs-zombies-fusion-android/?lang=en)

<div align="center">

<img src="assets/hero-en.svg" alt="Plants vs. Zombies: Gacha Edition — Android Edition" width="100%"/>

<br/>

<p>
  <a href="README.md"><img src="assets/lang-en-active.svg" alt="English" height="36"/></a>&nbsp;
  <a href="README.vi.md"><img src="assets/lang-vi.svg" alt="Bản Việt Hóa" height="36"/></a>&nbsp;
  <a href="README.cn.md"><img src="assets/lang-cn.svg" alt="简体中文" height="36"/></a>
</p>

<p>
  <a href="https://github.com/Heagon/plants-vs-zombies-gacha-android/releases/tag/v0.60.0-B.1.13"><img src="https://img.shields.io/badge/Game%20Version-v0.60.0-2ea44f?style=flat-square" alt="v0.60.0"/></a>
  <a href="https://github.com/Heagon/plants-vs-zombies-gacha-android/releases/tag/v0.60.0-B.1.13"><img src="https://img.shields.io/badge/Release-B.1.13-8957e5?style=flat-square" alt="Release B.1.13"/></a>
  <img src="https://img.shields.io/badge/Strings-996%20Localized-d29922?style=flat-square" alt="996 Strings"/>
  <img src="https://img.shields.io/badge/Textures-64%20Rebuilt-1f6feb?style=flat-square" alt="64 Textures"/>
  <img src="https://img.shields.io/badge/Arch-ARM64%20(Unity%202022.3)-6e7681?style=flat-square" alt="ARM64"/>
</p>

</div>

---

<a id="downloads"></a>
## APK Downloads

The B.1.13 release contains all three APKs (`EN`, `VI`, and `CN-Raw`). The `CN-Raw` build keeps all original Chinese text, textures, and `global-metadata.dat` untouched while expanding the `FZKTK SDF` dynamic font atlas (`1024x1024` → `4096x4096`) to fix missing glyph boxes (`□`) in `SNOW-1`.

Back up your save before switching builds, and keep the current app installed. The three APKs share the same package ID, signing certificate, and Android `versionCode` (`1`). Real-device overwrite testing verified `save.json` preservation across `CN-Raw` → `EN` → `VI` → `CN-Raw`. See the [in-place update guide](docs/INSTALL.md#3-updating-in-place-and-keeping-your-save).

| Edition | App Name | Package File | Size | Download |
| :--- | :--- | :--- | :---: | :---: |
| **English** · `B.1.13` | `PvZ Gacha` | `PvZ-Gacha-0.60.0-EN-B.1.13.apk` | `154.82 MiB` | [<img src="assets/btn-dl-en-stable.svg" height="30" alt="Download EN"/>](https://github.com/Heagon/plants-vs-zombies-gacha-android/releases/download/v0.60.0-B.1.13/PvZ-Gacha-0.60.0-EN-B.1.13.apk) |
| **Vietnamese** · `B.1.13` | `PvZ Rút Thẻ` | `PvZ-Gacha-0.60.0-VI-B.1.13.apk` | `155.60 MiB` | [<img src="assets/btn-dl-vi-stable.svg" height="30" alt="Download VI"/>](https://github.com/Heagon/plants-vs-zombies-gacha-android/releases/download/v0.60.0-B.1.13/PvZ-Gacha-0.60.0-VI-B.1.13.apk) |
| **Chinese Raw** · `B.1.13` | `抽卡版PVZ` | `PvZ-Gacha-0.60.0-CN-Raw-B.1.13.apk` | `150.87 MiB` | [<img src="assets/btn-dl-cn-stable.svg" height="30" alt="Download CN-Raw"/>](https://github.com/Heagon/plants-vs-zombies-gacha-android/releases/download/v0.60.0-B.1.13/PvZ-Gacha-0.60.0-CN-Raw-B.1.13.apk) |

### Verify Checksums (`SHA-256`)

| File | Exact Byte Size | SHA-256 Checksum |
| :--- | :---: | :--- |
| `PvZ-Gacha-0.60.0-EN-B.1.13.apk` | `162,335,368` | `f668dbd130b3fdc0f12df0773e6e07d1f80d8b823881c11095641e2a9aa99754` |
| `PvZ-Gacha-0.60.0-VI-B.1.13.apk` | `163,154,565` | `7f84fc2a2f44591fe6f174e0a64d863cb3c8238c418969b2fa910294c83c94a1` |
| `PvZ-Gacha-0.60.0-CN-Raw-B.1.13.apk` | `158,198,331` | `08fccfc72eed35b46bedb4e768b6887689296ce328af8361ead2dc597046c3e0` |

---

## Highlights & Engineering Coverage

- **100% Text Localization (`996 / 996` Strings):** Translated every Plant & Zombie Almanac name, stat line, lore flavor quote, shop item, Limited Gacha rule, mini-game mode, difficulty selector, warning modal, and HUD tooltip across both `global-metadata.dat` (`501` unique literals + `119` protected engine/resource/scene keys) and `data.unity3d` (`418` MonoBehaviours / `653` text slots).
- **Complete Typography Overhaul (`5` Fonts, `17` Dynamic `TMP_FontAsset`s):** Injected `304–305` crisp cartoon glyphs (`PvZ2_VH_Bold.ttf`) into all five embedded CJK TrueType fonts (`Unifont`, `scjskft`, `FZKTK`, `FZHTK`, `cezkzdbs`) so every English symbol and all **68 Vietnamese precomposed diacritics** render sharply without missing glyph boxes (`□`).
- **64 UI and Comic SFX texture inputs** cover the title logo, menu buttons, difficulty bars, drop-rate charts, shop signs, seed packets, and battle effects. The English edition retains the original English artwork for Snow and Shop.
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
