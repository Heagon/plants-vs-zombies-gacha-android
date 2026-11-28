# Localization Technical Coverage Report — v0.60.0

Comprehensive audit of **Plants vs. Zombies: Gacha Edition (`植物大战僵尸抽卡版`) v0.60.0** (`arm64-v8a`, Unity `2022.3.62f3c1` IL2CPP).

---

## 1. String Coverage Summary

| Data Layer | Audited Items | Localized / Patched | Protected / Skipped | Notes |
| :--- | :---: | :---: | :---: | :--- |
| **`translations_master.json`** | `996` unique CJK strings | **996 / 996 (100%)** | `—` | Deduplicated across IL2CPP literals + all serialized Unity scenes/prefabs |
| **`global-metadata.dat` (IL2CPP v31)** | `8,631` total string literals | **`501` CJK UI/gameplay literals** | **`119` keys protected** | Preserves scene names (`图鉴界面`, `植物图鉴`, `僵尸图鉴`), `Resources.Load` paths (`子弹/`, `效果/`, `植物预设体/`, `音频/`), GameObject names (`卡牌`, `墨镜`, `血量条`, etc.), and .NET/ICU era calendar tables |
| **`data.unity3d` MonoBehaviours** | `CardClick`, `TMPro.TextMeshProUGUI`, `TMPro.TextMeshPro`, `tips` | **`418` objects / `653` text slots** | Non-UI scripts & keys | Length-safe 4-byte-aligned binary splice preserving exact Unity serialized alignment |
| **Concatenation Stage Guard (`关`)** | Dynamic level header suffix | Replaced safely with `" "` | `—` | Prevents `"OFF"` from appearing in stage titles like `Adventure Lv. 1` while full ON/OFF toggle literals remain localized (`Debug: OFF`, `HP Display: OFF`, etc.) |
| **QA Layout Overrides** | `overrides_vi.json` / `overrides_en.json` | Tested on live hardware | `—` | Shortened tight container strings (`Tăng Tốc`, `Nhạc`/`Tiếng`, `Tiếp Tục`, `Rút Giới Hạn`, `Màn IF-A - 1..3`, Limited Gacha aligned rules, Minigame cards) |
| **`resources.arsc` (`@string/app_name`)** | Android launcher display title | `PvZ Rút Thẻ` (`VI`) / `PvZ Gacha` (`EN`) | Kept `抽卡版PVZ` on `CN-Raw` | Rebuilt `ResStringPool` UTF-8 chunk cleanly |

---

## 2. Typography & Font Engineering

Original CJK fonts embedded in `data.unity3d` lacked Vietnamese precomposed diacritics (`Ă Â Đ Ê Ô Ơ Ư` and tone marks — coverage ranged from 12/68 to 17/68 in `scjskft`, `FZKTK`, `FZHTK`, `cezkzdbs`).

All **5** CJK TrueType fonts linked by **17 Dynamic `TMPro.TMP_FontAsset` assets** were patched via `fontTools` using `PvZ2_VH_Bold.ttf` (`U+0020..U+024F`, `U+1EA0..U+1EFF`, typographic punctuation):

- `Unifont` (`+304` glyphs injected)
- `scjskft` (`+305` glyphs injected)
- `FZKTK` (`+304` glyphs injected)
- `FZHTK` (`+305` glyphs injected)
- `cezkzdbs` (`+305` glyphs injected)

Special UI arrows/icons (`→`, `←`, `↑`, `↓`, `★`, `☆`) remain intact from the original fonts.

---

## 3. UI & Comic SFX Textures (47 Assets)

All **47 / 47** textures containing baked Chinese lettering were extracted from `data.unity3d`, cleanly reconstructed (harmonic diffusion / 2D Coons metallic gradient interpolation / background-matched typography), and re-encoded at native `TextureFormat(50)` resolution:

- **Splash & Notices (2):** `splash_notice_orig`, `splash_notice_btn`
- **Main Title, Signs & Tombstone (18):** `menu_logo`, `menu_bg_right_tombstone`, `options_menuback`, `menu_adventure` / `_hi`, `menu_adventure_ifa` / `_hi`, `menu_minigames` / `_hi`, `menu_limited_gacha` / `_hi`, `menu_almanac` / `_hi`, `menu_delete_save`, `menu_guide_icon` / `_hi`, `menu_woodsign` / `_hi`
- **Difficulty Select & Guide (6):** `diff_easy`, `diff_normal`, `diff_hard`, `diff_sheet`, `guide_drop_rates`, `snow_map_bg`
- **Shop & Almanac Buttons (7):** `almanac_view_plants` / `_hi`, `almanac_view_zombies` / `_hi`, `shop_banner`, `shop_buy_btn` / `_hi`
- **Battle HUD, Banners & Comic SFX (14):** `battle_cancel_pick`, `battle_repick_last` / `_hi`, `battle_start_ready`, `battle_start_set`, `battle_start_plant`, `battle_final_wave`, `battle_zombies_won`, `sfx_doom_hong`, `sfx_doom_dong`, `sfx_powie`, `sfx_spudow`, `sfx_pow`, `sfx_sproing`
