# Bavaria in system fonts

On 22 December 2026, none of the five tested system renderers showed Bavaria’s
white and blue lozenges. All received the [same six code points](../../bavaria.txt)
without the project font. [Try the comparison on your own device](https://saggl.github.io/bavarian-flag-emoji/).

| System and renderer | Bavaria | England, Scotland, Wales | Northern Ireland | Germany |
| --- | --- | --- | --- | --- |
| [macOS 15.8.3, Core Text](evidence/apple/macos.png) | Black flag | Three distinct flags | Black flag | German flag |
| [iOS 26.2 Simulator, Core Text](evidence/apple/ios.png) | Black flag | Three distinct flags | Black flag | German flag |
| [Android 17 emulator, Canvas](evidence/android/android.png) | Question-mark flag | Three distinct flags | Question-mark flag | German flag |
| [Windows 11 on Arm, DirectWrite](evidence/windows/windows.png) | Black flag | Black flags | Black flag | Letters DE |
| [Ubuntu 24.04.5, Pango](evidence/linux/linux.png) | Question-mark flag | Three distinct flags | Northern Ireland flag | German flag |

The controls distinguish two cases. On Apple’s systems the exact sequence
looked identical to the single black flag, even though Core Text reported
six glyphs for Bavaria and one for the black flag. On Windows the same
fallback also affected all three RGI subdivision flags. A black flag on
screen cannot establish whether the tag characters survived a copy or send.

## Captures

Read each strip from left to right. The [UTF-8 input](evidence/samples.txt)
has one sample per line, in this order.

| 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Bavaria | Black flag | England | Scotland | Wales | Northern Ireland | Germany | Grinning face |

**macOS 15.8.3** · [Build 24H241 and font details](evidence/apple/macos.txt)

![Core Text shows a black flag for Bavaria and Northern Ireland, with distinct flags for England, Scotland, Wales and Germany.](evidence/apple/macos.png)

**iOS 26.2 Simulator** · [iPhone 17 profile, build 23C54](evidence/apple/ios.txt)

![The iOS simulator shows a black flag for Bavaria and Northern Ireland.](evidence/apple/ios.png)

**Android 17 emulator** · [Google APIs x86_64, API 37](evidence/android/android.txt)

![Android shows the same question-mark flag for Bavaria and Northern Ireland.](evidence/android/android.png)

**Windows 11 on Arm** · [Build 26200, Edge version and Segoe UI Emoji file digest](evidence/windows/windows.txt)

![DirectWrite shows six identical black flags, the letters DE and a grinning face.](evidence/windows/windows.png)

**Ubuntu 24.04.5** · [Pango 1.52.1, Cairo 1.18.0 and Noto Color Emoji 2.047](evidence/linux/linux.txt)

![Pango shows a question-mark flag for Bavaria. All other flag samples are distinct.](evidence/linux/linux.png)

## Desktop browsers

[Chrome 159 on macOS](evidence/apple/chrome.png),
[Edge 159 on Windows](evidence/windows/edge.png) and
[Chrome 158 on Ubuntu](evidence/linux/chrome.png) showed the same flag
outcomes as their respective system renderers. The Ubuntu browser rendered
the grinning face in monochrome. These are headless browser captures of
local HTML using `system-ui` with no network resources or web font.

## Run records

The [combined verification run](https://github.com/saggl/bavarian-flag-emoji/actions/runs/51038454790)
reproduced all eight PNGs and the input text byte for byte. The original
captures came from the following jobs. Environment logs use LF line endings
and omit trailing spaces.

- [macOS and iOS](https://github.com/saggl/bavarian-flag-emoji/actions/runs/51036552310/job/157573729909)
- [Android](https://github.com/saggl/bavarian-flag-emoji/actions/runs/51037119331/job/157575656711)
- [Windows](https://github.com/saggl/bavarian-flag-emoji/actions/runs/51036552310/job/157573730506)
- [Linux](https://github.com/saggl/bavarian-flag-emoji/actions/runs/51036552310/job/157573730484)

## Reproduce

The [workflow](../../.github/workflows/native.yml) targets the
`test/native-platforms` branch. It runs in disposable GitHub-hosted
environments. Runner images, browser versions and mobile SDK packages
can change. Check the build and font data in each artifact before comparing.

1. [Generate the samples](prepare.py) from the project’s existing
   [rendering controls](../../tests/render.py). The first line must match
   `U+1F3F4 U+E0064 U+E0065 U+E0062 U+E0079 U+E007F`.
2. Run the corresponding workflow steps on the specified runner. Each
   native program draws its row directly into a bitmap. The Android app
   starts with the default typeface. The Apple programs use the system UI
   font. Windows uses Segoe UI with color enabled. Linux uses sans-serif.
3. Compare the first 160 × 160 pixels with the next 160 × 160 pixels of
   the same image. Identical pixels establish the black-flag fallback here.
   Inspect the image when pixels differ. A question mark also differs from
   the black flag. The grinning face checks that ordinary emoji render.

The test covers the configurations shown above. Physical phones, messaging
apps, keyboards and message delivery were outside its scope. The images
document platform behavior. Rights in system emoji artwork remain with the
respective owners.
