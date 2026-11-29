# PvZ: Gacha Edition (`植物大战僵尸抽卡版`) — Android `v0.60.0-B.1.10`

Vietnamese (`VI`) release of **喵喵喵豆子 (MiaoDouzi)'s `v0.60.0`** build (`com.MiaoDouzi.PVZ`, `arm64-v8a`), featuring **64 localized UI/SFX textures**, **UI layout & text-fit fixes**, and **pre-baked TMP SDF font atlases** eliminating the plant-selection lag spike.

---

## Download & SHA-256 Checksum

| Edition | App Label | File | Size | SHA-256 |
| :--- | :--- | :--- | :---: | :--- |
| **Vietnamese** | `PvZ Rút Thẻ` | `PvZ-Gacha-0.60.0-VI-B.1.10.apk` | `163,076,744` (`155.52 MiB`) | `0d4e538800ab5a278b092878d698d2fa2a9c8fb304712f319fa3a79fa38fa378` |

> Save-preserving in-place upgrade from `B.0.1` / `B.0.6` / `B.1.x` (`adb install -r`). For `EN` and `CN-Raw` (`B.0.1`), see release [`v0.60.0-B.0.1`](https://github.com/Heagon/pvz-gacha-android/releases/tag/v0.60.0-B.0.1).

---

## What Changed (`B.0.1` → `B.1.10`)

### 1. Performance & Frame-Time Optimization (`964ms–2158ms` → `11.3ms` / 90 FPS)
- **Root Cause Fixed:** Dynamic `TMP_FontAsset` atlases (`4096x4096` / `8192x8192` `Alpha8`, up to `64 MB` per atlas) previously triggered CPU SDF rasterization + synchronous `64 MB` GPU texture uploads (`Texture2D.Apply()`) when encountering uncached Vietnamese glyphs during plant selection.
- **Pre-Baked SDF Atlases:** Pre-rendered and packed **190 Latin + Vietnamese 8-bit SDF glyphs** (`NotoSans-Medium.ttf` & `PvZ2_VH_Bold.ttf`, `pointSize=90`, `padding=9`) into all **7 dynamic `TMP_FontAsset` atlases** (`#18832 FZKTK SDF` expanded `1024→2048`, `#18833 boci`, `#18834 cezkzdbs SDF`, `#18835 fuzhi`, `#18836 guanqianeiwenzi`, `#18837 scjskft SDF 1`, `#18838 scjskft SDF`) at build time.
- **Verified on `TECNO_LG8n` (`SurfaceFlinger --latency`):**
  - Seed Chooser plant selection: `avg = 11.2 ms`, `max = 11.3 ms`, `>33 ms = 0` (down from `964.4 ms`).
  - Survival → Grass transition (`level2 → level1`): `avg = 11.4 ms`, `max = 22.5 ms`, `>33 ms = 0`.
  - Menu → Shop / Almanac / Almanac Zombies: `11.5–22.5 ms`, `>33 ms = 0`.

### 2. Textures & Card Frames (`64` Localized Textures)
- Added 10 missing UI textures (`menu_ifa`, `menu_ifa_hi` → `PHIÊU LƯU\nIF-A`, `card_zombie` → `HẠT GIỐNG ZOMBIE`, and 7 rarity seed packet frames → `HẠT GIỐNG CÂY CỎ` with adaptive light/dark text contrast).

### 3. Localization & UI Layout Fixes
- Shortened & aligned strings across `overrides_vi.json` (`Tạm Dừng`, `Độ khó: `, `Sân Cỏ: `, `Ban Đêm: `, `Kỷ lục tầng: `, `IF-A - `, `, Toàn màn hình`, `Cây Ngẫu Nhiên`, `Cây vs Zombie`, `Mưa Hạt Giống & Hộp Quà`, Shop card titles, and `level4` tester list).
- Adjusted `RectTransform` positions & TMP auto-sizing across `level0#427/429`, `level1#1053/1071/1079/1106/1296`, `level2#5749/5755/5765/5772`, `level3#48`, and `level4#51/53/54` to eliminate all text overlaps (including `Rút Giới Hạn` rule blocks vs `Hiện Máu: BẬT`).

---

## Credits & Copyright Notice

- **Original Creators:** **喵喵喵豆子 (MiaoDouzi)** (<https://space.bilibili.com/167141989>) & co-creator **时空go蛙** (<https://search.bilibili.com/all?keyword=%E6%97%B6%E7%A9%BAgo%E8%9B%99>), along with artists `mega阳光菇`, `无忆清为`, Almanac authors `TAICHILEAF-闪耀繁星`, `平生意`, `小林见过夕`, and beta testers credited in [`CREDITS.md`](https://github.com/Heagon/pvz-gacha-android/blob/main/CREDITS.md).
- **Localization & Release Build:** **Heagon** (<https://github.com/Heagon>) using open-source tools (`UnityPy`, `fontTools`, `Pillow`, `NumPy`, `SciPy`, `uber-apk-signer`).
- **Disclaimer:** *Plants vs. Zombies* is a trademark of **PopCap Games, Inc. / Electronic Arts Inc.** This project is strictly a **free, non-commercial fan localization** with zero ads or paywalls. See [`CREDITS.md`](https://github.com/Heagon/pvz-gacha-android/blob/main/CREDITS.md) for complete acknowledgments.
