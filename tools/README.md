# Reproducible Build Toolchain (`tools/`)

These scripts reproduce the **VI**, **EN**, and **CN-Raw** Android APKs from MiaoDouzi's official `v0.60.0` APK.

## Prerequisites

- **Python 3.10+** with packages:
  ```bash
  pip install UnityPy Pillow numpy scipy fonttools
  ```
- **JDK 17+** (`java` in PATH or `JAVA_EXE` env var)
- **`uber-apk-signer.jar`** (or `UBER_SIGNER` env var)
- **Official source APK** placed at `source/PvZ_Gacha_0.60.0_Official.apk`  
  (`169,513,885` bytes, MD5: `ce627e0d979fdbc8aa06e66275178cd7`, SHA-256: `f723a4726a3f32a03d85f52bb75d7b1fb08d0508a74e9b86bfeaeb727ffe0f6b`)
- **Vietnamese/PvZ Bold TrueType font** at `tools/PvZ2_VH_Bold.ttf` or set `PVZ_FONT_TTF`.
- **Segoe UI Bold** or **Arial Bold** at the usual Windows font path for UI texture labels.
- The bundled [Noto Sans Medium](https://github.com/notofonts/noto-fonts/blob/main/hinted/ttf/NotoSans/NotoSans-Medium.ttf) supplies Latin and Vietnamese letters for Almanac descriptions and shop text. Long plant and shop item names shrink to fit on one line. The localized APKs include the [SIL Open Font License](fonts/NotoSans-OFL.txt).
- **Signing keystore** configured via environment variables.
  ```bash
  export PVZ_KEYSTORE=/path/to/release.keystore
  export PVZ_KS_ALIAS=your-alias
  export PVZ_KS_PASS=your-password
  ```

## Usage

```bash
# 1. Extract the 64 texture inputs from the official APK and generate EN/VI PNGs.
python tools/generate_textures.py all

# 2. Build and sign APKs into output/.
python tools/build_gacha.py all
```
