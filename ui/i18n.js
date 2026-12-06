/* Translations: English, Vietnamese, Chinese. */
const I18N = {
  en: {
    pageTitle: "Google AI Pro Free Tier",
    brandBadge: "FREE TIER",
    brandSub: "Google AI Pro trial toolkit",
    themeDark: "Dark",
    themeLight: "Light",
    heroBadge: "FREE TIER",
    heroTitle: "Stack every free AI Pro trial in one checkout",
    heroDesc: "Checks the emulator, finds US$0.00 trial offers, filters the broken 15-month tier and opens the Play checkout. You confirm the purchase by hand — the tool never taps Buy for you.",
    pillToday: "today",
    pillMonths: "months max",
    pillEmulator: "rooted emulator",
    statusBadge: "SYSTEM",
    statusTitle: "System status",
    statusPython: "Python",
    statusFrida: "frida",
    statusAdb: "ADB",
    statusDevice: "Device",
    statusModule: "Billing module",
    statusReady: "Ready",
    statusMissing: "Missing",
    statusNoDevice: "Not connected",
    statusAccount: "Account",
    actionsBadge: "ACTIONS",
    actionsTitle: "Quick actions",
    actEnvTitle: "Environment check",
    actEnvDesc: "Verify Python, frida, ADB, root, Play Store and the billing module. Auto-fix what it can.",
    actInstallTitle: "Install environment",
    actInstallDesc: "Install frida 16.5.9, locate or download ADB and connect the emulator.",
    actScanTitle: "Scan trials only",
    actScanDesc: "Query every candidate SKU and list the US$0.00 trials. Never opens checkout.",
    actStartTitle: "Start trial stack",
    actStartDesc: "Run the full pipeline and open the Play checkout with all valid trials stacked.",
    guideBadge: "GUIDE",
    guideTitle: "How to use",
    consoleTitle: "Live console",
    consoleIdle: "idle",
    consoleRunning: "running",
    consoleEmpty: "Run an action to see live output.",
    openFolder: "Open folder",
    consoleHint: "Local only · 127.0.0.1",
    footerNote: "For personal testing only. Respect Google's terms of service.",
    busy: "A job is already running.",
    started: "Started: {action}",
    finished: "Finished with exit code {code}",
    demoNotice: "Preview mode. Run 05_Open_Dashboard.bat to enable actions.",
    previewBanner: "The dashboard server is not running. Start 05_Open_Dashboard.bat to enable the actions.",
    retry: "Retry",
    copied: "Log copied to clipboard.",
    cleared: "Console cleared.",
    stopSent: "Stop signal sent.",
    stopNone: "No job is running.",
    connectionLost: "Lost connection to the dashboard server.",
    actionNames: {
      env: "Environment check",
      install: "Install environment",
      scan: "Scan trials only",
      start: "Start trial stack"
    },
    steps: [
      {
        title: "Prepare the emulator",
        body: "Use <b>MuMu Player 12</b> (or LDPlayer / BlueStacks). Enable <b>ADB debugging</b> and <b>ROOT</b>, then restart the emulator."
      },
      {
        title: "Sign in to Google",
        body: "Install <b>Play Store</b> + <b>Google One</b> inside the emulator, sign in to a Google account and open <b>google.com</b> once to verify the network."
      },
      {
        title: "Run the environment check",
        body: "Press <b>Environment check</b>. Everything should be green: Python, frida, ADB, root, Play Store, Google One and <b>module_910.apk</b>."
      },
      {
        title: "Scan before buying",
        body: "Press <b>Scan trials only</b>. The table lists every US$0.00 offer and its duration. The 15-month tier is removed automatically."
      },
      {
        title: "Open the checkout",
        body: "Press <b>Start trial stack</b>. In the emulator verify the title, <b>US$0.00 today</b> and the stacked items. Tap <b>Subscribe twice</b> by hand. Do not disconnect the network for ~15 seconds."
      }
    ]
  },

  vi: {
    pageTitle: "Google AI Pro Free Tier",
    brandBadge: "MIỄN PHÍ",
    brandSub: "Bộ công cụ dùng thử Google AI Pro",
    themeDark: "Tối",
    themeLight: "Sáng",
    heroBadge: "GÓI MIỄN PHÍ",
    heroTitle: "Một lần thanh toán, cộng\u00A0dồn mọi gói dùng thử AI Pro",
    heroDesc: "Kiểm tra giả lập, tìm các gói dùng thử US$0.00, loại gói 15 tháng bị lỗi và mở trang thanh toán Play. Bạn tự xác nhận mua — công cụ không bao giờ tự bấm Mua.",
    pillToday: "hôm nay",
    pillMonths: "tháng tối đa",
    pillEmulator: "giả lập đã root",
    statusBadge: "HỆ THỐNG",
    statusTitle: "Trạng thái hệ thống",
    statusPython: "Python",
    statusFrida: "frida",
    statusAdb: "ADB",
    statusDevice: "Thiết bị",
    statusModule: "Module thanh toán",
    statusReady: "Sẵn sàng",
    statusMissing: "Thiếu",
    statusNoDevice: "Chưa kết nối",
    statusAccount: "Tài khoản",
    actionsBadge: "THAO TÁC",
    actionsTitle: "Thao tác nhanh",
    actEnvTitle: "Kiểm tra môi trường",
    actEnvDesc: "Kiểm tra Python, frida, ADB, root, Play Store và module thanh toán. Tự sửa những gì có thể.",
    actInstallTitle: "Cài đặt môi trường",
    actInstallDesc: "Cài frida 16.5.9, tìm hoặc tải ADB và kết nối giả lập.",
    actScanTitle: "Chỉ quét gói dùng thử",
    actScanDesc: "Truy vấn mọi SKU ứng viên và liệt kê các gói US$0.00. Không mở thanh toán.",
    actStartTitle: "Bắt đầu cộng dồn",
    actStartDesc: "Chạy toàn bộ quy trình và mở trang thanh toán Play với tất cả gói hợp lệ.",
    guideBadge: "HƯỚNG DẪN",
    guideTitle: "Cách sử dụng",
    consoleTitle: "Bảng điều khiển trực tiếp",
    consoleIdle: "chờ",
    consoleRunning: "đang chạy",
    consoleEmpty: "Chạy một thao tác để xem log trực tiếp.",
    openFolder: "Mở thư mục",
    consoleHint: "Chỉ cục bộ · 127.0.0.1",
    footerNote: "Chỉ dùng để thử nghiệm cá nhân. Tuân thủ điều khoản dịch vụ của Google.",
    busy: "Đang có tác vụ chạy.",
    started: "Đã bắt đầu: {action}",
    finished: "Kết thúc với mã {code}",
    demoNotice: "Chế độ xem trước. Chạy 05_Open_Dashboard.bat để bật thao tác.",
    previewBanner: "Dashboard chưa chạy. Mở 05_Open_Dashboard.bat để bật các thao tác.",
    retry: "Thử lại",
    copied: "Đã sao chép log.",
    cleared: "Đã xóa bảng điều khiển.",
    stopSent: "Đã gửi lệnh dừng.",
    stopNone: "Không có tác vụ nào đang chạy.",
    connectionLost: "Mất kết nối tới dashboard.",
    actionNames: {
      env: "Kiểm tra môi trường",
      install: "Cài đặt môi trường",
      scan: "Chỉ quét gói dùng thử",
      start: "Bắt đầu cộng dồn"
    },
    steps: [
      {
        title: "Chuẩn bị giả lập",
        body: "Dùng <b>MuMu Player 12</b> (hoặc LDPlayer / BlueStacks). Bật <b>gỡ lỗi ADB</b> và <b>ROOT</b>, sau đó khởi động lại giả lập."
      },
      {
        title: "Đăng nhập Google",
        body: "Cài <b>Play Store</b> + <b>Google One</b> trong giả lập, đăng nhập tài khoản Google và mở <b>google.com</b> một lần để kiểm tra mạng."
      },
      {
        title: "Chạy kiểm tra môi trường",
        body: "Bấm <b>Kiểm tra môi trường</b>. Mọi mục phải xanh: Python, frida, ADB, root, Play Store, Google One và <b>module_910.apk</b>."
      },
      {
        title: "Quét trước khi mua",
        body: "Bấm <b>Chỉ quét gói dùng thử</b>. Bảng sẽ liệt kê mọi ưu đãi US$0.00 và thời hạn. Gói 15 tháng bị loại tự động."
      },
      {
        title: "Mở thanh toán",
        body: "Bấm <b>Bắt đầu cộng dồn</b>. Trong giả lập, kiểm tra tiêu đề, <b>hôm nay US$0.00</b> và các gói đã cộng dồn. Tự bấm <b>Đăng ký hai lần</b>. Không ngắt mạng trong khoảng 15 giây."
      }
    ]
  },

  zh: {
    pageTitle: "Google AI Pro 免费区",
    brandBadge: "免费区",
    brandSub: "Google AI Pro 试用工具包",
    themeDark: "深色",
    themeLight: "浅色",
    heroBadge: "免费区",
    heroTitle: "一次结账叠加所有 AI Pro 免费试用",
    heroDesc: "检查模拟器，查找 US$0.00 的试用优惠，过滤无法开通的 15 个月档位，并打开 Play 收银台。购买由你手动确认——工具不会替你点击购买。",
    pillToday: "今日",
    pillMonths: "最长月数",
    pillEmulator: "已 Root 模拟器",
    statusBadge: "系统",
    statusTitle: "系统状态",
    statusPython: "Python",
    statusFrida: "frida",
    statusAdb: "ADB",
    statusDevice: "设备",
    statusModule: "计费模块",
    statusReady: "就绪",
    statusMissing: "缺失",
    statusNoDevice: "未连接",
    statusAccount: "账号",
    actionsBadge: "操作",
    actionsTitle: "快捷操作",
    actEnvTitle: "环境自检",
    actEnvDesc: "检查 Python、frida、ADB、Root、Play 商店和计费模块，并自动修复可修复项。",
    actInstallTitle: "一键安装环境",
    actInstallDesc: "安装 frida 16.5.9，查找或下载 ADB，并连接模拟器。",
    actScanTitle: "仅扫描试用",
    actScanDesc: "查询所有候选 SKU，列出 US$0.00 试用。不会打开收银台。",
    actStartTitle: "开通试用叠加",
    actStartDesc: "运行完整流程，并将所有有效试用叠加后打开 Play 收银台。",
    guideBadge: "指南",
    guideTitle: "使用方法",
    consoleTitle: "实时控制台",
    consoleIdle: "空闲",
    consoleRunning: "运行中",
    consoleEmpty: "运行操作以查看实时输出。",
    openFolder: "打开文件夹",
    consoleHint: "仅本机 · 127.0.0.1",
    footerNote: "仅供个人测试。请遵守 Google 服务条款。",
    busy: "已有任务在运行。",
    started: "已开始：{action}",
    finished: "结束，退出码 {code}",
    demoNotice: "预览模式。运行 05_Open_Dashboard.bat 以启用操作。",
    previewBanner: "Dashboard 未运行。请运行 05_Open_Dashboard.bat 以启用操作。",
    retry: "重试",
    copied: "日志已复制。",
    cleared: "控制台已清空。",
    stopSent: "已发送停止命令。",
    stopNone: "当前没有运行中的任务。",
    connectionLost: "与 dashboard 的连接已断开。",
    actionNames: {
      env: "环境自检",
      install: "一键安装环境",
      scan: "仅扫描试用",
      start: "开通试用叠加"
    },
    steps: [
      {
        title: "准备模拟器",
        body: "使用 <b>MuMu Player 12</b>（或 LDPlayer / BlueStacks）。开启 <b>ADB 调试</b> 和 <b>ROOT</b>，然后重启模拟器。"
      },
      {
        title: "登录 Google",
        body: "在模拟器中安装 <b>Play 商店</b> + <b>Google One</b>，登录 Google 账号，并打开一次 <b>google.com</b> 确认网络正常。"
      },
      {
        title: "运行环境自检",
        body: "点击 <b>环境自检</b>。所有项目应为绿色：Python、frida、ADB、Root、Play 商店、Google One 和 <b>module_910.apk</b>。"
      },
      {
        title: "先扫描再购买",
        body: "点击 <b>仅扫描试用</b>。表格会列出所有 US$0.00 优惠及时长。15 个月档位会自动剔除。"
      },
      {
        title: "打开收银台",
        body: "点击 <b>开通试用叠加</b>。在模拟器中核对标题、<b>今日应付 US$0.00</b> 以及叠加的项目。手动点击两次 <b>订阅</b>。约 15 秒内不要断网。"
      }
    ]
  }
};
