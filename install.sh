#!/usr/bin/env bash
set -euo pipefail

APP_DIR="/opt/exitzone"
SRC_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  echo "Usage: $0"
  echo "Installs ExitZone to $APP_DIR using an isolated Python virtualenv."
  exit 0
fi

if [[ ! -r /etc/os-release ]] || ! grep -qi 'Ubuntu' /etc/os-release; then
  echo "ExitZone currently targets Ubuntu." >&2; exit 1
fi
if ! command -v python3 >/dev/null; then
  echo "Install python3 first: sudo apt install python3" >&2; exit 1
fi
if ! python3 -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)'; then
  echo "Python 3.10+ required." >&2; exit 1
fi
if ! command -v sudo >/dev/null; then
  echo "sudo is required to install under $APP_DIR." >&2; exit 1
fi
if ! command -v pkexec >/dev/null; then
  echo "PolicyKit (pkexec) is required for timezone changes: sudo apt install policykit-1" >&2; exit 1
fi

echo "Installing ExitZone from $SRC_DIR into $APP_DIR ..."
echo "Requesting sudo access (you may be prompted for your password)..."
sudo -v
# Keep sudo alive for the duration of the install.
while true; do sudo -n true; sleep 60; kill -0 "$$" || exit; done 2>/dev/null &
SUDO_KEEPALIVE_PID=$!
trap 'kill "$SUDO_KEEPALIVE_PID" 2>/dev/null' EXIT

sudo mkdir -p "$APP_DIR"
sudo cp -a \
  "$SRC_DIR/main.py" "$SRC_DIR/README.md" "$SRC_DIR/LICENSE" "$SRC_DIR/requirements.txt" \
  "$SRC_DIR/core" "$SRC_DIR/ui" "$SRC_DIR/assets" "$SRC_DIR/config" "$SRC_DIR/packaging" \
  "$APP_DIR/"
sudo find "$APP_DIR" -path "$APP_DIR/venv" -prune -o -name __pycache__ -type d -prune -exec rm -rf {} +

if [[ ! -x "$APP_DIR/venv/bin/python" ]]; then
  echo "Creating virtual environment..."
  sudo python3 -m venv "$APP_DIR/venv"
fi
echo "Upgrading pip..."
sudo "$APP_DIR/venv/bin/pip" install --upgrade pip
echo "Installing Python dependencies (PySide6 may take a few minutes)..."
sudo "$APP_DIR/venv/bin/pip" install -r "$APP_DIR/requirements.txt"

sudo install -D -m 644 "$APP_DIR/assets/exitzone.svg" /usr/share/icons/hicolor/scalable/apps/exitzone.svg
sudo install -D -m 644 "$APP_DIR/packaging/exitzone.desktop" /usr/share/applications/exitzone.desktop
if command -v update-desktop-database >/dev/null; then
  sudo update-desktop-database /usr/share/applications >/dev/null 2>&1 || true
fi
if command -v gtk-update-icon-cache >/dev/null; then
  sudo gtk-update-icon-cache -q -f -t /usr/share/icons/hicolor >/dev/null 2>&1 || true
fi
sudo chown -R root:root "$APP_DIR"

echo "Installed. Launch ExitZone from the Applications menu, or run:"
echo "  $APP_DIR/venv/bin/python $APP_DIR/main.py"
