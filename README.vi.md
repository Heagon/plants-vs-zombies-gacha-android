<div align="center">

<img src="assets/hero-vi.svg" alt="Plants vs. Zombies: Bản Rút Thẻ — Phiên Bản Android Việt Hóa" width="100%"/>

<br/>

<p>
  <a href="README.md"><img src="assets/lang-en.svg" alt="English" height="36"/></a>&nbsp;
  <a href="README.vi.md"><img src="assets/lang-vi-active.svg" alt="Bản Việt Hóa" height="36"/></a>&nbsp;
  <a href="README.cn.md"><img src="assets/lang-cn.svg" alt="简体中文" height="36"/></a>
</p>

<p>
  <a href="https://github.com/Heagon/plants-vs-zombies-gacha-android/releases/tag/v0.60.0-B.0.1"><img src="https://img.shields.io/badge/Phiên%20Bản%20Game-v0.60.0-2ea44f?style=flat-square" alt="v0.60.0"/></a>
  <a href="https://github.com/Heagon/plants-vs-zombies-gacha-android/releases/tag/v0.60.0-B.0.1"><img src="https://img.shields.io/badge/Bản%20Phát%20Hành-B.0.1-8957e5?style=flat-square" alt="B.0.1"/></a>
  <img src="https://img.shields.io/badge/Việt%20Hóa-996%20Chuỗi%20100%25-d29922?style=flat-square" alt="996 Chuỗi"/>
  <img src="https://img.shields.io/badge/Đồ%20Họa-47%20Ảnh%20UI%2FSFX-1f6feb?style=flat-square" alt="47 Ảnh"/>
  <img src="https://img.shields.io/badge/Kiến%20Trúc-ARM64%20(Unity%202022.3)-6e7681?style=flat-square" alt="ARM64"/>
</p>

</div>

---

## Tải Xuống (`v0.60.0-B.0.1`)

Cả ba bản APK đều giữ nguyên package gốc `com.MiaoDouzi.PVZ` và ký chung một chữ ký phát hành của Heagon, cho phép **cài đè chuyển qua lại (`VI` ⇄ `EN` ⇄ `CN-Raw`) mà vẫn giữ nguyên 100% file save**.

| Phiên Bản | Tên Ứng Dụng | Tên Tệp APK | Dung Lượng | Tải Về |
| :--- | :--- | :--- | :---: | :---: |
| **Tiếng Việt** | `PvZ Rút Thẻ` | `PvZ-Gacha-0.60.0-VI-B.1.10.apk` | `155.52 MiB` | [<img src="assets/btn-dl-vi-stable.svg" height="30" alt="Tải Bản VI"/>](https://github.com/Heagon/plants-vs-zombies-gacha-android/releases/download/v0.60.0-B.1.10/PvZ-Gacha-0.60.0-VI-B.1.10.apk) |
| **Tiếng Anh** | `PvZ Gacha` | `PvZ-Gacha-0.60.0-EN-B.0.1.apk` | `153.09 MiB` | [<img src="assets/btn-dl-en-stable.svg" height="30" alt="Tải Bản EN"/>](https://github.com/Heagon/plants-vs-zombies-gacha-android/releases/download/v0.60.0-B.0.1/PvZ-Gacha-0.60.0-EN-B.0.1.apk) |
| **Tiếng Trung Gốc** | `抽卡版PVZ` | `PvZ-Gacha-0.60.0-CN-Raw-B.0.1.apk` | `162.96 MiB` | [<img src="assets/btn-dl-cn-stable.svg" height="30" alt="Tải Bản CN-Raw"/>](https://github.com/Heagon/plants-vs-zombies-gacha-android/releases/download/v0.60.0-B.0.1/PvZ-Gacha-0.60.0-CN-Raw-B.0.1.apk) |

### Kiểm Tra Toàn Vẹn (`SHA-256`)

| Tên Tệp | Kích Thước Chính Xác (Byte) | Mã Kiểm Tra SHA-256 |
| :--- | :---: | :--- |
| `PvZ-Gacha-0.60.0-VI-B.1.10.apk` | `163,076,744` | `0d4e538800ab5a278b092878d698d2fa2a9c8fb304712f319fa3a79fa38fa378` |
| `PvZ-Gacha-0.60.0-EN-B.0.1.apk` | `160,528,953` | `0f19ac8f6f3313785f9c34da02ae640efe6e18c1c3aa2189d0d46a7b5b8ddfc1` |
| `PvZ-Gacha-0.60.0-CN-Raw-B.0.1.apk` | `170,875,451` | `51d83263df2f16c5f688d4b2737ea4403d407c7d5ce4aea12cabe0a5c6c2954b` |

---

## Tính Năng & Độ Phủ Việt Hóa

- **Việt Hóa Đầy Đủ 100% (`996 / 996` chuỗi):** Toàn bộ tên cây, tên zombie, chỉ số, cốt truyện Sổ Tay, vật phẩm Tiệm Mèo Đậu, bảng hướng dẫn Rút Thẻ Giới Hạn, mini-game, thông báo và HUD chiến đấu đều được dịch tự nhiên từ cả `global-metadata.dat` (`501` chuỗi UI/lối chơi + giữ an toàn `119` key nội bộ scene/tài nguyên/lịch) lẫn `data.unity3d` (`418` MonoBehaviour / `653` vị trí văn bản).
- **Font Tiếng Việt Chuẩn Đẹp (`5` font TTF, `17` Dynamic TMP):** Bơm đủ `+304–305` ký tự chuẩn PvZ2 (`PvZ2_VH_Bold.ttf`) vào toàn bộ 5 bộ font gốc (`Unifont`, `scjskft`, `FZKTK`, `FZHTK`, `cezkzdbs`) — hiển thị sắc nét toàn bộ 68 ký tự tiếng Việt có dấu, tuyệt đối không lỗi ô vuông (`□`).
- **Vẽ Lại 47/47 Ảnh UI & Hiệu Ứng Comic SFX:** Xóa sạch chữ Trung chìm trên bia mộ menu chính, logo `BẢN RÚT THẺ`, bảng hướng dẫn tỉ lệ thẻ (`Phế / Tím Gốc / Thường / Hiếm / Sử Thi / Huyền Thoại / Luyện Ngục`), thanh độ khó (`DỄ / BÌNH THƯỜNG / KHÓ`), bảng gỗ `KHU KHÔNG RÚT THẺ`, Tiệm Mèo Đậu (`TẤT TAY NGAY! / MUA`), banner `CHUẨN BỊ... SẴN SÀNG... TRỒNG!` và hiệu ứng nổ `BÙM!!`, `ĐÙNG!`, `BỤP!!`, `BỐP!`, `BOONG!!`.
- **Kiểm Thử Thực Tế Trên Máy Android:** Đã test từng màn hình trên thiết bị thật, chỉnh căn từng nút chặt (`Tăng Tốc`, `Nhạc`, `Tiếng`, `Tiếp Tục`, `Màn IF-A`, 3 bình hoa cuối Menu) và kiểm chứng cài đè đổi ngôn ngữ giữ nguyên save (`Xác thực tệp thành công, dữ liệu nguyên vẹn`).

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
