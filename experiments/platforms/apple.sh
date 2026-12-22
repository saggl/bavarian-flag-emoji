#!/bin/bash
set -euo pipefail

export DEVELOPER_DIR="/Applications/Xcode_26.3.app/Contents/Developer"
case "$1" in
    macos)
        sw_vers
        xcodebuild -version
        swiftc experiments/platforms/apple.swift -o mac-flags
        ./mac-flags "$(cat results/samples.txt)" > macos.txt
        ;;
    ios)
        phone=$(xcrun simctl create FlagTest com.apple.CoreSimulator.SimDeviceType.iPhone-17 \
            com.apple.CoreSimulator.SimRuntime.iOS-26-2)
        trap 'xcrun simctl delete "$phone"' EXIT
        xcrun simctl boot "$phone"
        xcrun --sdk iphonesimulator swiftc -target "$(uname -m)-apple-ios26.0-simulator" \
            experiments/platforms/apple.swift -o ios-flags
        xcrun simctl bootstatus "$phone"
        xcrun simctl spawn "$phone" "$PWD/ios-flags" "$(cat results/samples.txt)" > ios.txt
        ;;
    chrome)
        chrome="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
        /usr/libexec/PlistBuddy -c "Print CFBundleShortVersionString" "/Applications/Google Chrome.app/Contents/Info.plist" | tee -a results/macos.txt
        "$chrome" --headless --no-first-run --user-data-dir="$RUNNER_TEMP/chrome" \
            --window-size=1280,400 --force-device-scale-factor=1 --screenshot="$PWD/results/chrome.png" "file://$PWD/flags.html"
        exit
        ;;
    *) exit 1 ;;
esac
sed '$d' "$1.txt" | tee "results/$1.txt"
tail -1 "$1.txt" | base64 -D > "results/$1.png"
file "results/$1.png" | grep 'PNG image data, 1280 x 160'
