#!/bin/bash
set -euo pipefail

export PATH="$ANDROID_HOME/cmdline-tools/latest/bin:$ANDROID_HOME/emulator:$ANDROID_HOME/platform-tools:$PATH"
export ANDROID_AVD_HOME="$HOME/.android/avd"
mkdir -p "$ANDROID_AVD_HOME"
image='system-images;android-37.0;google_apis;x86_64'
sdkmanager 'emulator' "$image"
avdmanager create avd --name flags --device pixel_7 --package "$image"
config="$ANDROID_AVD_HOME/flags.avd/config.ini"
sed -i '/^disk.dataPartition.size/d' "$config"
echo 'disk.dataPartition.size=4G' >> "$config"
if [[ ! -w /dev/kvm ]]; then
    sudo chown "$USER" /dev/kvm
fi
emulator -avd flags -partition-size 4096 -no-window -no-audio -no-snapshot -no-boot-anim -gpu swiftshader -no-metrics > emulator.log 2>&1 &
pid=$!
trap 'kill "$pid" || true' EXIT

sdk="$ANDROID_HOME/platforms/android-36/android.jar"
export PATH="$ANDROID_HOME/build-tools/36.0.0:$PATH"
javac --release 11 -cp "$sdk" -d . experiments/platforms/Flags.java
d8 --min-api 36 --lib "$sdk" org/example/flagtest/Flags.class
aapt2 link -I "$sdk" --manifest experiments/platforms/AndroidManifest.xml -A results -o app.apk
zip -q app.apk classes.dex
zipalign -f 4 app.apk aligned.apk
# The test key exists only on this disposable runner.
keytool -genkeypair -keystore "$RUNNER_TEMP/test.p12" -storepass android -alias test \
    -keyalg RSA -keysize 2048 -validity 1 -dname "CN=Android Debug"
apksigner sign --ks "$RUNNER_TEMP/test.p12" --ks-pass pass:android --out flags.apk aligned.apk
for i in {1..120}; do
    if ! kill -0 "$pid"; then tail -50 emulator.log; exit 1; fi
    if [[ $(adb shell getprop sys.boot_completed 2>/dev/null | tr -d '\r') == 1 ]]; then break; fi
    sleep 2
done
[[ $(adb shell getprop sys.boot_completed | tr -d '\r') == 1 ]]
adb install flags.apk
{
    adb shell getprop ro.build.fingerprint
    adb shell getprop ro.build.version.release
    adb shell getprop ro.build.version.sdk
    adb shell sha256sum /system/fonts/NotoColorEmoji.ttf
} | tee results/android.txt
adb shell am start -W -n org.example.flagtest/.Flags
for i in {1..20}; do
    if adb shell run-as org.example.flagtest test -s files/android.png; then break; fi
    sleep 1
done
adb exec-out run-as org.example.flagtest cat files/android.png > results/android.png
if ! file results/android.png | grep 'PNG image data, 1280 x 160'; then
    adb logcat -d -b crash
    exit 1
fi
