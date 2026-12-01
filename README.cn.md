[下载 APK](#downloads) · [安装指南](docs/INSTALL.md) · [Tiếng Việt](README.vi.md) · [English](README.md) · [制作名单与原作者来源](CREDITS.md#original-sources) · [构建历史](CHANGELOG.md) · [四款 PvZ 下载总页](https://heagon.github.io/plants-vs-zombies-fusion-android/?lang=cn)

<div align="center">

<img src="assets/hero-cn.svg" alt="植物大战僵尸抽卡版 — 安卓版" width="100%"/>

<br/>

<p>
  <a href="README.md"><img src="assets/lang-en.svg" alt="English" height="36"/></a>&nbsp;
  <a href="README.vi.md"><img src="assets/lang-vi.svg" alt="Bản Việt Hóa" height="36"/></a>&nbsp;
  <a href="README.cn.md"><img src="assets/lang-cn-active.svg" alt="简体中文" height="36"/></a>
</p>

<p>
  <a href="https://github.com/Heagon/plants-vs-zombies-gacha-android/releases/tag/v0.60.0-B.1.13"><img src="https://img.shields.io/badge/游戏版本-v0.60.0-2ea44f?style=flat-square" alt="v0.60.0"/></a>
  <a href="https://github.com/Heagon/plants-vs-zombies-gacha-android/releases/tag/v0.60.0-B.1.13"><img src="https://img.shields.io/badge/构建版本-B.1.13-8957e5?style=flat-square" alt="B.1.13"/></a>
  <img src="https://img.shields.io/badge/文本本地化-996%20条%20100%25-d29922?style=flat-square" alt="996"/>
  <img src="https://img.shields.io/badge/贴图重绘-64%20张-1f6feb?style=flat-square" alt="64"/>
  <img src="https://img.shields.io/badge/架构-ARM64%20(Unity%202022.3)-6e7681?style=flat-square" alt="ARM64"/>
</p>

</div>

---

<a id="downloads"></a>
## APK 下载

B.1.13 发布页提供三个 APK。`CN-Raw` 保留全部官方中文文本、贴图与 `global-metadata.dat`，仅将 `FZKTK SDF` 动态字体图集由 `1024x1024` 扩展至 `4096x4096`，彻底修复 `SNOW-1` 掉落礼盒提示出现方块 `□` 的问题。

切换版本前请备份存档，并保留已安装的应用。三个 APK 的包名、签名证书和 Android `versionCode`（`1`）相同，真机已验证 `CN-Raw` → `EN` → `VI` → `CN-Raw` 覆盖安装完整保留 `save.json`。详见[覆盖安装和存档指南](docs/INSTALL.md#3-updating-in-place-and-keeping-your-save)。

| 版本 | 应用名称 | APK 文件名 | 大小 | 下载 |
| :--- | :--- | :--- | :---: | :---: |
| **中文原版 (重签)** · `B.1.13` | `抽卡版PVZ` | `PvZ-Gacha-0.60.0-CN-Raw-B.1.13.apk` | `150.87 MiB` | [<img src="assets/btn-dl-cn-stable.svg" height="30" alt="下载 CN-Raw"/>](https://github.com/Heagon/plants-vs-zombies-gacha-android/releases/download/v0.60.0-B.1.13/PvZ-Gacha-0.60.0-CN-Raw-B.1.13.apk) |
| **英文版 (EN)** · `B.1.13` | `PvZ Gacha` | `PvZ-Gacha-0.60.0-EN-B.1.13.apk` | `154.82 MiB` | [<img src="assets/btn-dl-en-stable.svg" height="30" alt="下载 EN"/>](https://github.com/Heagon/plants-vs-zombies-gacha-android/releases/download/v0.60.0-B.1.13/PvZ-Gacha-0.60.0-EN-B.1.13.apk) |
| **越南语版 (VI)** · `B.1.13` | `PvZ Rút Thẻ` | `PvZ-Gacha-0.60.0-VI-B.1.13.apk` | `155.60 MiB` | [<img src="assets/btn-dl-vi-stable.svg" height="30" alt="下载 VI"/>](https://github.com/Heagon/plants-vs-zombies-gacha-android/releases/download/v0.60.0-B.1.13/PvZ-Gacha-0.60.0-VI-B.1.13.apk) |

### SHA-256 校验值

| 文件名 | 字节数 | SHA-256 |
| :--- | :---: | :--- |
| `PvZ-Gacha-0.60.0-CN-Raw-B.1.13.apk` | `158,198,331` | `08fccfc72eed35b46bedb4e768b6887689296ce328af8361ead2dc597046c3e0` |
| `PvZ-Gacha-0.60.0-EN-B.1.13.apk` | `162,335,368` | `f668dbd130b3fdc0f12df0773e6e07d1f80d8b823881c11095641e2a9aa99754` |
| `PvZ-Gacha-0.60.0-VI-B.1.13.apk` | `163,154,565` | `7f84fc2a2f44591fe6f174e0a64d863cb3c8238c418969b2fa910294c83c94a1` |

---

## 原作者鸣谢与版权声明 (Credits & Disclaimer)

- **原作者团队：** 感谢 **喵喵喵豆子 (MiaoDouzi)**（B站主页：<https://space.bilibili.com/167141989>）及合作作者 **时空go蛙**（<https://search.bilibili.com/all?keyword=%E6%97%B6%E7%A9%BAgo%E8%9B%99>）、画师（`mega阳光菇`、`无忆清为`）、图鉴文案（`TAICHILEAF-闪耀繁星`、`平生意`、`小林见过夕`）与全部内测贡献者，完整名单见 [`CREDITS.md`](CREDITS.md)。
- **外语本地化与安卓构建：** **Heagon** (<https://github.com/Heagon>)，开源技术栈：`UnityPy`、`fontTools`、`Pillow`、`NumPy`、`SciPy`、`uber-apk-signer`。
- **免责声明：** *植物大战僵尸 (Plants vs. Zombies)* 商标与版权归 **PopCap Games / Electronic Arts** 所有。本项目为 **100% 免费、非商业性质的玩家同人本地化发行**，严禁倒卖或收费传播。详情请查阅 [`CREDITS.md`](CREDITS.md)。
