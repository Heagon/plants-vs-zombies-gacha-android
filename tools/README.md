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
- **Vietnamese/PvZ Bold TrueType Font** (`FONT_TTF`, e.g. `PvZ2_VH_Bold.ttf`)
- **Signing Keystore** configured via environment variables (or debug signing if omitted):
  ```bash
  export PVZ_KEYSTORE=/path/to/release.keystore
  export PVZ_KS_ALIAS=your-alias
  export PVZ_KS_PASS=your-password
  ```

## Usage

```bash
# 1. Extract the 47 original UI textures using manifest & generate localized PNGs
python tools/generate_textures.py all

# 2. Build & sign all three APKs into output/
python tools/build_gacha.py all
```
