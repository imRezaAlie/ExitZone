# ExitZone

Small PySide6 Ubuntu desktop app. No package manifest, linter, formatter, or typechecker — `requirements.txt`, shell scripts, and `.github/workflows/ci.yml` are the build/CI system. App runs as the logged-in user; only timezone changes are privileged (`pkexec`). See `README.md` for user-facing behavior.

## Commands
- Tests: `QT_QPA_PLATFORM=offscreen pytest -q` after `python3 -m pip install -r requirements.txt` (22 offline unit tests, no pytest config). System `python3` here lacks PySide6/httpx; `.venv-test/bin/python -m pytest -q` works.
- Single test: `QT_QPA_PLATFORM=offscreen .venv-test/bin/python -m pytest tests/test_monitor.py -k two_confirmations`
- Checks: `bash -n install.sh uninstall.sh && desktop-file-validate packaging/exitzone.desktop`
- Install: `./install.sh` (Ubuntu only, Python 3.10+, sudo, `pkexec`). Works from any CWD; copies only app files into `/opt/exitzone`, reuses `/opt/exitzone/venv`, and installs `packaging/exitzone.desktop` whose `Exec=` points at `/opt/exitzone/venv/bin/python /opt/exitzone/main.py`. Source edits here have no effect on the installed app until you reinstall.
- Uninstall: `./uninstall.sh` keeps `~/.config/exitzone`; `--purge-user-data` removes it.

## Wiring
- `main.py` creates `~/.config/exitzone` (mode `0700`), sets rotating file logging to `exitzone.log`, then wires `ConfigManager` -> `Monitor` -> `MainWindow`.
- `core/monitor.py` is the state machine: `QTimer` -> `MonitorWorker` (`QRunnable` on `QThreadPool.globalInstance()`) -> Qt signals (`status`, `data`, `event`, `running_changed`). `data` includes `verification`; `Monitor.busy` drops overlapping checks and `stop()` clears `candidate` and skips timezone restore while busy.
- Network path: `core/api_providers.py` registry (`provider_for` / `alternate_provider`), `core/ip_detector.py` (primary + optional fallback), `core/network_verifier.py` (queries the provider *other* than `first_result["provider"]`). Privileged path: `core/timezone_manager.py` -> `core/permissions.py` (`pkexec /usr/bin/timedatectl set-timezone`), verified via `/usr/bin/timedatectl show --property=Timezone --value`.
- `config/settings.json` is a static template, **not loaded at runtime**; real defaults live in `DEFAULTS` in `core/config_manager.py`.

## Gotchas
- `ConfigManager.load()` ignores unknown keys and invalid JSON; `validate()` clamps `polling_interval` to 30–3600s and `request_timeout` to 3–30s. `save()` writes atomically via `.tmp` with mode `0600`.
- All `DEFAULTS` keys are honored: `default_timezone` (`Asia/Tehran` by default, validated against the IANA database) is the UI fallback before detection and never changes the system timezone on its own; **Apply Default Time Zone** (`Monitor.apply_default_timezone` → worker action `set_default`) applies it manually via `pkexec`, `primary_provider` (`ipwhois`/`ipwho.is` or `ipapi`/`ipapi.co`) selects the primary, `require_two_confirmations` controls whether `Monitor._finished` waits for a second matching detection, and `desktop_notifications` gates tray notifications for timezone changes/blocked changes/check failures in `MainWindow.add_event`.
- Proxy handling: any non-empty `socks_proxy`, `https_proxy`, or `http_proxy` (priority in that order) uses `trust_env=False` so an explicit proxy never silently degrades to direct HTTPS; `HTTP_PROXY`/`HTTPS_PROXY` are honored only when all three fields are empty.
- Automatic timezone changes require `fallback_enabled`, matching IP + timezone from two independent providers, and (by default) two consecutive detections of the same candidate timezone. `pkexec` authorization is interactive (no daemon). Provider agreement is a consistency signal, **not** proof of the Hiddify/Psiphon route — preserve that framing in UI text and code comments.
- `MainWindow.closeEvent` only hides to tray when a system tray is available; otherwise it quits. Route verification UI shows "Unverified" unless the worker's verification status is "Consistent – Not Independently Verified".
- Settings and `~/.config/exitzone/exitzone.log` can contain IPs, proxy endpoints, and credentials; never commit or share them, and keep proxy credentials out of `config/settings.json`.
