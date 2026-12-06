# Google Pro Free Extractor · by Thog

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.9+" />
  <img src="https://img.shields.io/badge/frida-16.5.9-EF4444?style=flat-square" alt="frida 16.5.9" />
  <img src="https://img.shields.io/badge/Platform-Windows%2010%20%2F%2011-0078D6?style=flat-square&logo=windows&logoColor=white" alt="Windows 10 / 11" />
  <img src="https://img.shields.io/badge/UI-EN%20%7C%20VI%20%7C%20%E4%B8%AD%E6%96%87-1AE8B0?style=flat-square" alt="EN / VI / 中文" />
  <img src="https://img.shields.io/badge/Emulator-MuMu%20%7C%20LDPlayer%20%7C%20BlueStacks-F59E0B?style=flat-square" alt="Android emulator" />
</p>

<p align="center">
  <b>Find US$0.00 Google AI Pro trial offers and open the Play checkout with every valid trial stacked.</b><br/>
  A Thog-styled local dashboard with dark / light themes and English · Vietnamese · 中文 support.
</p>

<p align="center">
  <a href="./README-VN.md">Tiếng Việt</a> · <a href="./README-ZH.md">中文说明</a>
</p>

---

## ✨ What's new in this version

- **Thog dashboard** — dark / light theme, Syne + DM Sans + DM Mono, accent gradients and a live console.
- **3 languages** — English, Vietnamese and Chinese, switchable in the UI and saved automatically.
- **Safer flow** — the tool only opens the checkout; you confirm the purchase by hand.
- **Scan-only mode** — see every US$0.00 offer before opening anything.
- **Auto repair** — installs frida 16.5.9 and downloads platform-tools when needed.
- **Readable file names** — `pro_trials.py`, `setup_env.py`, `dashboard.py`, `01_Environment_Check.bat`, …

---

## 📦 Requirements

| Item | Details |
|---|---|
| OS | Windows 10 / 11 |
| Python | 3.9+ (3.10+ recommended) |
| Emulator | MuMu Player 12, LDPlayer 9 or BlueStacks 5 with **ROOT** enabled |
| Google | Play Store + Google One installed, a Google account signed in |
| Network | Required for frida, platform-tools and Play |

> [!IMPORTANT]
> Use a dedicated emulator. The script enables root, clears the device proxy and may stop proxy apps while it runs.

---

## 🚀 Quick start (dashboard)

1. Extract the **whole folder** somewhere writable (Desktop or `D:\`). Do not run it from inside a ZIP.
2. Double-click **`05_Open_Dashboard.bat`**.
3. Your browser opens `http://127.0.0.1:8787/`.
4. Run the actions in order:
   - **Install environment** (first time only)
   - **Environment check**
   - **Scan trials only**
   - **Start trial stack**
5. In the emulator, verify the checkout:
   - Title shows **Google AI Pro (5 TB) + N more items**
   - **Today's charge is US$0.00**
   - Tap **Subscribe** once, then tap **Subscribe** again on the confirmation page
   - Wait ~15 seconds for “processing” — **do not disconnect the network**

> [!NOTE]
> Keep the dashboard window open while you use it. Press `Ctrl+C` in that window to stop the server. If the page says the server is not running, start `05_Open_Dashboard.bat` and press **Retry**.

---

## 🖥️ Classic .bat files

| File | What it does |
|---|---|
| `01_Environment_Check.bat` | Check everything and auto-fix what it can |
| `02_Install_Environment.bat` | Install frida, locate/download ADB, connect the emulator |
| `03_Scan_Only.bat` | List US$0.00 offers only — never opens checkout |
| `04_Start_Pro_Trial.bat` | Full pipeline: check → scan → open checkout |
| `05_Open_Dashboard.bat` | Start the local web dashboard |

You can also run the Python entry point directly:

```bat
python pro_trials.py --env --fix     :: environment check + repair
python pro_trials.py --scan          :: scan only
python pro_trials.py                 :: check + scan + open checkout
python pro_trials.py --list-devices  :: list online devices
python pro_trials.py --serial 127.0.0.1:16448
python pro_trials.py --skus "g1.play.2tb.ai,g1.2tb.ai.6months_eft"
```

---

## 🧠 How it works

```mermaid
sequenceDiagram
    participant U as You
    participant D as Dashboard
    participant P as pro_trials.py
    participant A as ADB / Emulator
    participant G as Google Play

    U->>D: Install environment
    D->>P: setup_env.py
    P->>A: connect + frida-server
    U->>D: Scan trials
    D->>P: pro_trials.py --scan
    P->>G: query product details (Frida)
    G-->>P: US$0.00 offers
    U->>D: Start trial stack
    D->>P: pro_trials.py
    P->>G: open BillingFlow with valid trials
    G-->>U: Checkout (you tap Subscribe twice)
```

1. **Environment** — checks Python, frida, ADB, the emulator, root, Play Store, Google One and `module_910.apk`.
2. **Query** — asks Play for the candidate SKUs and keeps only offers whose first pricing phase is `US$0.00`.
3. **Filter** — drops the 15-month tier because the Play checkout fails for it.
4. **Launch** — builds a Billing 9.1.0 `BillingFlowParams` list with every remaining trial and opens the checkout.
5. **Confirm** — you verify the total and tap Subscribe twice. The script never taps Buy.

### Why is the 15-month tier removed?

The 15-month SKU is known to fail when the checkout is opened. The tool removes it automatically so one bad offer cannot break the whole stack. The longest usable trial is 18 months (reported as “15 months max” in the UI for the standard stack).

---

## 📁 Project structure

```text
Google-Pro-Free-Extractor/
├── README.md                     # English documentation
├── README-VN.md                  # Tài liệu tiếng Việt
├── README-ZH.md                  # 中文说明
├── 01_Environment_Check.bat      # environment check + repair
├── 02_Install_Environment.bat    # one-click setup
├── 03_Scan_Only.bat              # scan offers only
├── 04_Start_Pro_Trial.bat        # full trial-stacking flow
├── 05_Open_Dashboard.bat         # start the local dashboard
├── pro_trials.py                 # main CLI (check / scan / launch)
├── setup_env.py                  # frida + adb + emulator setup
├── dashboard.py                  # local web server for the UI
├── requirements.txt              # frida==16.5.9
├── ui/
│   ├── index.html                # dashboard layout
│   ├── style.css                 # dashboard theme
│   ├── i18n.js                   # EN / VI / ZH strings
│   ├── app.js                    # dashboard logic
│   └── favicon.svg               # dashboard icon
└── lib/
    ├── multiline_ultra.py        # Billing 9.1.0 bridge (Frida)
    ├── plan_a_device.py          # adb / root / frida-server helpers
    ├── plan_a_envcheck.py        # extra standalone environment checker
    └── modules/
        └── module_910.apk        # Billing 9.1.0 module (required)
```

---

## ⚙️ CLI options

| Option | Meaning |
|---|---|
| `--env` | Run the environment check only |
| `--fix` | With `--env`, install missing dependencies |
| `--scan` | Query offers and print the trial table; never open checkout |
| `--serial <serial>` | Target a specific device |
| `--list-devices` | Print online devices and their Google account |
| `--skus "a,b,c"` | Override the candidate SKU list |

### Candidate SKUs

```text
g1.2tb.ai.18months_eft      18 months
g1.2tb.ai.12months_eft      12 months
g1.2tb.ai.9months_eft        9 months
g1.2tb.ai.6months_eft        6 months
g1.2tb.ai.4months_eft        4 months
g1.2tb.ai.3months_eft        3 months
g1.2tb.ai.2months_eft        2 months
g1.2tb.ai.1month_eft         1 month
g1.2tb.ai.subs_variant      12 months
g1.play.2tb.ai               3 months
g1.play.2tb.ai.student      12 months
g1.5tb.ai.12months_eft      12 months
g1.5tb.ai.6months_eft        6 months
g1.30tb.ai.12months_eft     12 months
```

The actual list returned by Play depends on the account and region.

---

## 🩺 Troubleshooting

| Symptom | Fix |
|---|---|
| `Python not found` | Install Python 3.10+ and tick **Add python.exe to PATH** |
| `adb.exe not found` | Run `02_Install_Environment.bat`; it downloads platform-tools |
| `No online device detected` | Start the emulator, enable **ADB debugging**, then retry |
| `No Google account found` | Sign in inside the emulator; install Play Store + Google One |
| `No root access` | MuMu: Settings → Other → enable **ROOT**, restart the emulator |
| `frida install failed` | Use the official python.org build, or run `pip install frida==16.5.9` |
| Checkout opens with a wrong total | Close it, run **Scan trials only**, then retry |
| Dashboard does not open | Run `05_Open_Dashboard.bat` and keep the console window open |
| Dashboard says “server is not running” | Start `05_Open_Dashboard.bat`, then press **Retry** in the page |
| Port 8787 is busy | `python dashboard.py --port 8790` |

If the dashboard cannot start, the classic `.bat` files still work without it.

---

## 📨 Contact

Connect with us for support or updates:

- **Telegram**: [thog099](https://t.me/thog099)
- **Channel**: [CHANNEL](https://t.me/thogairdrops)
- **Group**: [GROUP CHAT](https://t.me/thogchats)
- **X**: [Thog](https://x.com/thog099)

---

## ☕ Support Us

Love these tools? Fuel our work with a coffee!

🔗 BUYMECAFE: [BUY ME CAFE](https://buymecafe.vercel.app/)

🔗 WEBSITE: [BUY SCRIPTS](https://thogtoolhub.com/)

---

## ⚠️ Notes & disclaimer

- The tool only **opens** the checkout. The purchase is confirmed manually by you.
- Do not disconnect the network during the ~15 seconds of “processing”.
- Use a Google account and region where the trial offers are actually available.
- The Billing module `module_910.apk` is required; keep the folder structure intact.
- This project is for personal testing and research. It is not affiliated with Google. You are responsible for complying with Google's terms of service and with the laws of your country.
