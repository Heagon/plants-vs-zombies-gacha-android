# Installation, Switching & Troubleshooting Guide

> **Plants vs. Zombies: Gacha Edition (`植物大战僵尸抽卡版` / `Bản Rút Thẻ`) — Android v0.60.0**

---

## 1. Which APK Should I Download?

| Edition | Build | APK | Launcher label |
| :--- | :--- | :--- | :--- |
| Vietnamese (VI) | `B.1.11` | `PvZ-Gacha-0.60.0-VI-B.1.11.apk` | `PvZ Rút Thẻ` |
| English (EN) | `B.1.11` | `PvZ-Gacha-0.60.0-EN-B.1.11.apk` | `PvZ Gacha` |
| Original Simplified Chinese (CN-Raw) | `B.0.1` | `PvZ-Gacha-0.60.0-CN-Raw-B.0.1.apk` | `抽卡版PVZ` |

Use the [README download table](../README.md#downloads) to get the APK for your language.

---

## 2. Fresh Install

1. Download your preferred APK (`VI`, `EN`, or `CN-Raw`) from the **GitHub Releases** page.
2. Open the `.apk` file on your Android device (Android 7.0+, `arm64-v8a` required).
3. If prompted, allow **Install unknown apps** for your file manager / browser.
4. Launch **`PvZ Rút Thẻ`** / **`PvZ Gacha`**.

---

## 3. Updating In Place and Keeping Your Save

The three APKs listed above use package ID `com.MiaoDouzi.PVZ`, Heagon's release signing certificate, and Android `versionCode` `1`. The build labels `B.1.11` and `B.0.1` identify releases on GitHub. The previous real-device test recorded a VI → EN switch with the save intact. Back up your save before switching to any build, especially CN-Raw.

1. Close the game and back up `/Android/data/com.MiaoDouzi.PVZ/files/` if your device allows access. Keep the backup until you have reopened the game and checked your progress.
2. Leave the current app installed. Open the target APK and choose **Update**, or run `adb install -r <file>.apk`.
3. Start the game, check your progress, then save and reopen it to verify the save still loads.

> [!IMPORTANT]
> If Android rejects the update, keep the current app installed while you check the cause. Android requires a compatible signing certificate and blocks an APK with a lower `versionCode`. An original APK from MiaoDouzi signed with a different key cannot be updated in place with Heagon's builds. For that migration, confirm you have a usable backup before uninstalling the original app, then install the desired APK and restore the save.

---

## 4. Troubleshooting

- **"Game asks for Overlay / Display over Lock Screen permission" on Tecno / Xiaomi / OPPO:**  
  Grant or decline normally — it is standard HiOS/MIUI floating permission prompt on first game launch.
- **Anti-Cheat warning inside Options (`Deleted save required`):**  
  Never load a newer save file on an older game version (`< 0.60.0`) or hand-edit binary save stats. All three APKs listed here are based on game version `v0.60.0`. Follow the in-place update steps above and verify your save after switching.
- **Checksums mismatch / Install parse error:**  
  Re-download the `.apk` and verify its SHA-256 matches the checksum table in `README.md` / Release notes.
