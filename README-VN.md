# Google AI Pro Free Tier

Bộ công cụ chạy cục bộ: kiểm tra giả lập, tìm các gói dùng thử Google AI Pro giá **US$0.00** và mở trang thanh toán Play với tất cả gói hợp lệ được cộng dồn. Công cụ **không bao giờ tự bấm Mua** thay bạn.

Dashboard có **3 ngôn ngữ: Anh – Việt – Trung**, kèm giao diện sáng/tối.

---

## Tính năng

- **Tự kiểm tra môi trường** — Python, frida, ADB, root, Play Store, Google One và module Billing 9.1.0.
- **Tự sửa lỗi** — cài frida 16.5.9 và tải platform-tools khi cần.
- **Chế độ chỉ quét** — liệt kê mọi ưu đãi US$0.00 và thời hạn, không mở thanh toán.
- **Cộng dồn gói dùng thử** — mở trang thanh toán Play với tất cả gói hợp lệ trong một đơn.
- **Dashboard cục bộ** — chỉ chạy trên `127.0.0.1`, có log trực tiếp và giao diện 3 ngôn ngữ.
- **An toàn** — bước xác nhận mua cuối cùng luôn do bạn bấm trong giả lập.

---

## Yêu cầu

| Mục | Chi tiết |
|---|---|
| Hệ điều hành | Windows 10 / 11 |
| Python | 3.9+ (khuyến nghị 3.10+) |
| Giả lập | MuMu Player 12, LDPlayer 9 hoặc BlueStacks 5, đã bật **ROOT** |
| Google | Đã cài Play Store + Google One, đã đăng nhập tài khoản Google |
| Mạng | Cần cho frida, platform-tools và Play |

> Nên dùng một giả lập riêng. Script sẽ bật root, xóa proxy của thiết bị và có thể tạm dừng các app proxy khi chạy.

---

## Chạy nhanh (dashboard)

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

Giữ cửa sổ dashboard mở trong lúc dùng. Nhấn `Ctrl+C` tại cửa sổ đó để tắt server.

---

## Chạy nhanh (các file .bat)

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

## Cấu trúc thư mục

```
Google-Pro-Free-Extractor\
├── 01_Environment_Check.bat      kiểm tra + sửa môi trường
├── 02_Install_Environment.bat    cài đặt một chạm
├── 03_Scan_Only.bat              chỉ quét ưu đãi
├── 04_Start_Pro_Trial.bat        quy trình cộng dồn đầy đủ
├── 05_Open_Dashboard.bat         mở dashboard cục bộ
├── pro_trials.py                 CLI chính (kiểm tra / quét / mở)
├── setup_env.py                  cài frida + adb + giả lập
├── dashboard.py                  web server cục bộ cho UI
├── requirements.txt              frida==16.5.9
├── README.md                     tiếng Anh
├── README-VN.md                  tiếng Việt
├── README-ZH.md                  tiếng Trung
├── ui\
│   ├── index.html                bố cục dashboard
│   ├── style.css                 giao diện dashboard
│   ├── i18n.js                   chuỗi EN / VI / ZH
│   └── app.js                    logic dashboard
└── lib\
    ├── multiline_ultra.py        cầu nối Billing 9.1.0 (Frida)
    ├── plan_a_device.py          helper adb / root / frida-server
    ├── plan_a_envcheck.py        công cụ kiểm tra môi trường độc lập
    └── modules\
        └── module_910.apk        module Billing 9.1.0 (bắt buộc)
```

---

## Tùy chọn CLI

| Tùy chọn | Ý nghĩa |
|---|---|
| `--env` | Chỉ kiểm tra môi trường |
| `--fix` | Đi kèm `--env`, tự cài dependency còn thiếu |
| `--scan` | Truy vấn ưu đãi và in bảng, không mở thanh toán |
| `--serial <serial>` | Chọn thiết bị cụ thể |
| `--list-devices` | In thiết bị online và tài khoản Google |
| `--skus "a,b,c"` | Ghi đè danh sách SKU ứng viên |

---

## Cách hoạt động

1. **Môi trường** — kiểm tra Python, frida, ADB, giả lập, root, Play Store, Google One và `module_910.apk`.
2. **Truy vấn** — hỏi Play các SKU ứng viên, chỉ giữ ưu đãi có pha giá đầu tiên là `US$0.00`.
3. **Lọc** — loại gói 15 tháng vì trang thanh toán của gói này bị lỗi.
4. **Mở** — tạo danh sách `BillingFlowParams` của Billing 9.1.0 với mọi gói còn lại và mở thanh toán.
5. **Xác nhận** — bạn kiểm tra tổng tiền và bấm Đăng ký hai lần. Script không tự bấm Mua.

### Vì sao loại gói 15 tháng?

SKU 15 tháng được biết là gây lỗi khi mở trang thanh toán. Công cụ tự loại để một gói lỗi không làm hỏng cả đơn. Gói dùng được dài nhất là 18 tháng (UI ghi “tối đa 15 tháng” cho đơn tiêu chuẩn).

---

## Danh sách SKU ứng viên

```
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

## Xử lý sự cố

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
| Cổng 8787 bị chiếm | `python dashboard.py --port 8790` |

Nếu dashboard không khởi động được, các file `.bat` cổ điển vẫn dùng bình thường.

---

## Lưu ý

- Công cụ chỉ **mở** trang thanh toán. Bạn tự xác nhận mua.
- Không ngắt mạng trong khoảng 15 giây “đang xử lý”.
- Dùng tài khoản Google và khu vực thực sự có ưu đãi dùng thử.
- Module `module_910.apk` là bắt buộc; giữ nguyên cấu trúc thư mục.

---

## Miễn trừ trách nhiệm

Dự án dành cho mục đích thử nghiệm và nghiên cứu cá nhân. Không liên kết với Google. Bạn tự chịu trách nhiệm tuân thủ điều khoản dịch vụ của Google và pháp luật tại nơi bạn sinh sống.
