# Installation, Switching & Troubleshooting Guide

> **Plants vs. Zombies: Gacha Edition (`植物大战僵尸抽卡版` / `Bản Rút Thẻ`) — Android v0.60.0**

---

## 1. Which APK Should I Download?

| File Name | In-Game Text & Textures | Launcher Label | Package ID | Save Compatibility |
| :--- | :--- | :--- | :--- | :--- |
| `PvZ-Gacha-0.60.0-VI-B.1.11.apk` | **Vietnamese (100% Diacritics)** | `PvZ Rút Thẻ` | `com.MiaoDouzi.PVZ` | Shared (Unified Keystore) |
| `PvZ-Gacha-0.60.0-EN-B.1.11.apk` | **English** | `PvZ Gacha` | `com.MiaoDouzi.PVZ` | Shared (Unified Keystore) |
| `PvZ-Gacha-0.60.0-CN-Raw-B.0.1.apk` | **Original Simplified Chinese** | `抽卡版PVZ` | `com.MiaoDouzi.PVZ` | Shared (Unified Keystore) |

All three APKs share:
- The exact original package name (`com.MiaoDouzi.PVZ`).
- The same unified release signing certificate (`pvz-release.keystore` by Heagon).
- Dynamic per-edition `unity_app_guid` & `boot.config build-guid` derived from each build's `global-metadata.dat` MD5 so Unity always refreshes its extracted IL2CPP metadata cache cleanly on language switch without wiping `/Android/data/com.MiaoDouzi.PVZ/files` save progress.

---

## 2. Fresh Install

1. Download your preferred APK (`VI`, `EN`, or `CN-Raw`) from the **GitHub Releases** page.
2. Open the `.apk` file on your Android device (Android 7.0+, `arm64-v8a` required).
3. If prompted, allow **Install unknown apps** for your file manager / browser.
4. Launch **`PvZ Rút Thẻ`** / **`PvZ Gacha`**.

---

## 3. Switching Languages Without Losing Save Data

If you already installed one of **Heagon's** releases above (`VI`, `EN`, or `CN-Raw`):

1. **Do NOT uninstall** the existing app.
2. Simply tap the new APK (`EN`, `VI`, or `CN-Raw`) and choose **Update** (or run `adb install -r <file>.apk`).
3. Android updates the APK in place using the matching signature, refreshes IL2CPP metadata cleanly via the bumped `unity_app_guid`, and **keeps 100% of your progress**.

> [!NOTE]
> **Coming from MiaoDouzi's original unsigned/different-key CN release?**
> Android rejects direct updates across different signing keys (`INSTALL_FAILED_UPDATE_INCOMPATIBLE`). Back up `/Android/data/com.MiaoDouzi.PVZ/files/` (via Shizuku / PC USB / MT Manager) if your device permits scoped-storage access, uninstall the old signature APK, install our `CN-Raw` (or `VI`/`EN`) build, and restore your save folder before launching.

---

## 4. Troubleshooting

- **"Game asks for Overlay / Display over Lock Screen permission" on Tecno / Xiaomi / OPPO:**  
  Grant or decline normally — it is standard HiOS/MIUI floating permission prompt on first game launch.
- **Anti-Cheat warning inside Options (`Deleted save required`):**  
  Never load a newer save file on an older game version (`< 0.60.0`) or hand-edit binary save stats. All 3 builds (`VI`, `EN`, `CN-Raw`) target exact `v0.60.0` so switching languages safely preserves the exact same `v0.60.0` save format.
- **Checksums mismatch / Install parse error:**  
  Re-download the `.apk` and verify its SHA-256 matches the checksum table in `README.md` / Release notes.
