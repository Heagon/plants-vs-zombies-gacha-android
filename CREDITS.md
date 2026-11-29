# Credits & Copyright Notice / Ghi Công Tác Giả & Bản Quyền

---

<a id="original-sources"></a>
## Nguồn chính chủ / Original sources / 原作者与来源

- [喵喵喵豆子 (MiaoDouzi) · PvZ Gacha Edition](https://space.bilibili.com/167141989)
- [PvZ Gacha 0.60 · bài đăng của tác giả / Creator’s 0.60 announcement](https://www.bilibili.com/video/BV1KRoGBWECh/)
- [喵喵喵豆子 & 时空go蛙 · bài đăng chung / Joint creator credit](https://www.bilibili.com/video/BV1FxfUY4EUb/)
- [Plants vs. Zombies · EA / PopCap](https://www.ea.com/games/plants-vs-zombies)
- [Heagon · bản dịch và đóng gói Android / Android localization and packaging](https://github.com/Heagon)

**Nguồn font / Font provenance.** The original game credits and named contributors are listed below. The source and redistribution terms for the specific community font `PvZ2_VH_Bold.ttf` have yet to be verified. Nguồn và quyền phân phối lại của tệp font cộng đồng này chưa được xác minh.

### Quyền sử dụng / Rights and permissions / 权利与许可

Đây là bản Việt hóa và Anh hóa Android do cộng đồng thực hiện. Quyền đối với thương hiệu, tài nguyên trò chơi, nội dung do nhóm làm game bổ sung và các thành phần bên thứ ba thuộc các chủ thể tương ứng. Dẫn nguồn và phát hành miễn phí không thay thế quyền phân phối lại tệp APK hoặc tài nguyên. Nếu cần đính chính ghi công hoặc báo vấn đề về quyền, vui lòng [liên hệ qua GitHub Issues](https://github.com/Heagon/plants-vs-zombies-gacha-android/issues).

This is an unofficial Android fan localization. Game assets, trademarks and third-party materials remain with their respective rights holders. Attribution and free distribution do not grant a redistribution license. Review the upstream permissions and the [EA policy for Plants vs. Zombies mods](https://help.ea.com/en/articles/plants-vs-zombies/mod-policy/) before redistributing game files.

本项目是非官方 Android 本地化。商标、游戏素材及第三方内容的权利归各自权利人。署名和免费发布并不等于获得再分发许可。

---

## 1. Original Fan-Game Creators (Tác Giả Gốc)

This repository distributes **unofficial free English & Vietnamese Android localization builds** (plus a unified-signature `CN-Raw` edition) of **Plants vs. Zombies: Gacha Edition** (`植物大战僵尸抽卡版` / `Bản Rút Thẻ`, v0.60.0).

All original gameplay mechanics, gacha/card progression systems, art, UI, balancing, and builds belong to their original creators:

- **喵喵喵豆子 (MiaoDouzi)** — Lead Creator & Developer of `植物大战僵尸抽卡版` (Android / PC)  
  - Official Bilibili Space: <https://space.bilibili.com/167141989>
- **时空go蛙 (Shikong Go Wa)** — Collaborator credited in the creator’s joint announcement.

### In-Game Contributors & Beta Testers (from Official `v0.60.0` Credits / Almanac)
- **Artwork Contributions:** `mega阳光菇`, `无忆清为`
- **Almanac & Flavor Text Writers:** `TAICHILEAF-闪耀繁星`, `平生意`, `小林见过夕`
- **Beta Testing Team:** `fallen`, `末怕Solitaire`, `WonderSwitch`, `法法`, `伞`, `（一片空白）`, `阿都ai42`, `凉凉的彩虹花`, `柠檬龙`, `Sunflower_SW`, `一盆路灯`, `流月时光流逝`, `牢投`, `九彩圣临夜星羽`, `洞烛我老婆`, `濛江`, `俗名`, `墨森gs`, `小帅angel`, `fky61125`, `星落`, `张先生`, `雨行者_阿翔`, `收获的明天`

---

## 2. English & Vietnamese Android Localization

- **Localization, Typography, Texture Reconstruction & Release Packaging:** **Heagon** (<https://github.com/Heagon>)
- Scope:
  - 100% EN & VI translation across `998` deduplicated entries (`global-metadata.dat` + `data.unity3d`).
  - Full Vietnamese glyph injection into all 5 embedded CJK TrueType fonts (`PvZ2_VH_Bold.ttf` & `NotoSans-Medium.ttf`) plus `190` pre-baked 8-bit SDF glyphs across all 7 dynamic `TMP_FontAsset` atlases.
  - Complete reconstruction & localization of all `64` UI & Comic SFX textures (including all 10 `100x140` seed packet frames & `PHIÊU LƯU IF-A` slab).
  - Unified signing certificate and per-edition Unity metadata cache refresh. See the [in-place update guide](docs/INSTALL.md#3-updating-in-place-and-keeping-your-save) for save compatibility.

---

## 3. Open-Source Libraries & Tooling

- **[UnityPy](https://github.com/K0lb3/UnityPy)** — AssetBundle inspection, Font/Texture2D replacement, and LZ4 recompression.
- **[fontTools](https://github.com/fonttools/fonttools)** — TrueType glyph outline scaling & Vietnamese extended diacritic injection.
- **[Pillow](https://python-pillow.org/)**, **[NumPy](https://numpy.org/)**, & **[SciPy](https://scipy.org/)** — Harmonic diffusion texture inpainting, Coons metallic gradient patching, and UI typography synthesis.
- **[uber-apk-signer](https://github.com/patrickfav/uber-apk-signer)** — Android APK v2/v3 signing & Zipalign verification.
- **`PvZ2_VH_Bold.ttf`** — Vietnamese PvZ community bold cartoon font.

---

## 4. Trademark & Non-Commercial Disclaimer

- **Plants vs. Zombies** and all related franchise characters, plants, zombies, and base game assets are trademarks and copyrights of **PopCap Games, Inc. / Electronic Arts Inc.**
- This project is a **100% free, non-commercial, fan-made localization**. It contains **no ads, no paywalls, no telemetry, and no monetization**.
- Do not purchase APK files or pay for access anywhere. Always verify downloads against official creator channels and the SHA-256 checksums published in GitHub Releases.
