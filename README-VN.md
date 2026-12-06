# Google Pro Free Extractor · bởi Thog

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.9+" />
  <img src="https://img.shields.io/badge/frida-16.5.9-EF4444?style=flat-square" alt="frida 16.5.9" />
  <img src="https://img.shields.io/badge/Platform-Windows%2010%20%2F%2011-0078D6?style=flat-square&logo=windows&logoColor=white" alt="Windows 10 / 11" />
  <img src="https://img.shields.io/badge/UI-EN%20%7C%20VI%20%7C%20%E4%B8%AD%E6%96%87-1AE8B0?style=flat-square" alt="EN / VI / 中文" />
  <img src="https://img.shields.io/badge/Emulator-MuMu%20%7C%20LDPlayer%20%7C%20BlueStacks-F59E0B?style=flat-square" alt="Giả lập Android" />
</p>

<p align="center">
  <b>Tìm các gói dùng thử Google AI Pro giá US$0.00 và mở trang thanh toán Play với mọi gói hợp lệ.</b><br/>
  Dashboard cục bộ theo phong cách Thog, giao diện sáng/tối và hỗ trợ Anh · Việt · Trung.
</p>

<p align="center">
  <a href="./README.md">English</a> · <a href="./README-ZH.md">中文说明</a>
</p>

---

## ✨ Có gì mới trong bản này

- **Dashboard Thog** — giao diện sáng/tối, Syne + DM Sans + DM Mono, gradient và console trực tiếp.
- **3 ngôn ngữ** — Anh, Việt, Trung, đổi ngay trên giao diện và tự lưu lựa chọn.
- **An toàn hơn** — công cụ chỉ mở trang thanh toán; bạn tự xác nhận mua.
- **Chế độ chỉ quét** — xem mọi ưu đãi US$0.00 trước khi mở bất cứ thứ gì.
- **Tự sửa lỗi** — cài frida 16.5.9 và tải platform-tools khi cần.
- **Tên file dễ đọc** — `pro_trials.py`, `setup_env.py`, `dashboard.py`, `01_Environment_Check.bat`, …

---

## 📦 Yêu cầu

| Mục | Chi tiết |
|---|---|
| Hệ điều hành | Windows 10 / 11 |
| Python | 3.9+ (khuyến nghị 3.10+) |
| Giả lập | MuMu Player 12, LDPlayer 9 hoặc BlueStacks 5, đã bật **ROOT** |
| Google | Đã cài Play Store + Google One, đã đăng nhập tài khoản Google |
| Mạng | Cần cho frida, platform-tools và Play |

> [!IMPORTANT]
> Nên dùng một giả lập riêng. Script sẽ bật root, xóa proxy của thiết bị và có thể tạm dừng các app proxy khi chạy.

---

## 🚀 Chạy nhanh (dashboard)

1. Giải nén **toàn bộ thư mục** ra nơi có quyền ghi (Desktop hoặc `D:\`). Không chạy trực tiếp trong file ZIP.
2. Nhấp đúp **`05_Open_Dashboard.bat`**.
3. Trình duyệt tự mở `http://127.0.0.1:8787/`.
4. Bấm lần lượt:
   - **Cài đặt môi trường** (chỉ lần đầu)
   - **Kiểm tra môi trường**
   - **Chỉ quét gói dùng thử**
   - **Bắt đầu cộng dồn**
5. Trong giả lập, kiểm tra trang thanh toán:
   - Tiêu đề hiển thị **Google AI Pro (5 TB) + N mục khác**
   - **Hôm nay phải là US$0.00**
   - Bấm **Đăng ký** một lần, rồi bấm **Đăng ký** lần nữa ở trang xác nhận
   - Chờ khoảng 15 giây “đang xử lý” — **không ngắt mạng**

> [!NOTE]
> Giữ cửa sổ dashboard mở trong lúc dùng. Nhấn `Ctrl+C` tại cửa sổ đó để tắt server. Nếu trang báo “Dashboard chưa chạy”, hãy mở `05_Open_Dashboard.bat` rồi bấm **Thử lại**.

---

## 🖥️ Các file .bat cổ điển

| File | Công dụng |
|---|---|
| `01_Environment_Check.bat` | Kiểm tra toàn bộ và tự sửa những gì có thể |
| `02_Install_Environment.bat` | Cài frida, tìm/tải ADB, kết nối giả lập |
| `03_Scan_Only.bat` | Chỉ liệt kê gói US$0.00 — không mở thanh toán |
| `04_Start_Pro_Trial.bat` | Quy trình đầy đủ: kiểm tra → quét → mở thanh toán |
| `05_Open_Dashboard.bat` | Mở dashboard web cục bộ |

Có thể chạy trực tiếp bằng Python:

```bat
python pro_trials.py --env --fix     :: kiểm tra + tự sửa môi trường
python pro_trials.py --scan          :: chỉ quét
python pro_trials.py                 :: kiểm tra + quét + mở thanh toán
python pro_trials.py --list-devices  :: liệt kê thiết bị đang online
python pro_trials.py --serial 127.0.0.1:16448
python pro_trials.py --skus "g1.play.2tb.ai,g1.2tb.ai.6months_eft"
```

---

## 🧠 Cách hoạt động

```mermaid
sequenceDiagram
    participant U as Bạn
    participant D as Dashboard
    participant P as pro_trials.py
    participant A as ADB / Giả lập
    participant G as Google Play

    U->>D: Cài đặt môi trường
    D->>P: setup_env.py
    P->>A: kết nối + frida-server
    U->>D: Quét gói dùng thử
    D->>P: pro_trials.py --scan
    P->>G: truy vấn product details (Frida)
    G-->>P: ưu đãi US$0.00
    U->>D: Bắt đầu cộng dồn
    D->>P: pro_trials.py
    P->>G: mở BillingFlow với các gói hợp lệ
    G-->>U: Trang thanh toán (bạn bấm Đăng ký 2 lần)
```

1. **Môi trường** — kiểm tra Python, frida, ADB, giả lập, root, Play Store, Google One và `module_910.apk`.
2. **Truy vấn** — hỏi Play các SKU ứng viên, chỉ giữ ưu đãi có pha giá đầu tiên là `US$0.00`.
3. **Lọc** — loại gói 15 tháng vì trang thanh toán của gói này bị lỗi.
4. **Mở** — tạo danh sách `BillingFlowParams` của Billing 9.1.0 với mọi gói còn lại và mở thanh toán.
5. **Xác nhận** — bạn kiểm tra tổng tiền và bấm Đăng ký hai lần. Script không tự bấm Mua.

### Vì sao loại gói 15 tháng?

SKU 15 tháng được biết là gây lỗi khi mở trang thanh toán. Công cụ tự loại để một gói lỗi không làm hỏng cả đơn. Gói dùng được dài nhất là 18 tháng (UI ghi “tối đa 15 tháng” cho đơn tiêu chuẩn).

---

## 📁 Cấu trúc thư mục

```text
Google-Pro-Free-Extractor/
├── README.md                     # Tài liệu tiếng Anh
├── README-VN.md                  # Tài liệu tiếng Việt
├── README-ZH.md                  # 中文说明
├── 01_Environment_Check.bat      # kiểm tra + sửa môi trường
├── 02_Install_Environment.bat    # cài đặt một chạm
├── 03_Scan_Only.bat              # chỉ quét ưu đãi
├── 04_Start_Pro_Trial.bat        # quy trình cộng dồn đầy đủ
├── 05_Open_Dashboard.bat         # mở dashboard cục bộ
├── pro_trials.py                 # CLI chính (kiểm tra / quét / mở)
├── setup_env.py                  # cài frida + adb + giả lập
├── dashboard.py                  # web server cục bộ cho UI
├── requirements.txt              # frida==16.5.9
├── ui/
│   ├── index.html                # bố cục dashboard
│   ├── style.css                 # giao diện dashboard
│   ├── i18n.js                   # chuỗi EN / VI / ZH
│   ├── app.js                    # logic dashboard
│   └── favicon.svg               # icon dashboard
└── lib/
    ├── multiline_ultra.py        # cầu nối Billing 9.1.0 (Frida)
    ├── plan_a_device.py          # helper adb / root / frida-server
    ├── plan_a_envcheck.py        # công cụ kiểm tra môi trường độc lập
    └── modules/
        └── module_910.apk        # module Billing 9.1.0 (bắt buộc)
```

---

## ⚙️ Tùy chọn CLI

| Tùy chọn | Ý nghĩa |
|---|---|
| `--env` | Chỉ kiểm tra môi trường |
| `--fix` | Đi kèm `--env`, tự cài dependency còn thiếu |
| `--scan` | Truy vấn ưu đãi và in bảng, không mở thanh toán |
| `--serial <serial>` | Chọn thiết bị cụ thể |
| `--list-devices` | In thiết bị online và tài khoản Google |
| `--skus "a,b,c"` | Ghi đè danh sách SKU ứng viên |

### Danh sách SKU ứng viên

```text
g1.2tb.ai.18months_eft      18 tháng
g1.2tb.ai.12months_eft      12 tháng
g1.2tb.ai.9months_eft        9 tháng
g1.2tb.ai.6months_eft        6 tháng
g1.2tb.ai.4months_eft        4 tháng
g1.2tb.ai.3months_eft        3 tháng
g1.2tb.ai.2months_eft        2 tháng
g1.2tb.ai.1month_eft         1 tháng
g1.2tb.ai.subs_variant      12 tháng
g1.play.2tb.ai               3 tháng
g1.play.2tb.ai.student      12 tháng
g1.5tb.ai.12months_eft      12 tháng
g1.5tb.ai.6months_eft        6 tháng
g1.30tb.ai.12months_eft     12 tháng
```

Danh sách Play thực trả về phụ thuộc vào tài khoản và khu vực.

---

## 🩺 Xử lý sự cố

| Hiện tượng | Cách sửa |
|---|---|
| `Python not found` | Cài Python 3.10+ và tick **Add python.exe to PATH** |
| `adb.exe not found` | Chạy `02_Install_Environment.bat`; script sẽ tải platform-tools |
| `No online device detected` | Bật giả lập, bật **ADB debugging**, rồi thử lại |
| `No Google account found` | Đăng nhập trong giả lập; cài Play Store + Google One |
| `No root access` | MuMu: Cài đặt → Khác → bật **ROOT**, khởi động lại giả lập |
| `frida install failed` | Dùng bản Python từ python.org, hoặc chạy `pip install frida==16.5.9` |
| Thanh toán hiện sai tổng tiền | Đóng trang, chạy **Chỉ quét gói dùng thử**, rồi thử lại |
| Dashboard không mở | Chạy `05_Open_Dashboard.bat` và giữ cửa sổ console mở |
| Dashboard báo “chưa chạy” | Mở `05_Open_Dashboard.bat`, rồi bấm **Thử lại** trên trang |
| Cổng 8787 bị chiếm | `python dashboard.py --port 8790` |

Nếu dashboard không khởi động được, các file `.bat` cổ điển vẫn dùng bình thường.

---

## 📨 Liên hệ

Kết nối với mình để được hỗ trợ hoặc nhận cập nhật:

- **Telegram**: [thog099](https://t.me/thog099)
- **Kênh**: [CHANNEL](https://t.me/thogairdrops)
- **Nhóm**: [GROUP CHAT](https://t.me/thogchats)
- **X**: [Thog](https://x.com/thog099)

---

## ☕ Ủng hộ

Nếu thấy công cụ hữu ích, bạn có thể mời mình một ly cà phê!

🔗 BUYMECAFE: [BUY ME CAFE](https://buymecafe.vercel.app/)

🔗 WEBSITE: [BUY SCRIPTS](https://thogtoolhub.com/)

---

## ⚠️ Lưu ý & miễn trừ

- Công cụ chỉ **mở** trang thanh toán. Bạn tự xác nhận mua.
- Không ngắt mạng trong khoảng 15 giây “đang xử lý”.
- Dùng tài khoản Google và khu vực thực sự có ưu đãi dùng thử.
- Module `module_910.apk` là bắt buộc; giữ nguyên cấu trúc thư mục.
- Dự án dành cho mục đích thử nghiệm và nghiên cứu cá nhân. Không liên kết với Google. Bạn tự chịu trách nhiệm tuân thủ điều khoản dịch vụ của Google và pháp luật tại nơi bạn sinh sống.
