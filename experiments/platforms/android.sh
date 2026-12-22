#!/bin/bash
set -euo pipefail

export PATH="$ANDROID_HOME/cmdline-tools/latest/bin:$ANDROID_HOME/emulator:$ANDROID_HOME/platform-tools:$PATH"
export ANDROID_AVD_HOME="$HOME/.android/avd"
mkdir -p "$ANDROID_AVD_HOME"
image='system-images;android-37.0;google_apis;x86_64'
sdkmanager 'emulator' "$image"
avdmanager create avd --force --name flags --device pixel_7 --package "$image"
config="$ANDROID_AVD_HOME/flags.avd/config.ini"
sed -i '/^disk.dataPartition.size/d' "$config"
echo 'disk.dataPartition.size=4G' >> "$config"
df -h "$ANDROID_AVD_HOME"
sudo chown "$USER" /dev/kvm
emulator -avd flags -partition-size 4096 -no-window -no-audio -no-snapshot -no-boot-anim -gpu swiftshader -no-metrics > emulator.log 2>&1 &
pid=$!
trap 'kill "$pid" || true' EXIT

sdk="$ANDROID_HOME/platforms/android-36/android.jar"
javac --release 11 -cp "$sdk" -d . experiments/platforms/Flags.java
"$ANDROID_HOME/build-tools/36.0.0/d8" --min-api 36 --lib "$sdk" --output flags.jar Flags.class
for i in {1..120}; do
    if ! kill -0 "$pid"; then tail -50 emulator.log; exit 1; fi
    if [[ $(adb shell getprop sys.boot_completed 2>/dev/null | tr -d '\r') == 1 ]]; then break; fi
    sleep 2
done
[[ $(adb shell getprop sys.boot_completed | tr -d '\r') == 1 ]]
adb shell df -h /data
adb push flags.jar results/samples.txt /data/local/tmp/
adb shell chmod 444 /data/local/tmp/flags.jar
{
    adb shell getprop ro.build.fingerprint
    adb shell getprop ro.build.version.release
    adb shell getprop ro.build.version.sdk
    adb shell sha256sum /system/fonts/NotoColorEmoji.ttf
    adb shell CLASSPATH=/data/local/tmp/flags.jar app_process /system/bin Flags
} | tee results/android.txt
adb pull /data/local/tmp/android.png results/android.png
