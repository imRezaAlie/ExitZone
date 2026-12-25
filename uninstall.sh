#!/usr/bin/env bash
set -euo pipefail

PURGE_USER_DATA=false
case "${1:-}" in
  "") ;;
  --purge-user-data) PURGE_USER_DATA=true ;;
  -h|--help)
    echo "Usage: $0 [--purge-user-data]"
    echo "Removes the installed application; user settings and logs are kept unless --purge-user-data is given."
    exit 0
    ;;
  *)
    echo "Unknown option: $1 (use --purge-user-data)" >&2
    exit 2
    ;;
esac

sudo rm -rf /opt/exitzone
sudo rm -f /usr/share/applications/exitzone.desktop
sudo rm -f /usr/share/icons/hicolor/scalable/apps/exitzone.svg
if command -v update-desktop-database >/dev/null; then
  sudo update-desktop-database /usr/share/applications >/dev/null 2>&1 || true
fi
if command -v gtk-update-icon-cache >/dev/null; then
  sudo gtk-update-icon-cache -q -f -t /usr/share/icons/hicolor >/dev/null 2>&1 || true
fi

echo "Application removed. User settings and logs in ~/.config/exitzone were preserved."
if [[ "$PURGE_USER_DATA" == true ]]; then
  rm -rf "$HOME/.config/exitzone"
  echo "User settings and logs removed."
fi
