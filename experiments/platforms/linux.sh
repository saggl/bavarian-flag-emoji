#!/bin/bash
set -euo pipefail

cat /etc/os-release
if dpkg-query -W -f='${Version}' fonts-noto-color-emoji; then
    echo " preinstalled"
else
    echo "Installing the distribution emoji package"
fi
sudo apt-get update -qq
sudo apt-get install -y --no-install-recommends fonts-noto-color-emoji fontconfig \
    python3-gi-cairo gir1.2-pango-1.0
{
    grep PRETTY_NAME /etc/os-release
    dpkg-query -W fonts-noto-color-emoji
    sha256sum "$(fc-match -f '%{file}' 'Noto Color Emoji')"
    /usr/bin/python3 experiments/platforms/linux.py
    google-chrome --version
} | tee results/linux.txt
google-chrome --headless --user-data-dir="$RUNNER_TEMP/chrome" --no-first-run \
    --window-size=1280,400 --force-device-scale-factor=1 --screenshot="$PWD/results/chrome.png" "file://$PWD/flags.html"
