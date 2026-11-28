#!/usr/bin/env bash
# Install (or upgrade) Panel Opacity straight from this source folder.
set -euo pipefail
cd "$(dirname "$0")"
ID="org.flesheatingbug.panelopacity"

if kpackagetool6 -t Plasma/Applet -l 2>/dev/null | grep -qx "$ID"; then
    kpackagetool6 -t Plasma/Applet -u package
    echo "Upgraded. Restarting plasmashell so the new version loads..."
    systemctl --user restart plasma-plasmashell
else
    kpackagetool6 -t Plasma/Applet -i package
    echo "Installed. Right-click your panel → Add Widgets… → Panel Opacity."
fi
