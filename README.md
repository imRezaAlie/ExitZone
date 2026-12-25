<p align="center">
  <img src="assets/exitzone.png" alt="ExitZone logo" width="128">
</p>

# ExitZone – Smart Timezone Sync

![CI](https://github.com/imRezaAlie/ExitZone/actions/workflows/ci.yml/badge.svg)
![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)

ExitZone is a standalone Ubuntu desktop utility that detects the public IP visible to its geolocation requests and can synchronize the system IANA timezone after validation and confirmation.

## Disclaimer
ExitZone is provided as-is, without warranty of any kind. Use it at your own risk.

A foreign public IP, or agreement between two geolocation providers, does **not** prove that traffic used any intended network route or proxy chain. ExitZone does not inspect or modify your network setup. When independent provider results disagree or verification fails, automatic timezone changes are blocked. Even when providers agree, the route is labelled as consistent but not independently verified. Always verify your network and timezone before relying on the result.

## Requirements
- Ubuntu desktop
- Python 3.10+
- PolicyKit (`pkexec`) and `timedatectl`
- Internet access to `ipwho.is` and optionally `ipapi.co`

## Install
```bash
git clone https://github.com/imRezaAlie/ExitZone.git
cd ExitZone
./install.sh
```
To update an existing installation, run `git pull && ./install.sh` (the virtualenv in `/opt/exitzone/venv` is reused). The installer copies only the application files, creates an isolated virtualenv, installs the icon and desktop launcher, and checks Ubuntu/Python/`pkexec` prerequisites. The application itself runs as the logged-in user.

Alternatively, run directly from a checkout without installing:
```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python main.py
```

## Launch
Open **ExitZone** from the Applications menu. Alternatively:
```bash
/opt/exitzone/venv/bin/python /opt/exitzone/main.py
```

## Settings
Settings are stored in `~/.config/exitzone/settings.json` (mode `0600` in a `0700` directory) with defaults defined in `core/config_manager.py`. Proxy values and the primary provider can be configured in Settings. Do not put proxy credentials into shared or world-readable files. Standard `HTTP_PROXY` and `HTTPS_PROXY` environment variables are also honored when explicit proxy fields are empty. An explicitly configured proxy is always used as-is for HTTPS geolocation requests and never silently falls back to a direct connection.

## Operation
1. Select **Check Now** to inspect the IP and geolocation.
2. Configure a proxy if you want requests to use one (optional).
3. Enable **AUTO TIMEZONE** to begin monitoring.
4. A timezone change requires matching IP and timezone from two independent providers (`ipwho.is` and `ipapi.co`) and, by default, two consecutive monitor detections (configurable in Settings).
5. PolicyKit may request authorization when a change is applied.

If verification cannot be established, ExitZone preserves the current system timezone.

## Firefox
Firefox generally obtains local timezone information from the operating system, but privacy settings, page behavior, or process caching can affect what a website sees. Reloading a page or restarting Firefox may be necessary. ExitZone never restarts Firefox.

## Uninstall
```bash
./uninstall.sh
```
This preserves user configuration and logs. To remove those too:
```bash
./uninstall.sh --purge-user-data
```

## Diagnostics
The application log is `~/.config/exitzone/exitzone.log` (rotating, up to ~2 MB). Avoid sharing it publicly without reviewing it for IPs, proxy endpoints, and other private details.

## Tests
Install dependencies in a development environment and run:
```bash
python3 -m pip install -r requirements.txt
QT_QPA_PLATFORM=offscreen pytest -q
```
The suite is fully offline: provider parsing, proxy selection, independent verification, monitor confirmation logic, config validation, permissions, and headless UI behavior.

## Known limitations
- The application cannot guarantee that Linux policy routing, transparent proxies, split tunneling, or other network rules route its requests exactly like browser traffic.
- Provider agreement is a consistency signal, not cryptographic route verification.
- The first implementation does not include a privileged daemon; PolicyKit authorization is interactive.
- System tray availability depends on the Ubuntu desktop environment and extensions. If no tray is available, closing the window exits the application instead of hiding it.
