# Google AI Pro Free Tier

A local toolkit that checks the emulator, finds **US$0.00** Google AI Pro trial offers and opens the Play checkout with every valid trial stacked. It never taps **Buy** for you.

The dashboard ships in **English, Vietnamese and Chinese**, with a dark/light theme.

---

## Features

- **Environment self-check** — Python, frida, ADB, root, Play Store, Google One and the Billing 9.1.0 module.
- **Auto repair** — installs frida 16.5.9 and downloads platform-tools when needed.
- **Scan-only mode** — lists every US$0.00 offer and its duration without opening checkout.
- **Trial stacking** — opens the Play checkout with all valid trials in one order.
- **Local dashboard** — runs on `127.0.0.1` only, with a live console and a 3-language UI.
- **Safe by design** — the final purchase is always confirmed by you inside the emulator.

---

## Requirements

| Item | Details |
|---|---|
| OS | Windows 10 / 11 |
| Python | 3.9+ (3.10+ recommended) |
| Emulator | MuMu Player 12, LDPlayer 9 or BlueStacks 5 with **ROOT** enabled |
| Google | Play Store + Google One installed, a Google account signed in |
| Network | Required for frida, platform-tools and Play |

> Use a dedicated emulator. The script enables root, clears the device proxy and may stop proxy apps while it runs.

---

## Quick start (dashboard)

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

Keep the dashboard window open while you use it. Press `Ctrl+C` in that window to stop the server.

---

## Quick start (classic .bat files)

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

## File map

```
Google-Pro-Free-Extractor\
├── 01_Environment_Check.bat      environment check + repair
├── 02_Install_Environment.bat    one-click setup
├── 03_Scan_Only.bat              scan offers only
├── 04_Start_Pro_Trial.bat        full trial-stacking flow
├── 05_Open_Dashboard.bat         start the local dashboard
├── pro_trials.py                 main CLI (check / scan / launch)
├── setup_env.py                  frida + adb + emulator setup
├── dashboard.py                  local web server for the UI
├── requirements.txt              frida==16.5.9
├── README.md                     English
├── README-VN.md                  Vietnamese
├── README-ZH.md                  Chinese
├── ui\
│   ├── index.html                dashboard layout
│   ├── style.css                 dashboard theme
│   ├── i18n.js                   EN / VI / ZH strings
│   └── app.js                    dashboard logic
└── lib\
    ├── multiline_ultra.py        Billing 9.1.0 bridge (Frida)
    ├── plan_a_device.py          adb / root / frida-server helpers
    ├── plan_a_envcheck.py        extra standalone environment checker
    └── modules\
        └── module_910.apk        Billing 9.1.0 module (required)
```

---

## CLI options

| Option | Meaning |
|---|---|
| `--env` | Run the environment check only |
| `--fix` | With `--env`, install missing dependencies |
| `--scan` | Query offers and print the trial table; never open checkout |
| `--serial <serial>` | Target a specific device |
| `--list-devices` | Print online devices and their Google account |
| `--skus "a,b,c"` | Override the candidate SKU list |

---

## How it works

1. **Environment** — checks Python, frida, ADB, the emulator, root, Play Store, Google One and `module_910.apk`.
2. **Query** — asks Play for the candidate SKUs and keeps only offers whose first pricing phase is `US$0.00`.
3. **Filter** — drops the 15-month tier because the Play checkout fails for it.
4. **Launch** — builds a Billing 9.1.0 `BillingFlowParams` list with every remaining trial and opens the checkout.
5. **Confirm** — you verify the total and tap Subscribe twice. The script never taps Buy.

### Why is the 15-month tier removed?

The 15-month SKU is known to fail when the checkout is opened. The tool removes it automatically so one bad offer cannot break the whole stack. The longest usable trial is 18 months (reported as “15 months max” in the UI for the standard stack).

---

## Candidate SKUs

```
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

## Troubleshooting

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
| Port 8787 is busy | `python dashboard.py --port 8790` |

If the dashboard cannot start, the classic `.bat` files still work without it.

---

## Notes

- The tool only **opens** the checkout. The purchase is confirmed manually by you.
- Do not disconnect the network during the ~15 seconds of “processing”.
- Use a Google account and region where the trial offers are actually available.
- The Billing module `module_910.apk` is required; keep the folder structure intact.

---

## Disclaimer

This project is for personal testing and research. It is not affiliated with Google. You are responsible for complying with Google's terms of service and with the laws of your country.
