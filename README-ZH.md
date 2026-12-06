# Google Pro Free Extractor · 作者 Thog

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.9+" />
  <img src="https://img.shields.io/badge/frida-16.5.9-EF4444?style=flat-square" alt="frida 16.5.9" />
  <img src="https://img.shields.io/badge/Platform-Windows%2010%20%2F%2011-0078D6?style=flat-square&logo=windows&logoColor=white" alt="Windows 10 / 11" />
  <img src="https://img.shields.io/badge/UI-EN%20%7C%20VI%20%7C%20%E4%B8%AD%E6%96%87-1AE8B0?style=flat-square" alt="EN / VI / 中文" />
  <img src="https://img.shields.io/badge/Emulator-MuMu%20%7C%20LDPlayer%20%7C%20BlueStacks-F59E0B?style=flat-square" alt="Android 模拟器" />
</p>

<p align="center">
  <b>查找 US$0.00 的 Google AI Pro 试用优惠，并将所有有效试用叠加后打开 Play 收银台。</b><br/>
  Thog 风格的本地 Dashboard，支持深色/浅色主题与英文 · 越南文 · 中文。
</p>

<p align="center">
  <a href="./README.md">English</a> · <a href="./README-VN.md">Tiếng Việt</a>
</p>

---

## ✨ 本次更新

- **Thog Dashboard** — 深色/浅色主题，Syne + DM Sans + DM Mono，渐变强调色与实时控制台。
- **三种语言** — 英文、越南文、中文，界面内切换并自动保存。
- **更安全** — 工具只打开收银台，购买由你手动确认。
- **仅扫描模式** — 打开任何东西前先查看所有 US$0.00 优惠。
- **自动修复** — 需要时安装 frida 16.5.9 并下载 platform-tools。
- **文件名清晰** — `pro_trials.py`、`setup_env.py`、`dashboard.py`、`01_Environment_Check.bat` 等。

---

## 📦 环境要求

| 项目 | 说明 |
|---|---|
| 操作系统 | Windows 10 / 11 |
| Python | 3.9+（推荐 3.10+） |
| 模拟器 | MuMu Player 12、LDPlayer 9 或 BlueStacks 5，已开启 **ROOT** |
| Google | 已安装 Play 商店 + Google One，并登录 Google 账号 |
| 网络 | frida、platform-tools 和 Play 需要联网 |

> [!IMPORTANT]
> 建议使用专用模拟器。脚本会开启 Root、清除设备代理，并可能临时停止代理类应用。

---

## 🚀 快速开始（Dashboard）

1. 将**整个文件夹**解压到可写位置（桌面或 `D:\`）。不要在 ZIP 内直接运行。
2. 双击 **`05_Open_Dashboard.bat`**。
3. 浏览器会自动打开 `http://127.0.0.1:8787/`。
4. 依次执行：
   - **一键安装环境**（仅首次）
   - **环境自检**
   - **仅扫描试用**
   - **开通试用叠加**
5. 在模拟器中核对收银台：
   - 标题显示 **Google AI Pro (5 TB) + 另外 N 件**
   - **今日应付必须为 US$0.00**
   - 点击一次 **订阅**，在确认页再点击一次 **订阅**
   - 等待约 15 秒“正在处理”——**不要断网**

> [!NOTE]
> 使用期间请保持 Dashboard 窗口打开。在该窗口按 `Ctrl+C` 可停止服务。如果页面提示“Dashboard 未运行”，请启动 `05_Open_Dashboard.bat`，然后点击页面上的 **重试**。

---

## 🖥️ 传统 .bat 文件

| 文件 | 作用 |
|---|---|
| `01_Environment_Check.bat` | 全面检查并自动修复可修复项 |
| `02_Install_Environment.bat` | 安装 frida、查找/下载 ADB、连接模拟器 |
| `03_Scan_Only.bat` | 仅列出 US$0.00 优惠——不打开收银台 |
| `04_Start_Pro_Trial.bat` | 完整流程：检查 → 扫描 → 打开收银台 |
| `05_Open_Dashboard.bat` | 启动本地 Web Dashboard |

也可以直接用 Python 运行：

```bat
python pro_trials.py --env --fix     :: 环境检查 + 自动修复
python pro_trials.py --scan          :: 仅扫描
python pro_trials.py                 :: 检查 + 扫描 + 打开收银台
python pro_trials.py --list-devices  :: 列出在线设备
python pro_trials.py --serial 127.0.0.1:16448
python pro_trials.py --skus "g1.play.2tb.ai,g1.2tb.ai.6months_eft"
```

---

## 🧠 工作原理

```mermaid
sequenceDiagram
    participant U as 你
    participant D as Dashboard
    participant P as pro_trials.py
    participant A as ADB / 模拟器
    participant G as Google Play

    U->>D: 安装环境
    D->>P: setup_env.py
    P->>A: 连接 + frida-server
    U->>D: 扫描试用
    D->>P: pro_trials.py --scan
    P->>G: 查询 product details（Frida）
    G-->>P: US$0.00 优惠
    U->>D: 开通试用叠加
    D->>P: pro_trials.py
    P->>G: 用有效试用打开 BillingFlow
    G-->>U: 收银台（你点击两次订阅）
```

1. **环境** — 检查 Python、frida、ADB、模拟器、Root、Play 商店、Google One 和 `module_910.apk`。
2. **查询** — 向 Play 查询候选 SKU，仅保留首个价格阶段为 `US$0.00` 的优惠。
3. **过滤** — 剔除 15 个月档位，因为该档位打开收银台会失败。
4. **打开** — 使用 Billing 9.1.0 构建 `BillingFlowParams` 列表，将所有剩余试用放入同一订单并打开收银台。
5. **确认** — 你核对金额并手动点击两次订阅。脚本不会点击购买。

### 为什么要剔除 15 个月档位？

已知 15 个月 SKU 在打开收银台时会失败。工具会自动剔除，避免一个坏档位导致整个订单无法打开。可用的最长试用为 18 个月（UI 中为标准叠加显示“最长 15 个月”）。

---

## 📁 目录结构

```text
Google-Pro-Free-Extractor/
├── README.md                     # 英文文档
├── README-VN.md                  # 越南文文档
├── README-ZH.md                  # 中文说明
├── 01_Environment_Check.bat      # 环境检查 + 修复
├── 02_Install_Environment.bat    # 一键安装
├── 03_Scan_Only.bat              # 仅扫描优惠
├── 04_Start_Pro_Trial.bat        # 完整试用叠加流程
├── 05_Open_Dashboard.bat         # 启动本地 Dashboard
├── pro_trials.py                 # 主 CLI（检查 / 扫描 / 打开）
├── setup_env.py                  # frida + adb + 模拟器安装
├── dashboard.py                  # 本地 Web 服务
├── requirements.txt              # frida==16.5.9
├── ui/
│   ├── index.html                # Dashboard 布局
│   ├── style.css                 # Dashboard 主题
│   ├── i18n.js                   # EN / VI / ZH 文案
│   ├── app.js                    # Dashboard 逻辑
│   └── favicon.svg               # Dashboard 图标
└── lib/
    ├── multiline_ultra.py        # Billing 9.1.0 桥接（Frida）
    ├── plan_a_device.py          # adb / root / frida-server 辅助
    ├── plan_a_envcheck.py        # 独立环境检查工具
    └── modules/
        └── module_910.apk        # Billing 9.1.0 模块（必需）
```

---

## ⚙️ CLI 选项

| 选项 | 说明 |
|---|---|
| `--env` | 仅执行环境检查 |
| `--fix` | 配合 `--env`，自动安装缺失依赖 |
| `--scan` | 查询优惠并打印表格，不打开收银台 |
| `--serial <serial>` | 指定设备 |
| `--list-devices` | 打印在线设备及其 Google 账号 |
| `--skus "a,b,c"` | 覆盖候选 SKU 列表 |

### 候选 SKU

```text
g1.2tb.ai.18months_eft      18 个月
g1.2tb.ai.12months_eft      12 个月
g1.2tb.ai.9months_eft        9 个月
g1.2tb.ai.6months_eft        6 个月
g1.2tb.ai.4months_eft        4 个月
g1.2tb.ai.3months_eft        3 个月
g1.2tb.ai.2months_eft        2 个月
g1.2tb.ai.1month_eft         1 个月
g1.2tb.ai.subs_variant      12 个月
g1.play.2tb.ai               3 个月
g1.play.2tb.ai.student      12 个月
g1.5tb.ai.12months_eft      12 个月
g1.5tb.ai.6months_eft        6 个月
g1.30tb.ai.12months_eft     12 个月
```

Play 实际返回的列表取决于账号和地区。

---

## 🩺 常见问题

| 现象 | 解决方法 |
|---|---|
| `Python not found` | 安装 Python 3.10+，勾选 **Add python.exe to PATH** |
| `adb.exe not found` | 运行 `02_Install_Environment.bat`，会自动下载 platform-tools |
| `No online device detected` | 启动模拟器，开启 **ADB 调试**，然后重试 |
| `No Google account found` | 在模拟器中登录账号，安装 Play 商店 + Google One |
| `No root access` | MuMu：设置 → 其他 → 开启 **ROOT**，重启模拟器 |
| `frida install failed` | 使用 python.org 官方版本，或运行 `pip install frida==16.5.9` |
| 收银台金额不正确 | 关闭收银台，运行 **仅扫描试用**，然后重试 |
| Dashboard 打不开 | 运行 `05_Open_Dashboard.bat` 并保持控制台窗口打开 |
| Dashboard 提示“未运行” | 启动 `05_Open_Dashboard.bat`，然后在页面点击 **重试** |
| 8787 端口被占用 | `python dashboard.py --port 8790` |

如果 Dashboard 无法启动，传统 `.bat` 文件仍然可以正常使用。

---

## 📨 联系

欢迎联系我们获取支持或更新：

- **Telegram**: [thog099](https://t.me/thog099)
- **频道**: [CHANNEL](https://t.me/thogairdrops)
- **群组**: [GROUP CHAT](https://t.me/thogchats)
- **X**: [Thog](https://x.com/thog099)

---

## ☕ 支持我们

如果这些工具对你有帮助，可以请我们喝杯咖啡！

🔗 BUYMECAFE: [BUY ME CAFE](https://buymecafe.vercel.app/)

🔗 WEBSITE: [BUY SCRIPTS](https://thogtoolhub.com/)

---

## ⚠️ 注意事项与免责声明

- 工具只**打开**收银台，购买由你手动确认。
- “正在处理”的约 15 秒内不要断网。
- 请使用确实有试用优惠的 Google 账号和地区。
- `module_910.apk` 是必需文件，请保持目录结构完整。
- 本项目仅供个人测试与研究，与 Google 无关。请自行遵守 Google 服务条款及当地法律法规。
