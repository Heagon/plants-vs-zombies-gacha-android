[Tải APK](#downloads) · [Hướng dẫn cài đặt](docs/INSTALL.md) · [English](README.md) · [Ghi công & nguồn chính chủ](CREDITS.md#original-sources) · [Lịch sử build](CHANGELOG.md) · [Trang tải 5 game PVZ](https://heagon.github.io/plants-vs-zombies-fusion-android/?lang=vi)

<div align="center">

<img src="assets/hero-vi.svg" alt="Plants vs. Zombies: Bản Rút Thẻ — Phiên Bản Android Việt Hóa" width="100%"/>

<br/>

<p>
  <a href="README.md"><img src="assets/lang-en.svg" alt="English" height="36"/></a>&nbsp;
  <a href="README.vi.md"><img src="assets/lang-vi-active.svg" alt="Bản Việt Hóa" height="36"/></a>&nbsp;
  <a href="README.cn.md"><img src="assets/lang-cn.svg" alt="简体中文" height="36"/></a>
</p>

<p>
  <a href="https://github.com/Heagon/plants-vs-zombies-gacha-android/releases/tag/v0.60.0-B.1.13"><img src="https://img.shields.io/badge/Phiên%20Bản%20Game-v0.60.0-2ea44f?style=flat-square" alt="v0.60.0"/></a>
  <a href="https://github.com/Heagon/plants-vs-zombies-gacha-android/releases/tag/v0.60.0-B.1.13"><img src="https://img.shields.io/badge/Bản%20Phát%20Hành-B.1.13-8957e5?style=flat-square" alt="B.1.13"/></a>
  <img src="https://img.shields.io/badge/Việt%20Hóa-996%20Chuỗi%20100%25-d29922?style=flat-square" alt="996 Chuỗi"/>
  <img src="https://img.shields.io/badge/Đồ%20Họa-64%20Ảnh%20UI%2FSFX-1f6feb?style=flat-square" alt="64 Ảnh"/>
  <img src="https://img.shields.io/badge/Kiến%20Trúc-ARM64%20(Unity%202022.3)-6e7681?style=flat-square" alt="ARM64"/>
</p>

</div>

---

<a id="downloads"></a>
## Tải APK

Release B.1.13 có đủ ba APK (`VI`, `EN`, `CN-Raw`). Tệp `CN-Raw` giữ nguyên toàn bộ văn bản, texture và `global-metadata.dat` gốc tiếng Trung, chỉ mở rộng atlas `FZKTK SDF` (`1024x1024` → `4096x4096`) để sửa lỗi ô vuông `□` khi hộp quà rơi ở `SNOW-1`.

Hãy sao lưu tiến trình trước khi đổi bản và giữ nguyên ứng dụng đang cài. Ba tệp APK dùng cùng tên gói, chữ ký và `versionCode` Android (`1`). Đã kiểm chứng cài đè giữ nguyên `save.json` trên máy thật qua đủ chuỗi `CN-Raw` → `EN` → `VI` → `CN-Raw`. Xem [hướng dẫn cài đè và giữ save](docs/INSTALL.md#3-updating-in-place-and-keeping-your-save).

| Phiên Bản | Tên Ứng Dụng | Tên Tệp APK | Dung Lượng | Tải Về |
| :--- | :--- | :--- | :---: | :---: |
| **Tiếng Việt** · `B.1.13` | `PvZ Rút Thẻ` | `PvZ-Gacha-0.60.0-VI-B.1.13.apk` | `155.60 MiB` | [<img src="assets/btn-dl-vi-stable.svg" height="30" alt="Tải Bản VI"/>](https://github.com/Heagon/plants-vs-zombies-gacha-android/releases/download/v0.60.0-B.1.13/PvZ-Gacha-0.60.0-VI-B.1.13.apk) |
| **Tiếng Anh** · `B.1.13` | `PvZ Gacha` | `PvZ-Gacha-0.60.0-EN-B.1.13.apk` | `154.82 MiB` | [<img src="assets/btn-dl-en-stable.svg" height="30" alt="Tải Bản EN"/>](https://github.com/Heagon/plants-vs-zombies-gacha-android/releases/download/v0.60.0-B.1.13/PvZ-Gacha-0.60.0-EN-B.1.13.apk) |
| **Tiếng Trung Gốc** · `B.1.13` | `抽卡版PVZ` | `PvZ-Gacha-0.60.0-CN-Raw-B.1.13.apk` | `150.87 MiB` | [<img src="assets/btn-dl-cn-stable.svg" height="30" alt="Tải Bản CN-Raw"/>](https://github.com/Heagon/plants-vs-zombies-gacha-android/releases/download/v0.60.0-B.1.13/PvZ-Gacha-0.60.0-CN-Raw-B.1.13.apk) |

### Kiểm Tra Toàn Vẹn (`SHA-256`)

| Tên Tệp | Kích Thước Chính Xác (Byte) | Mã Kiểm Tra SHA-256 |
| :--- | :---: | :--- |
| `PvZ-Gacha-0.60.0-VI-B.1.13.apk` | `163,154,565` | `7f84fc2a2f44591fe6f174e0a64d863cb3c8238c418969b2fa910294c83c94a1` |
| `PvZ-Gacha-0.60.0-EN-B.1.13.apk` | `162,335,368` | `f668dbd130b3fdc0f12df0773e6e07d1f80d8b823881c11095641e2a9aa99754` |
| `PvZ-Gacha-0.60.0-CN-Raw-B.1.13.apk` | `158,198,331` | `08fccfc72eed35b46bedb4e768b6887689296ce328af8361ead2dc597046c3e0` |

---

## Tính Năng & Độ Phủ Việt Hóa

- **Việt Hóa Đầy Đủ 100% (`996 / 996` chuỗi):** Toàn bộ tên cây, tên zombie, chỉ số, cốt truyện Sổ Tay, vật phẩm Tiệm Mèo Đậu, bảng hướng dẫn Rút Thẻ Giới Hạn, mini-game, thông báo và HUD chiến đấu đều được dịch tự nhiên từ cả `global-metadata.dat` (`501` chuỗi UI/lối chơi + giữ an toàn `119` key nội bộ scene/tài nguyên/lịch) lẫn `data.unity3d` (`418` MonoBehaviour / `653` vị trí văn bản).
- **Font Tiếng Việt Chuẩn Đẹp (`5` font TTF, `17` Dynamic TMP):** Bơm đủ `+304–305` ký tự chuẩn PvZ2 (`PvZ2_VH_Bold.ttf`) vào toàn bộ 5 bộ font gốc (`Unifont`, `scjskft`, `FZKTK`, `FZHTK`, `cezkzdbs`) — hiển thị sắc nét toàn bộ 68 ký tự tiếng Việt có dấu, tuyệt đối không lỗi ô vuông (`□`).
- **64 ảnh giao diện và hiệu ứng** bao gồm logo, bia mộ menu chính, bảng tỉ lệ thẻ, thanh độ khó, gói hạt giống, Tiệm Mèo Đậu và các hiệu ứng trong trận.
- **Kiểm Thử Thực Tế Trên Máy Android:** Đã test từng màn hình trên thiết bị thật, chỉnh căn từng nút chặt (`Tăng Tốc`, `Nhạc`, `Tiếng`, `Tiếp Tục`, `Màn IF-A`, 3 bình hoa cuối Menu) và kiểm chứng cài đè từ VI sang EN giữ nguyên save (`Xác thực tệp thành công, dữ liệu nguyên vẹn`).

---

## Hình Ảnh Thực Tế Trên Thiết Bị Android

| Menu Chính (`VI`) | Sổ Tay Cây (`VI`) | Tiệm Mèo Đậu (`VI`) |
| :---: | :---: | :---: |
| <img src="screenshots/vi_01_menu.png" alt="VI Menu" width="280"/> | <img src="screenshots/vi_04_almanac.png" alt="VI Sổ Tay" width="280"/> | <img src="screenshots/vi_03_shop.png" alt="VI Shop" width="280"/> |
| **Hướng Dẫn Tỉ Lệ (`VI`)** | **Chiến Đấu (`VI`)** | **Menu Tạm Dừng (`VI`)** |
| <img src="screenshots/vi_02_guide.png" alt="VI Hướng Dẫn" width="280"/> | <img src="screenshots/vi_05_battle.png" alt="VI Trận Đánh" width="280"/> | <img src="screenshots/vi_06_pause.png" alt="VI Tạm Dừng" width="280"/> |

---

## Tài Liệu Chi Tiết

- [Hướng dẫn Cài đặt, Chuyển Ngôn Ngữ giữ Save & Khắc phục lỗi](docs/INSTALL.md)
- [Báo cáo Kỹ Thuật Độ Phủ Bản Dịch (`v0.60.0`)](docs/COVERAGE.md)
- [Mã nguồn Công cụ Đóng gói APK (`tools/`)](tools/README.md)
- [Ghi Công Tác Giả & Tuyên Bố Bản Quyền Đầy Đủ](CREDITS.md)

---

## Ghi Công Tác Giả & Bản Quyền (Credits & Disclaimer)

- **Tác giả gốc (Original Creators):** **喵喵喵豆子 (MiaoDouzi)** (<https://space.bilibili.com/167141989>) cùng đồng tác giả **时空go蛙** (<https://search.bilibili.com/all?keyword=%E6%97%B6%E7%A9%BAgo%E8%9B%99>), nhóm họa sĩ (`mega阳光菇`, `无忆清为`), nhóm viết cốt truyện Sổ Tay (`TAICHILEAF-闪耀繁星`, `平生意`, `小林见过夕`) và đội ngũ thử nghiệm trong tệp [`CREDITS.md`](CREDITS.md).
- **Việt Hóa / Anh Hóa & Đóng gói Android:** **Heagon** (<https://github.com/Heagon>) cùng các công cụ mã nguồn mở (`UnityPy`, `fontTools`, `Pillow`, `NumPy`, `SciPy`, `uber-apk-signer`).
- **Tuyên bố Bản quyền & Phi thương mại:** Thương hiệu *Plants vs. Zombies* thuộc sở hữu của **PopCap Games / Electronic Arts**. Dự án bản địa hóa này hoàn toàn **miễn phí 100%, phi thương mại**, không chèn quảng cáo hay thu phí. Tuyệt đối không mua bán APK. Xem đầy đủ tại [`CREDITS.md`](CREDITS.md).
