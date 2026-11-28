# PvZ: Gacha Edition (`植物大战僵尸抽卡版`) — Android `v0.60.0-B.0.1`

First bilingual **English (`EN`)**, **Vietnamese (`VI`)**, and unified-signature **Chinese Raw (`CN-Raw`)** Android release of **喵喵喵豆子 (MiaoDouzi)'s `v0.60.0`** build (`com.MiaoDouzi.PVZ`, `arm64-v8a`).

---

## Downloads & SHA-256 Checksums

| Edition | App Label | File | Size | SHA-256 |
| :--- | :--- | :--- | :---: | :--- |
| **Vietnamese** | `PvZ Rút Thẻ` | `PvZ-Gacha-0.60.0-VI-B.0.1.apk` | `160,545,337` (`153.11 MiB`) | `d05d352f197fe0c37d92dc9b7c1a815ad1a6e330caa9a92138ed28920e3dfb9b` |
| **English** | `PvZ Gacha` | `PvZ-Gacha-0.60.0-EN-B.0.1.apk` | `160,528,953` (`153.09 MiB`) | `0f19ac8f6f3313785f9c34da02ae640efe6e18c1c3aa2189d0d46a7b5b8ddfc1` |
| **Chinese Raw** | `抽卡版PVZ` | `PvZ-Gacha-0.60.0-CN-Raw-B.0.1.apk` | `170,875,451` (`162.96 MiB`) | `51d83263df2f16c5f688d4b2737ea4403d407c7d5ce4aea12cabe0a5c6c2954b` |

---

## What Changed in `B.0.1`

- **Complete EN & VI Localization (`996 / 996` Strings):**
  - Rebuilt `global-metadata.dat` (`501` unique UI/gameplay literals translated, `119` scene/`Resources.Load`/GameObject/ICU calendar keys safely preserved).
  - Binary-spliced `data.unity3d` (`418` MonoBehaviours / `653` text slots across `CardClick`, `TMPro.TextMeshProUGUI`, `TMPro.TextMeshPro`, `tips`).
  - Localized Android launcher labels via `resources.arsc` (`PvZ Rút Thẻ` for VI, `PvZ Gacha` for EN).
- **Vietnamese & Cartoon Font Injection (`5` Fonts):**
  - Injected `304–305` `PvZ2_VH_Bold.ttf` glyphs (`U+0020..U+024F`, `U+1EA0..U+1EFF`, typographic symbols) into all 5 CJK fonts (`Unifont`, `scjskft`, `FZKTK`, `FZHTK`, `cezkzdbs`) serving 17 Dynamic `TMP_FontAsset` instances.
- **47 Reconstructed UI & Comic SFX Textures:**
  - Localized splash notice cards, main title badges (`GACHA ED.` / `BẢN RÚT THẺ`), gravestone buttons, woodsign atlases, drop-rate chart (`15% / 0% / 40% / 25% / 15% / 4.5% / 0.5%`), difficulty bars (`EASY`/`NORMAL`/`HARD`, `DỄ`/`BÌNH THƯỜNG`/`KHÓ`), snow map badge, shop & almanac UI, wave banners, and comic SFX bursts.
- **On-Device Polish & Save-Preserving Language Switching:**
  - Verified in-place `VI -> EN` upgrade (`adb install -r`) preserving 100% save state and game difficulty (`Save verified, integrity intact`).
  - Refined vase button spacing (`Tùy Chọn` / `Ghi Công` / `Thoát` & `Setup` / `Team` / `Quit`), single-line stage headers (`Màn IF-A - 1..3`, `Adv. - 1..5`), Limited Gacha rule padding, and Pause/Battle buttons (`Tăng Tốc`, `Nhạc`/`Tiếng`, `Tiếp Tục`).

---

## Credits & Copyright Notice

- **Original Creators:** **喵喵喵豆子 (MiaoDouzi)** (<https://space.bilibili.com/167141989>) & co-creator **时空go蛙** (<https://search.bilibili.com/all?keyword=%E6%97%B6%E7%A9%BAgo%E8%9B%99>), along with artists `mega阳光菇`, `无忆清为`, Almanac authors `TAICHILEAF-闪耀繁星`, `平生意`, `小林见过夕`, and beta testers credited in [`CREDITS.md`](https://github.com/Heagon/pvz-gacha-android/blob/main/CREDITS.md).
- **Localization & Release Build:** **Heagon** (<https://github.com/Heagon>) using open-source tools (`UnityPy`, `fontTools`, `Pillow`, `NumPy`, `SciPy`, `uber-apk-signer`).
- **Disclaimer:** *Plants vs. Zombies* is a trademark of **PopCap Games / Electronic Arts**. Free, non-commercial fan localization with zero ads or paywalls.
